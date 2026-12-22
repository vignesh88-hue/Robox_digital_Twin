"""The simulated robot with XRPLib's names, so robot code runs unchanged on the desktop.

    from robox_simulation.adapters.xrp_sim import Robot
    robot = Robot()                     # Gazebo must be running
    robot.drivetrain.straight(20)       # same calls as "from XRPLib.defaults import *"
    robot.close()

Only what the real robot can know is available here: no true position, no map, no camera.
Time (sleep, ticks_ms) is simulation time. Needs `source scripts/env.sh`.
"""
import math
import threading
import time as real_time

from gz.msgs10.boolean_pb2 import Boolean
from gz.msgs10.double_pb2 import Double
from gz.msgs10.double_v_pb2 import Double_V
from gz.msgs10.float_v_pb2 import Float_V
from gz.transport13 import Node

from robox_simulation import params
from robox_simulation.adapters import protocol
from robox_simulation.adapters.speed_control import PID, SpeedControl, voltage_scale

IMU_HZ = 208


class SimulationStopped(RuntimeError):
    pass


class EncodedMotor:
    ZERO_EFFORT_BREAK, ZERO_EFFORT_COAST = True, False

    def __init__(self, robot, side):
        self._robot, self._side = robot, side
        self._zero = 0
        self._control = SpeedControl(robot.counts_per_rev)
        self.brake_at_zero = False

    def _raw(self):
        return int(self._robot._get("encoder_" + ("left", "right")[self._side]))

    def set_effort(self, effort):
        self._robot._set_motor(self._side, max(-1.0, min(1.0, float(effort))))

    def set_zero_effort_behavior(self, brake_at_zero_effort):
        self.brake_at_zero = brake_at_zero_effort

    def brake(self):
        # Same as coast here: at enable low the simulated driver shorts the motor (see sensor_model.md).
        self.set_effort(0)

    def coast(self):
        self.set_effort(0)

    def get_position_counts(self):
        return self._raw() - self._zero

    def get_position(self):
        return self.get_position_counts() / self._robot.counts_per_rev

    def reset_encoder_position(self):
        self._zero = self._raw()

    def get_speed(self):
        return self._control.speed / self._control.per_rpm

    def set_speed(self, speed_rpm=None):
        self._control.set_rpm(speed_rpm)
        if not speed_rpm:
            self.set_effort(0)

    def set_speed_controller(self, new_controller):
        self._control.pid = new_controller
        new_controller.clear_history()

    def _update(self, counts, now_ms):
        self._control.scale = self._robot.board.voltage_scale
        effort = self._control.update(counts, now_ms)
        if effort is not None:
            self.set_effort(effort)


class IMU:
    """Yaw, pitch and roll are the summed gyro readings, as in XRPLib. Counter-clockwise is positive."""
    ACC, GYRO = ("acc_x", "acc_y", "acc_z"), ("gyro_x", "gyro_y", "gyro_z")
    SUM = ("gyro_sum_x", "gyro_sum_y", "gyro_sum_z")

    def __init__(self, robot):
        self._robot = robot
        self.acc_offsets, self.gyro_offsets = [0.0] * 3, [0.0] * 3
        self._angle = [0.0] * 3
        self._start = self._sums()

    def _sums(self):
        return self._robot._get(*self.SUM, "imu_samples")

    def _turned(self, axis):
        now = self._sums()
        total = now[axis] - self._start[axis] - self.gyro_offsets[axis] * (now[3] - self._start[3])
        return self._angle[axis] + total / 1000 / IMU_HZ

    def _rebase(self, axis=None, value=0.0):
        """Fold everything measured so far into _angle, optionally setting one axis."""
        self._angle = [self._turned(i) for i in range(3)]
        self._start = self._sums()
        if axis is not None:
            self._angle[axis] = value

    def calibrate(self, calibration_time=1, vertical_axis=2):
        self._rebase()
        start = self._robot._get(*self.SUM, "acc_sum_x", "acc_sum_y", "acc_sum_z", "imu_samples")
        self._robot.sleep(calibration_time)
        end = self._robot._get(*self.SUM, "acc_sum_x", "acc_sum_y", "acc_sum_z", "imu_samples")
        count = max(1, end[6] - start[6])
        mean = [(b - a) / count for a, b in zip(start, end)]
        self.gyro_offsets, self.acc_offsets = mean[:3], mean[3:6]
        self.acc_offsets[vertical_axis] -= 1000
        self._start = self._sums()              # XRPLib does not add up turns during calibration

    def is_connected(self):
        return True

    def get_gyro_rates(self):
        return [v - o for v, o in zip(self._robot._get(*self.GYRO), self.gyro_offsets)]

    def get_acc_rates(self):
        return [v - o for v, o in zip(self._robot._get(*self.ACC), self.acc_offsets)]

    def get_acc_gyro_rates(self):
        return [self.get_acc_rates(), self.get_gyro_rates()]

    def get_gyro_x_rate(self): return self.get_gyro_rates()[0]
    def get_gyro_y_rate(self): return self.get_gyro_rates()[1]
    def get_gyro_z_rate(self): return self.get_gyro_rates()[2]
    def get_acc_x(self): return self.get_acc_rates()[0]
    def get_acc_y(self): return self.get_acc_rates()[1]
    def get_acc_z(self): return self.get_acc_rates()[2]

    def get_pitch(self): return self._turned(0)
    def get_roll(self): return self._turned(1)
    def get_yaw(self): return self._turned(2)
    def get_heading(self): return self._turned(2) % 360

    def set_pitch(self, pitch): self._rebase(0, pitch)
    def set_roll(self, roll): self._rebase(1, roll)
    def set_yaw(self, yaw): self._rebase(2, yaw)
    def reset_pitch(self): self.set_pitch(0)
    def reset_roll(self): self.set_roll(0)
    def reset_yaw(self): self.set_yaw(0)


