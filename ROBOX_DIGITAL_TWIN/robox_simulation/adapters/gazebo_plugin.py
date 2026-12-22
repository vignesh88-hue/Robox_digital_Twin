"""Runs inside Gazebo: the simulated motors, encoders, IMU, ultrasonic, line sensors, servo, battery.

Gazebo loads it through robox.gazebo.xacro when the launch argument drive:=motors is used (default).
Every physics step (1 ms):   motor PWM + battery -> wheel torque,   servo -> arm torque
From the moving model:       wheel angle -> counts,  body motion -> IMU,  floor below -> line sensors

Commands come from one of two sources, and the newest active one drives:
  "hal"    motor efforts from the robot program (xrp_sim.py) or the ROS topic /motor_effort
  "twist"  a speed in m/s from the ROS topic /cmd_vel, held by the same speed control as in XRPLib
"""
import collections
import math
import os
import random
import signal
import sys

from gz.math7 import Vector3d
from gz.msgs10.boolean_pb2 import Boolean
from gz.msgs10.battery_state_pb2 import BatteryState
from gz.msgs10.double_pb2 import Double
from gz.msgs10.double_v_pb2 import Double_V
from gz.msgs10.float_pb2 import Float
from gz.msgs10.float_v_pb2 import Float_V
from gz.msgs10.imu_pb2 import IMU
from gz.msgs10.int32_pb2 import Int32
from gz.msgs10.laserscan_pb2 import LaserScan
from gz.msgs10.odometry_pb2 import Odometry
from gz.msgs10.pose_v_pb2 import Pose_V
from gz.msgs10.twist_pb2 import Twist
from gz.sim8 import Joint, Link, Model
from gz.transport13 import Node

from robox_simulation import params
from robox_simulation.actuators.battery import Battery
from robox_simulation.actuators.motor import Motor
from robox_simulation.actuators.servo import Servo
from robox_simulation.adapters import protocol
from robox_simulation.adapters.speed_control import SpeedControl, voltage_scale
from robox_simulation.sensors.encoder import Encoder
from robox_simulation.sensors.imu import G, Imu
from robox_simulation.sensors.line_sensor import LineSensor, Surface, TapeMap
from robox_simulation.sensors.ultrasonic import Ultrasonic

SIDES = ("left", "right")
CONTROL_STEPS = 20              # 50 Hz: speed control, odometry and the ROS topics
LINE_STEPS = 5                  # 200 Hz


def first(value, default=0.0):
    return value[0] if value else default