class Rangefinder:
    MAX_VALUE = 65535

    def __init__(self, robot):
        self._robot = robot

    def distance(self):
        """Waits for the next ping, as the real call does. cm, or 65535 without an echo."""
        first = self._robot._get("range_count")
        self._robot._wait(lambda: self._robot._get("range_count") != first)
        return self._robot._get("range_cm")


class Reflectance:
    """0 = white, 1 = black. The Beta board has no middle sensor."""

    def __init__(self, robot):
        self._robot = robot

    def get_left(self): return self._robot._get("line_left")
    def get_right(self): return self._robot._get("line_right")

    def get_middle(self):
        raise RuntimeError("The XRP Controller Beta has no middle line sensor")


class Servo:
    def __init__(self, robot):
        self._robot = robot

    def set_angle(self, degrees):
        # The real library does not check this; above 200 the pulse is longer than a servo accepts.
        if not 0 <= degrees <= 200:
            raise ValueError(f"servo angle {degrees} is outside 0..200")
        self._robot._send_servo(float(degrees))

    def free(self):
        self._robot._send_servo(math.nan)


class Board:
    def __init__(self, robot):
        self._robot = robot
        self.update_voltage_compensation()

    def update_voltage_compensation(self):
        self.voltage_scale = voltage_scale(self.get_battery_voltage())
        return self.voltage_scale

    def get_battery_voltage(self): return self._robot._get("battery_v")
    def are_motors_powered(self): return self.get_battery_voltage() > 1
    def is_button_pressed(self): return self._robot._get("button") > 0.5

    def wait_for_button(self):
        while not self.is_button_pressed():
            self._robot.sleep(0.01)
        while self.is_button_pressed():
            self._robot.sleep(0.01)

    def led_on(self): self._robot._send_led(True)
    def led_off(self): self._robot._send_led(False)

    def set_rgb_led(self, r, g, b):
        raise NotImplementedError("The XRP Controller Beta has no RGB LED")


class DifferentialDrive:
    def __init__(self, robot, wheel_diam=6.0, wheel_track=15.5):
        self._robot, self.imu, self._board = robot, robot.imu, robot.board
        self.left_motor, self.right_motor = robot.left_motor, robot.right_motor
        self.wheel_diam, self.wheel_track = wheel_diam, wheel_track
        self.heading_pid = PID(kp=0.064, kd=0.0045)
        self.current_heading = None
        self._holding_heading = False

    def set_effort(self, left_effort, right_effort):
        self.left_motor.set_effort(left_effort)
        self.right_motor.set_effort(right_effort)

    def set_speed(self, left_speed, right_speed):
        to_rpm = 60 / (math.pi * self.wheel_diam)
        self.left_motor.set_speed(left_speed * to_rpm)
        self.right_motor.set_speed(right_speed * to_rpm)

    def set_zero_effort_behavior(self, brake_at_zero_effort):
        self.left_motor.set_zero_effort_behavior(brake_at_zero_effort)
        self.right_motor.set_zero_effort_behavior(brake_at_zero_effort)

    def stop(self):
        self.left_motor.set_speed()
        self.right_motor.set_speed()
        self.set_effort(0, 0)

    def arcade(self, straight, turn):
        if straight == 0 and turn == 0:
            self._holding_heading = False
            self.set_effort(0, 0)
            return
        if straight < 0:
            turn = -turn
        scale = max(abs(straight), abs(turn)) / (abs(straight) + abs(turn))
        left, right = (straight - turn) * scale, (straight + turn) * scale
        if turn != 0:
            self._holding_heading = False
            self.set_effort(left, right)
            return
        if not self._holding_heading:
            self.current_heading = self.imu.get_yaw()
            self.heading_pid.clear_history()
            self._holding_heading = True
        fix = self.heading_pid.update(self.current_heading - self.imu.get_yaw(), self._robot.ticks_ms())
        self.set_effort(left - fix, right + fix)

    def reset_encoder_position(self):
        self.left_motor.reset_encoder_position()
        self.right_motor.reset_encoder_position()

    def get_left_encoder_position(self):
        return self.left_motor.get_position() * math.pi * self.wheel_diam

    def get_right_encoder_position(self):
        return self.right_motor.get_position() * math.pi * self.wheel_diam

    def straight(self, distance, max_effort=0.5, timeout=None, main_controller=None,
                 secondary_controller=None, min_effort=None):
        if max_effort < 0:
            max_effort, distance = -max_effort, -distance
        return self._move(distance, 0, max_effort, min_effort, timeout, True, main_controller,
                          secondary_controller)

    def turn(self, turn_degrees, max_effort=0.5, timeout=None, main_controller=None,
             secondary_controller=None, use_imu=True, min_effort=None):
        if max_effort < 0:
            max_effort, turn_degrees = -max_effort, -turn_degrees
        return self._move(0, turn_degrees, max_effort, min_effort, timeout, use_imu,
                          secondary_controller, main_controller)

    def _move(self, distance_target, heading_target, max_effort, min_effort, timeout, use_imu,
              distance_controller, heading_controller):
        robot = self._robot
        distance_controller = distance_controller or PID(
            kp=3.5, kd=0.1, max_output=max_effort, tolerance=0.1, tolerance_count=10)
        heading_controller = heading_controller or PID(
            kp=0.064, ki=0.12, kd=0.0055, max_output=max_effort, tolerance=0.5, tolerance_count=10,
            max_integral=3, integral_zone=4)
        min_effort = min(abs(0.14 if min_effort is None else min_effort), max_effort)
        distance_tolerance = getattr(distance_controller, "tolerance", 0)
        heading_tolerance = getattr(heading_controller, "tolerance", 0)

        end = None if timeout is None else robot.ticks_ms() + timeout * 1000
        timed_out = lambda: end is not None and robot.ticks_ms() >= end
        left0, right0 = self.get_left_encoder_position(), self.get_right_encoder_position()
        yaw0 = self.imu.get_yaw() if use_imu else 0

        while True:
            dl = self.get_left_encoder_position() - left0
            dr = self.get_right_encoder_position() - right0
            if use_imu:
                heading = self.imu.get_yaw() - yaw0
            else:
                heading = ((dr - dl) / 2) * 360 / (self.wheel_track * math.pi)
            distance_error = distance_target - (dl + dr) / 2
            heading_error = heading_target - heading
            translation = distance_controller.update(distance_error, robot.ticks_ms())
            rotation = heading_controller.update(heading_error, robot.ticks_ms())
            if (distance_controller.is_done() or distance_target == 0) and \
                    (heading_controller.is_done() or heading_target == 0):
                break
            if timed_out():
                break
            left, right = translation - rotation, translation + rotation
            correcting = abs(distance_error) > distance_tolerance or abs(heading_error) > heading_tolerance
            effort = max(abs(left), abs(right))
            if effort > max_effort:
                left, right = left * max_effort / effort, right * max_effort / effort
            elif correcting and 0 < effort < min_effort:
                left, right = left * min_effort / effort, right * min_effort / effort
            self.set_effort(left * self._board.voltage_scale, right * self._board.voltage_scale)
            robot.sleep(0.01)
        self.stop()
        return not timed_out()