class RoboxPlugin:
    def configure(self, entity, sdf, ecm, em):
        self.p = params.load()
        self.seed = int(sdf.get_double("seed"))
        model = Model(entity)
        self.base = Link(model.link_by_name(ecm, "base_footprint"))
        self.base.enable_velocity_checks(ecm)
        self.wheels = [Joint(model.joint_by_name(ecm, side + "_wheel_joint")) for side in SIDES]
        self.arm = Joint(model.joint_by_name(ecm, "arm_joint"))
        for joint in (*self.wheels, self.arm):
            joint.enable_position_check(ecm)
            joint.enable_velocity_check(ecm)

        world = os.environ.get("ROBOX_WORLD", "")
        self.tape = TapeMap.from_world(world) if world else TapeMap()
        print(f"robox: simulated hardware ready, seed {self.seed}, {self.tape.count} pieces of tape",
              file=sys.stderr, flush=True)
        self.inbox = collections.deque()
        self._start()

        self.node = Node()
        # Gazebo crashes when it closes while Python is running a step, so end the process directly.
        for name in (signal.SIGINT, signal.SIGTERM):
            signal.signal(name, lambda *_: os._exit(0))
        for kind, topic, action in (
                (Float_V, protocol.MOTORS_TOPIC, self._on_motors),
                (Double, protocol.SERVO_TOPIC, self._on_servo),
                (Boolean, protocol.BUTTON_TOPIC, self._on_button),
                (Twist, "/robox/cmd_vel_guarded", self._on_twist),
                (Double, "/robox/arm_angle_guarded", self._on_arm),
                (LaserScan, "/robox/ultrasonic_rays", self._on_rays)):
            # messages arrive in other threads, so they only queue up here
            self.node.subscribe(kind, topic, lambda m, action=action: self.inbox.append((action, m)))
        self.out = {name: self.node.advertise(topic, kind) for name, topic, kind in (
            ("state", protocol.STATE_TOPIC, Double_V),
            ("encoder_left", "/robox/encoder_left", Int32),
            ("encoder_right", "/robox/encoder_right", Int32),
            ("line_left", "/robox/line_left", Float),
            ("line_right", "/robox/line_right", Float),
            ("ultrasonic", "/robox/ultrasonic_cm", Float),
            ("imu", "/robox/imu", IMU),
            ("battery", "/robox/battery", BatteryState),
            ("odom", "/robox/wheel_odom", Odometry),
            ("tf", "/robox/tf", Pose_V))}

    def _start(self):
        """Fresh hardware. Also used when the user resets the world."""
        p, seed = self.p, self.seed

        def rng(name):
            return random.Random(f"{seed} {name}")      # own random numbers for every part

        m, lines = p["motor"], p["line_sensor"]
        self.motors = [Motor(m, m["gain_" + s], rng("motor " + s)) for s in SIDES]
        self.encoders = [Encoder(p["encoder"], rng("encoder " + s)) for s in SIDES]
        surface = Surface(lines, seed)
        self.lines = [LineSensor(lines, lines["offset_" + s], self.tape, rng("line " + s), surface) for s in SIDES]
        self.imu = Imu(p["imu"], rng("imu"))
        self.ultrasonic = Ultrasonic(p["ultrasonic"], rng("ultrasonic"))
        self.battery = Battery(p["battery"])
        self.servo = Servo(p["servo"])
        self.steps = 0
        self.source = "twist"
        self.efforts = [0.0, 0.0]
        self.line_values = [0.0, 0.0]
        self.range_cm, self.range_count = float(p["ultrasonic"]["invalid_value"]), 0
        self.button = False
        self.next_imu = 0.0
        self.last_velocity = None
        self.last_imu_t = 0.0
        self.odom = [0.0, 0.0, 0.0]
        self.odom_counts = None
        self._new_speed_control()

    def _new_speed_control(self):
        scale = voltage_scale(self.battery.volts)
        self.speed = [SpeedControl(self.p["encoder"]["counts_per_rev"], scale) for _ in SIDES]
        self.twist = (0.0, 0.0)

    # ---- commands ----
    def _on_motors(self, m):
        values = [v if math.isfinite(v) else 0.0 for v in m.data]
        if len(values) == 2:
            self.source, self.efforts = "hal", values

    def _on_twist(self, m):
        new = (m.linear.x, m.angular.z)
        if self.source == "hal":
            if new == (0.0, 0.0):
                return                  # drive_guard.py repeats zeros all the time
            self.source, self.efforts = "twist", [0.0, 0.0]
            self._new_speed_control()
        if new != self.twist:
            self.twist = new
            half = self.p["wheel"]["track"] / 2000
            for control, sign in zip(self.speed, (-1, 1)):
                control.set_rpm((new[0] + sign * new[1] * half) / self._metres_per_rev() * 60)

    def _on_servo(self, m):
        if math.isnan(m.data):
            self.servo.free()
        else:
            self.servo.set_angle(m.data)

    def _on_arm(self, m):
        if math.isfinite(m.data):
            self.servo.set_arm(m.data)

    def _on_button(self, m):
        self.button = m.data

    def _on_rays(self, m):
        n, k = m.count, m.vertical_count
        if n * k != len(m.ranges):
            return
        h = [m.angle_min + i * m.angle_step for i in range(n)]
        v = [m.vertical_angle_min + i * m.vertical_angle_step for i in range(k)]
        rows = [m.ranges[i * n:(i + 1) * n] for i in range(k)]
        self.range_cm = float(self.ultrasonic.reading(self.ultrasonic.echo(rows, h, v)))
        self.range_count += 1

    def _metres_per_rev(self):
        return math.pi * self.p["wheel"]["diameter"] / 1000

    # ---- every physics step ----
    def pre_update(self, info, ecm):
        if info.paused:
            return
        while self.inbox:
            action, message = self.inbox.popleft()
            action(message)
        dt = info.dt.total_seconds()
        t = info.sim_time.total_seconds()
        angles = [first(j.position(ecm)) for j in self.wheels]
        speeds = [first(j.velocity(ecm)) for j in self.wheels]
        counts = [e.update(a) for e, a in zip(self.encoders, angles)]
        arm = first(self.arm.position(ecm))

        if self.steps % CONTROL_STEPS == 0:
            if self.source == "twist":
                self.efforts = [c.update(n, t * 1000) or 0.0 for c, n in zip(self.speed, counts)]
            self._odometry(counts, t)
            self._slow_topics(counts, t)

        volts = self.battery.volts
        for joint, motor, effort, speed in zip(self.wheels, self.motors, self.efforts, speeds):
            motor.set_effort(effort)
            joint.set_force(ecm, [motor.step(t, dt, volts, speed)])
        self.battery.step(dt, sum(m.amps for m in self.motors))
        self.arm.set_force(ecm, [self.servo.step(arm)])

        pose = self.base.world_pose(ecm)
        if pose is not None:
            if self.steps % LINE_STEPS == 0:
                self._line_sensors(pose, LINE_STEPS * dt)
            if t >= self.next_imu:
                self.next_imu += self.imu.dt
                if self.next_imu < t:
                    self.next_imu = t + self.imu.dt
                self._imu(ecm, pose, speeds, t)
                self._send_state(counts, arm, t)
        self.steps += 1

    def _line_sensors(self, pose, dt):
        s = self.p["line_sensor"]
        down = pose.rot().rotate_vector(Vector3d(0, 0, -1))
        for i, side in enumerate((1, -1)):
            at = pose.pos() + pose.rot().rotate_vector(
                Vector3d(s["x"] / 1000, side * s["spacing"] / 2000, s["height"] / 1000))
            far = at.z() / -down.z() if down.z() < -0.2 else 1.0        # along the sensor's view
            self.line_values[i] = self.lines[i].update(
                at.x() + far * down.x(), at.y() + far * down.y(), far, dt)

    def _imu(self, ecm, pose, speeds, t):
        v, w = self.base.world_linear_velocity(ecm), self.base.world_angular_velocity(ecm)
        if v is None or w is None:
            return
        s = self.p["imu"]
        v = v + w.cross(pose.rot().rotate_vector(Vector3d(s["x"] / 1000, s["y"] / 1000, s["z"] / 1000)))
        acc = Vector3d(0, 0, G)
        if self.last_velocity is not None and t > self.last_imu_t:
            step = 1 / (t - self.last_imu_t)
            acc = acc + (v - self.last_velocity) * step
        self.last_velocity, self.last_imu_t = v, t
        acc = pose.rot().rotate_vector_reverse(acc)
        rate = pose.rot().rotate_vector_reverse(w)
        moving = min(1.0, max(abs(x) for x in speeds) / self._top_speed())
        self.imu.update([math.degrees(x) for x in (rate.x(), rate.y(), rate.z())],
                        [x / G * 1000 for x in (acc.x(), acc.y(), acc.z())], moving)

    def _top_speed(self):
        return self.p["motor"]["no_load_rpm"] * math.pi / 30

    # ---- results ----
    def _send_state(self, counts, arm, t):
        i = self.imu
        m = Double_V()
        m.data.extend([t, *counts, *self.line_values, self.range_cm, self.range_count, self.battery.volts,
                       self.servo.to_servo(math.degrees(arm)), self.button,
                       *i.gyro, *i.acc, *i.gyro_sum, *i.acc_sum, i.samples])
        self.out["state"].publish(m)
        m = IMU()
        self._stamp(m.header, t, "imu_link")
        m.angular_velocity.x, m.angular_velocity.y, m.angular_velocity.z = [
            math.radians(x / 1000) for x in i.gyro]
        m.linear_acceleration.x, m.linear_acceleration.y, m.linear_acceleration.z = [
            x / 1000 * G for x in i.acc]
        m.orientation.w = 1.0           # the chip does not measure orientation
        self.out["imu"].publish(m)

    @staticmethod
    def _stamp(header, t, frame, child=None):
        ns = round(t * 1e9)
        header.stamp.sec, header.stamp.nsec = ns // 10**9, ns % 10**9
        for key, value in (("frame_id", frame), ("child_frame_id", child)):
            if value:
                entry = header.data.add()
                entry.key = key
                entry.value.append(value)

    def _odometry(self, counts, t):
        """Position from the wheel counts alone, so it drifts and is fooled by slip."""
        k = self._metres_per_rev() / self.p["encoder"]["counts_per_rev"]
        old = self.odom_counts or counts
        left, right = [(new - was) * k for new, was in zip(counts, old)]
        self.odom_counts = counts
        ahead, turn = (left + right) / 2, (right - left) / (self.p["wheel"]["track"] / 1000)
        o = self.odom
        o[0] += ahead * math.cos(o[2] + turn / 2)
        o[1] += ahead * math.sin(o[2] + turn / 2)
        o[2] += turn
        period = CONTROL_STEPS / 1000
        m = Odometry()
        self._stamp(m.header, t, "odom", "base_footprint")
        self._pose(m.pose)
        m.twist.linear.x, m.twist.angular.z = ahead / period, turn / period
        self.out["odom"].publish(m)
        m = Pose_V()
        pose = m.pose.add()
        self._stamp(pose.header, t, "odom", "base_footprint")
        self._pose(pose)
        self.out["tf"].publish(m)

    def _pose(self, m):
        m.position.x, m.position.y = self.odom[0], self.odom[1]
        m.orientation.z, m.orientation.w = math.sin(self.odom[2] / 2), math.cos(self.odom[2] / 2)

    def _slow_topics(self, counts, t):
        for name, kind, value in (("encoder_left", Int32, counts[0]), ("encoder_right", Int32, counts[1]),
                                  ("line_left", Float, self.line_values[0]),
                                  ("line_right", Float, self.line_values[1]),
                                  ("ultrasonic", Float, self.range_cm)):
            m = kind()
            m.data = value
            self.out[name].publish(m)
        m = BatteryState()
        self._stamp(m.header, t, "base_link")
        m.voltage = self.battery.volts
        m.current = -(sum(x.amps for x in self.motors) + self.p["battery"]["controller_a"])
        m.percentage = 100 * (1 - self.battery.used)
        self.out["battery"].publish(m)

    def reset(self, info, ecm):
        self.inbox.clear()
        self._start()


def get_system():
    return RoboxPlugin()