class Robot:
    """All devices of the simulated robot, named as in XRPLib.defaults."""

    def __init__(self, start_timeout=20, calibrate=True):
        self.counts_per_rev = params.load()["encoder"]["counts_per_rev"]
        self._new = threading.Condition(threading.RLock())
        self._state = None
        self._efforts = [0.0, 0.0]
        self._stops_sent = 0
        self._driving = False           # stay silent until the program uses the motors
        self._motors = ()
        self._next_update = 0
        self._node = Node()
        self._motor_pub = self._node.advertise(protocol.MOTORS_TOPIC, Float_V)
        self._servo_pub = self._node.advertise(protocol.SERVO_TOPIC, Double)
        self._led_pub = self._node.advertise(protocol.LED_TOPIC, Boolean)
        if not self._node.subscribe(Double_V, protocol.STATE_TOPIC, self._on_state):
            raise RuntimeError("cannot listen to " + protocol.STATE_TOPIC)
        try:
            self._wait(lambda: self._state is not None, start_timeout)
        except SimulationStopped:
            raise SimulationStopped("no simulated robot found: start it first (bash scripts/robot.sh start)")
        self.sleep(0.3)                 # let Gazebo find our topics before the first command
        self.board = Board(self)
        self.left_motor, self.right_motor = EncodedMotor(self, 0), EncodedMotor(self, 1)
        self._motors = (self.left_motor, self.right_motor)
        self.imu = IMU(self)
        if calibrate:
            self.imu.calibrate()        # XRPLib does this when it creates the default IMU
        self.rangefinder = Rangefinder(self)
        self.reflectance = Reflectance(self)
        self.servo_one = Servo(self)
        self.drivetrain = DifferentialDrive(self)

    # --- time, in simulation time ---
    def ticks_ms(self):
        return int(self._get("t") * 1000)

    def sleep(self, seconds):
        end = self._get("t") + seconds
        self._wait(lambda: self._get("t") >= end)

    # --- connection ---
    def _on_state(self, msg):
        with self._new:
            before, self._state = self._state, tuple(msg.data)
            now = int(self._state[0] * 1000)
            if before and self._state[0] < before[0]:
                self._restarted()
            if now >= self._next_update or now < self._next_update - 1000:      # every 20 ms, or restart
                late = now - self._next_update
                self._next_update = now + SpeedControl.PERIOD_MS - (late if 0 <= late < 20 else 0)
                for motor in self._motors:
                    motor._update(motor._raw(), now)
                if self._driving:
                    self._send_motors()
                    # Repeat "stop" a few times, then stay silent so that ROS commands can drive.
                    moving = any(self._efforts) or any(m._control.target is not None for m in self._motors)
                    self._stops_sent = 0 if moving else self._stops_sent + 1
                    self._driving = self._stops_sent < 5
            self._new.notify_all()

    def _get(self, *names):
        state = self._state
        values = [state[protocol.INDEX[n]] for n in names]
        return values[0] if len(values) == 1 else values

    def _restarted(self):
        """The world was reset: like a robot that was switched off and on, it starts with its motors off."""
        for motor in self._motors:
            motor._control.set_rpm(None)
            motor._zero = 0
        self._efforts[:] = 0.0, 0.0
        self._driving = False

    def _wait(self, ready, quiet_limit=10.0):
        """Wait for ready(). Fails when no message arrives for quiet_limit real seconds."""
        with self._new:
            while not ready():
                before = self._state
                self._new.wait(quiet_limit)
                if self._state is before:
                    raise SimulationStopped("the simulation stopped or is paused")

    def _set_motor(self, side, effort):
        with self._new:
            self._efforts[side] = effort
            self._driving, self._stops_sent = True, 0
            self._send_motors()

    def _send_motors(self):
        msg = Float_V()
        msg.data.extend(self._efforts)
        self._motor_pub.publish(msg)

    def _send_servo(self, degrees):
        msg = Double()
        msg.data = degrees
        self._servo_pub.publish(msg)

    def _send_led(self, on):
        msg = Boolean()
        msg.data = on
        self._led_pub.publish(msg)

    def close(self):
        """Stop the motors and disconnect."""
        if self._driving:
            self.drivetrain.stop()
            real_time.sleep(0.1)
        self._node.unsubscribe(protocol.STATE_TOPIC)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
