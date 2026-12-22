#!/usr/bin/env python3
"""Tests the simulated motors, encoders, IMU, ultrasonic sensor, line sensors and servo in Gazebo.

    bash scripts/robot.sh test-sensors             all of it (several simulations side by side)
    bash scripts/robot.sh test-sensors imu servo   only these groups

"True" values come straight from Gazebo. Only tests look at them; robot programs never can.
A pass means the simulated part behaves the way the settings say. It does NOT mean that the
settings match the real robot: that needs measurements of the real robot.
A check that could not be carried out is reported as NOT RUN, never as passed.
"""
import json
import math
import os
import statistics as st
import subprocess
import sys
import tempfile
import time
import traceback
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "robox_testing")]
from robox_simulation import params  # noqa: E402

RESULTS = []
MID = sum(params.load()["line_sensor"][k] for k in ("white", "black")) / 2      # between white floor and black tape
HALF_SPAN = params.load()["line_sensor"]["black"] - MID
LINE_AHEAD = 0.0705          # the line sensors sit this far in front of the wheel axle [m]


def check(id_, name, ok, detail):
    status = "NOT RUN" if ok is None else "PASS" if ok else "FAIL"
    RESULTS.append({"id": id_, "name": name, "status": status, "detail": detail})


def turned(before, after):
    return math.degrees(math.atan2(math.sin(after - before), math.cos(after - before)))


def travel(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


def true_speed(rig, seconds=0.4):
    """Mean speed over the next moments [m/s], measured with Gazebo's own clock."""
    p, t = rig.pose, rig.pose_time
    rig.robot.sleep(seconds)
    return travel(p, rig.pose) / (rig.pose_time - t)


def fresh(rig, x, y, yaw=0):
    rig.robot.drivetrain.stop()
    rig.robot.sleep(0.5)
    rig.place(x, y, yaw, settle=0.3)


# ------------------------------------------------------------------- motors, battery, encoders
def motors(rig):
    b, d = rig.robot, rig.robot.drivetrain
    rest_v = b.board.get_battery_voltage()
    speed = {}
    for effort in (0.05, 0.10, 0.25, 0.5, 0.75, 1.0):
        fresh(rig, 0, 1)
        d.set_effort(effort, effort)
        b.sleep(1.0)
        speed[effort] = true_speed(rig, 0.5)
    text = ", ".join(f"{e:.2f}: {100 * v:.1f} cm/s" for e, v in speed.items())
    check("MOT-01", "Small efforts do not move the robot (dead band)", speed[0.05] < 0.005, text)
    order = [speed[e] for e in (0.10, 0.25, 0.5, 0.75, 1.0)]
    check("MOT-02", "More effort gives more speed", all(p < q for p, q in zip(order, order[1:])), text)
    no_load = 240 * math.pi * 0.060 / 60
    check("MOT-03", "Full speed is below the motor's free speed", 0.5 * no_load < speed[1.0] < no_load,
          f"{100 * speed[1.0]:.1f} cm/s; the free wheel would do {100 * no_load:.1f} cm/s")

    v = b.board.get_battery_voltage()
    fresh(rig, 0, 1)
    d.set_effort(1, 1)
    b.sleep(0.05)
    start = b.board.get_battery_voltage()
    check("BAT-01", "Battery voltage drops when the motors start", start < rest_v - 0.2,
          f"{rest_v:.2f} V at rest, {v:.2f} V at speed, {start:.2f} V while starting")

    fresh(rig, 0, 1)
    d.set_effort(1, 1)
    ramp, p, t = [], rig.pose, rig.pose_time
    for _ in range(12):
        b.sleep(0.05)
        q, u = rig.pose, rig.pose_time
        ramp.append(travel(p, q) / max(u - t, 1e-3))
        p, t = q, u
    top = st.mean(ramp[-3:])
    rise = next(i for i, v in enumerate(ramp) if v > 0.63 * top) * 0.05 + 0.05
    check("MOT-04", "Speed builds up gradually", ramp[0] < 0.6 * top and 0.05 <= rise <= 0.5,
          f"63 % of {100 * top:.0f} cm/s after about {rise:.2f} s; first 0.05 s: {100 * ramp[0]:.0f} cm/s")
    p = rig.pose
    d.stop()
    b.sleep(1.0)
    stop = 100 * travel(p, rig.pose)
    p = rig.pose
    b.sleep(0.5)
    check("MOT-05", "Stopping from full speed takes some distance, then it stands still",
          0.5 < stop < 20 and travel(p, rig.pose) < 0.001, f"rolled on {stop:.1f} cm")

    fresh(rig, 0, 1)
    p = rig.pose
    d.set_effort(0.5, 0.5)
    b.sleep(2.0)
    bend = turned(p[3], rig.pose[3])
    d.stop()
    check("MOT-06", "Equal efforts do not drive straight (right motor is set 4 % weaker)", -40 < bend < -1,
          f"turned {bend:.1f} deg in {100 * travel(p, rig.pose):.0f} cm (minus = to the right)")

    fresh(rig, 0, 1)
    d.reset_encoder_position()
    p = rig.pose
    d.straight(100, 0.5)
    b.sleep(0.5)
    true = 100 * travel(p, rig.pose)
    enc = (d.get_left_encoder_position() + d.get_right_encoder_position()) / 2
    check("ENC-01", "straight(100 cm): encoders and true distance agree", abs(true - 100) < 4 and abs(enc - true) < 3,
          f"true {true:.1f} cm, encoders {enc:.1f} cm, turned {turned(p[3], rig.pose[3]):.1f} deg")
    d.stop()
    b.left_motor.set_speed(60)
    b.right_motor.set_speed(60)
    b.sleep(1.0)
    l, r = zip(*[(b.left_motor.get_speed(), b.right_motor.get_speed()) for _ in range(20) if not b.sleep(0.05)])
    b.left_motor.set_speed()
    b.right_motor.set_speed()
    d.stop()
    check("MOT-07", "Speed control holds 60 rpm on both wheels", abs(st.mean(l) - 60) < 4 and abs(st.mean(r) - 60) < 4,
          f"left {st.mean(l):.1f} ± {st.stdev(l):.1f}, right {st.mean(r):.1f} ± {st.stdev(r):.1f} rpm")

    # Push against the wall at x = 4: the body stops, the wheels slip.
    fresh(rig, 3.75, -1.5)
    d.set_effort(1, 1)
    b.sleep(1.5)
    p, n = rig.pose, b.left_motor.get_position_counts()
    volts = b.board.get_battery_voltage()
    b.sleep(1.5)
    rolled = (b.left_motor.get_position_counts() - n) / 585 * math.pi * 6.0
    d.stop()
    check("ENC-02", "Against a wall the wheels slip: encoders count, the robot stays",
          rolled > 3 and 100 * travel(p, rig.pose) < 1,
          f"wheels rolled {rolled:.1f} cm, robot moved {100 * travel(p, rig.pose):.2f} cm, battery {volts:.2f} V")


def low_battery(rig):
    """Runs with a nearly empty battery and an encoder with another resolution."""
    b, d = rig.robot, rig.robot.drivetrain
    v = b.board.get_battery_voltage()
    fresh(rig, 0, 1)
    d.set_effort(1, 1)
    b.sleep(1.0)
    p, n, t = rig.pose, b.left_motor.get_position_counts(), rig.pose_time
    b.sleep(0.6)
    q, m, u = rig.pose, b.left_motor.get_position_counts(), rig.pose_time
    d.stop()
    fast = travel(p, q) / (u - t)
    check("BAT-02", "A nearly empty battery makes the robot slower", v < 5.0 and 0.2 < fast < 0.6,
          f"{v:.2f} V at rest, full effort gives {100 * fast:.1f} cm/s (compare MOT-03)")
    per_rev = (m - n) / (travel(p, q) / (math.pi * 0.060))
    check("ENC-03", "The encoder resolution can be set (here 300 counts per turn)", abs(per_rev - 300) < 12,
          f"{per_rev:.0f} counts per wheel turn")


# ------------------------------------------------------------------------------------------ IMU
def imu(rig):
    b, d = rig.robot, rig.robot.drivetrain
    raw = []
    for _ in range(150):
        b.sleep(0.01)
        raw.append([v / 1000 for v in b.imu.get_gyro_rates()])
    bias = [st.mean(c) for c in zip(*raw)]
    noise = [st.stdev(c) for c in zip(*raw)]
    check("IMU-01", "Before calibration the gyro shows a constant error and noise",
          0.02 < max(map(abs, bias)) < 5 and all(0.01 < n < 0.3 for n in noise),
          "error " + ", ".join(f"{v:+.2f}" for v in bias) + "; noise " + ", ".join(f"{v:.3f}" for v in noise) + " deg/s")
    acc = [st.mean(c) for c in zip(*[b.imu.get_acc_rates() for _ in range(50) if not b.sleep(0.01)])]
    check("IMU-02", "At rest the accelerometer shows gravity", abs(abs(acc[2]) - 1000) < 70 and abs(acc[0]) < 70 and abs(acc[1]) < 70,
          ", ".join(f"{v:.0f}" for v in acc) + " mg")
    b.imu.calibrate(1)
    b.imu.reset_yaw()
    b.sleep(30)
    still = b.imu.get_yaw()
    check("IMU-03", "Calibrated and at rest, the heading drifts only slowly", 0.0001 < abs(still) < 3, f"{still:+.3f} deg in 30 s")
    errors, text = [], []
    for angle in (90, 90, -90, -90):
        b.imu.reset_yaw()
        p = rig.pose
        d.turn(angle, 0.5)
        b.sleep(0.4)
        true, seen = turned(p[3], rig.pose[3]), b.imu.get_yaw()
        errors.append((true - angle, seen - true))
        text.append(f"{angle:+d}: true {true:+.1f}, IMU {seen:+.1f}")
    check("IMU-04", "90 deg turns: IMU follows the true turn (scale error up to a few %)",
          all(abs(e) < 4 and abs(s) < 4 for e, s in errors), "; ".join(text))
    fresh(rig, 0, 1)
    d.set_effort(0.4, 0.4)
    b.sleep(0.6)
    moving = [b.imu.get_gyro_rates()[0] / 1000 for _ in range(60) if not b.sleep(0.01)]
    d.stop()
    check("IMU-05", "Driving shakes the gyro more than standing still", st.stdev(moving) > 1.5 * noise[0],
          f"{st.stdev(moving):.3f} against {noise[0]:.3f} deg/s")


# ----------------------------------------------------------------------------------- ultrasonic
def distance(rig, n=15):
    out = []
    for _ in range(n):
        rig.robot.sleep(0.05)
        out.append(rig.robot.rangefinder.distance())
    return out


def ultrasonic(rig):
    face = 0.1145                                  # sensor face in front of the axle [m]
    text, ok, spread = [], True, []
    for true in (0.05, 0.10, 0.20, 0.50, 1.0, 2.0, 3.0, 3.8):
        rig.place(4.0 - face - true, -1.5, settle=0.2)
        got = distance(rig)
        good = [v for v in got if v != 65535]
        mid = st.median(got)
        ok &= abs(mid - 100 * true) < 1 + 2 * true
        text.append(f"{100 * true:.0f}→{mid:.1f}")
        spread.append(st.stdev(good) if len(good) > 1 else 0)
    check("SON-01", "Distance to a wall, 5 cm to 380 cm (middle of 15 readings)", ok, ", ".join(text) + " cm")
    check("SON-02", "Readings are not all the same (noise)", 0.02 < st.median(spread) < 2, f"spread {st.median(spread):.2f} cm")
    rig.place(4.0 - face - 0.013, -1.5, settle=0.2)
    near = distance(rig)
    check("SON-03", "Closer than 2 cm: no valid reading", near.count(65535) >= 13, f"{near.count(65535)} of 15 invalid at 1.3 cm")
    rig.place(0, 1, 180, settle=0.2)
    got = distance(rig, 40)
    check("SON-04", "Nothing in range: time-out value 65535", got.count(65535) >= 36, f"{got.count(65535)} of 40 invalid")
    text, ok = [], True
    for true in (0.3, 1.0, 2.0):
        rig.place(-2.0 - face - true, -3, settle=0.2)
        mid = st.median(distance(rig))
        ok &= abs(mid - 100 * true) < 1 + 2 * true
        text.append(f"{100 * true:.0f}→{mid:.1f}")
    check("SON-05", "A 120 mm wide obstacle is seen up to 2 m", ok, ", ".join(text) + " cm")
    rig.place(3.0, -1.5, settle=0.2)
    many = distance(rig, 400)
    lost = sum(v == 65535 for v in many)
    middle = st.median(many)
    odd = sum(v != 65535 and abs(v - middle) > 5 for v in many)
    check("SON-06", "Now and then a reading is lost or wrong", 1 <= lost + odd <= 25,
          f"{lost} lost and {odd} wrong of 400 (set to 1 % and 0.3 %)")


# --------------------------------------------------------------------------------- line sensors
def line(rig):
    b = rig.robot

    def at(x, y, yaw=0.0):
        a = math.radians(yaw)
        rig.place(x - LINE_AHEAD * math.cos(a), y - LINE_AHEAD * math.sin(a), yaw, settle=0.1)
        return b.reflectance.get_left(), b.reflectance.get_right()

    spots = [("LIN-01", "White floor", (-1.2, 2.2), "ww"), ("LIN-02", "Line under the left sensor", (-1.3, 1.989), "bw"),
             ("LIN-03", "Line under the right sensor", (-1.3, 2.011), "wb"), ("LIN-04", "Robot centred: line between the sensors", (-1.3, 2), "ww"),
             ("LIN-05", "T-junction, branch to the left", (-1.0, 2), "bw"), ("LIN-06", "Stop bar", (-0.5, 2), "bb"),
             ("LIN-07", "Double bar, first bar", (-0.0245, 2), "bb"), ("LIN-08", "Double bar, white gap", (0, 2), "ww"),
             ("LIN-09", "Double bar, second bar", (0.0245, 2), "bb"), ("LIN-10", "90 deg corner to the left", (0.5, 2), "bw"),
             ("LIN-11", "After the end of the line", (-0.9, 3), "ww"), ("LIN-12", "Finish marker", (1.0, 3), "bb")]
    for id_, name, (x, y), want in spots:
        got = at(x, y)
        seen = "".join("b" if v > MID else "w" for v in got)
        words = {"w": "white", "b": "black"}
        check(id_, name, seen == want, f"left {got[0]:.3f}, right {got[1]:.3f}: {words[seen[0]]}, {words[seen[1]]}")
    scan = []
    for mm in range(-30, 31, 3):
        scan.append((mm, at(-1.3, 2 + mm / 1000)[0]))
    dark = [mm for mm, v in scan if v > MID]
    grey = [v for _, v in scan if abs(v - MID) < 0.7 * HALF_SPAN]
    check("LIN-13", "Sideways over the line: dark for about the tape width, grey at its edges",
          bool(dark) and 15 <= max(dark) - min(dark) + 3 <= 24 and grey,
          f"left sensor dark from {min(dark)} to {max(dark)} mm; {len(grey)} half-dark readings" if dark else "never dark")
    at(-1.2, 2.2)
    still = [b.reflectance.get_left() for _ in range(60) if not b.sleep(0.01)]
    check("LIN-14", "Readings flicker a little (noise)", 0.001 < st.stdev(still) < 0.03, f"spread {st.stdev(still):.4f}")

    at(-0.75, 2)
    marks, was = [], False
    b.drivetrain.set_speed(20, 20)
    begin = rig.pose[0]
    while rig.pose[0] < begin + 1.0:
        b.sleep(0.005)
        both = b.reflectance.get_left() > MID and b.reflectance.get_right() > MID
        if both and not was:
            marks.append(rig.pose[0] + LINE_AHEAD)
        was = both
    b.drivetrain.stop()
    ok = len(marks) == 3 and all(abs(m - w) < 0.025 for m, w in zip(marks, (-0.5095, -0.034, 0.015)))
    check("LIN-15", "Driving over them at 20 cm/s: one stop bar, then two close bars", ok,
          "both sensors black at x = " + ", ".join(f"{100 * m:.1f}" for m in marks) + " cm (tape: -51.0, -3.4, 1.5)")


# ---------------------------------------------------------------------------------------- servo
def servo(rig):
    b, s = rig.robot, params.load("")["servo"]
    text, ok = [], True
    for name in ("pickup", "lift", "carry", "release", "stowed"):
        b.servo_one.set_angle(s[name])
        b.sleep(1.2)
        got = b._get("servo_deg")
        ok &= abs(got - s[name]) < 3
        text.append(f"{name} {s[name]:.0f}→{got:.1f}")
    check("SRV-01", "The five named positions are reached", ok, ", ".join(text) + " deg")
    b.servo_one.set_angle(180)
    track = [b._get("servo_deg") for _ in range(60) if not b.sleep(0.02)]
    took = 0.02 * (1 + next((i for i, v in enumerate(track) if v > 170), 99))
    check("SRV-02", "The servo needs time to move", 0.3 < took < 0.9 and track[2] < 60, f"0 to 170 deg in {took:.2f} s")
    b.servo_one.set_angle(200)
    b.sleep(1)
    far = b._get("servo_deg")
    check("SRV-03", "The arm stops at the end of its range", 175 < far < 183, f"asked 200, reached {far:.1f} deg")
    try:
        b.servo_one.set_angle(300)
        refused = False
    except ValueError:
        refused = True
    check("SRV-04", "An impossible angle is refused", refused, "300 deg refused" if refused else "300 deg accepted")
    b.servo_one.set_angle(90)
    b.sleep(1.2)
    held = b._get("servo_deg")
    b.servo_one.free()
    b.sleep(1)
    loose = b._get("servo_deg")
    check("SRV-05", "Released servo: the arm stays about where it is (gear friction, an estimate)", abs(loose - held) < 15,
          f"{held:.1f} deg, 1 s after release {loose:.1f} deg")
    b.servo_one.set_angle(0)
    b.sleep(1)
    check("SRV-06", "It works again after a release", b._get("servo_deg") < 4, f"{b._get('servo_deg'):.1f} deg")


# ------------------------------------------------------------------- button, LED, ROS 2, restart
def ros(rig):
    import rclpy
    from geometry_msgs.msg import Twist
    from gz.msgs10.boolean_pb2 import Boolean
    from robox_simulation.adapters import protocol
    from rosidl_runtime_py.utilities import get_message
    b = rig.robot
    lamp = []
    rig.node.subscribe(Boolean, protocol.LED_TOPIC, lambda m: lamp.append(m.data))
    time.sleep(0.5)
    b.board.led_on()
    b.sleep(0.2)
    b.board.led_off()
    b.sleep(0.2)
    check("BRD-01", "The LED switches on and off", True in lamp and lamp[-1] is False, f"messages: {lamp[-4:]}")

    rclpy.init()
    node = rclpy.create_node("robox_sensor_test")

    def spin(ready, limit=10):
        end = time.monotonic() + limit
        while time.monotonic() < end and not ready():
            rclpy.spin_once(node, timeout_sec=0.02)
        return bool(ready())

    wanted = ["/encoder_left", "/encoder_right", "/line_left", "/line_right", "/ultrasonic_cm", "/imu", "/battery",
              "/wheel_odom", "/joint_states"]
    got, types = {}, {}

    def subscribe():
        for name, kinds in node.get_topic_names_and_types():
            if name in wanted and name not in types:
                types[name] = node.create_subscription(get_message(kinds[0]), name, lambda m, n=name: got.setdefault(n, []).append(m), 10)
        return len(types) == len(wanted)

    spin(subscribe, 20)
    spin(lambda: len(got) == len(wanted))
    missing = [n for n in wanted if n not in got]
    check("ROS-01", "All sensor topics carry data", not missing, "missing: " + ", ".join(missing) if missing else f"{len(wanted)} topics")
    if "/imu" in got:
        got["/imu"].clear()
        t = b.ticks_ms()
        spin(lambda: b.ticks_ms() - t > 2000)
        rate = len(got["/imu"]) / ((b.ticks_ms() - t) / 1000)
        check("ROS-02", "The IMU topic runs at a useful rate", rate > 40, f"{rate:.0f} messages per simulated second")

    kinds = dict(node.get_topic_names_and_types())
    push = node.create_publisher(get_message(kinds.get("/button", ["std_msgs/msg/Bool"])[0]), "/button", 10)
    msg = get_message(kinds.get("/button", ["std_msgs/msg/Bool"])[0])()

    def button(value):
        msg.data = value

        def ready():
            push.publish(msg)
            return b.board.is_button_pressed() == value
        return spin(ready, 5)
    before = b.board.is_button_pressed()
    down, up = button(True), button(False)
    check("BRD-02", "The user button can be pressed and let go from ROS", not before and down and up,
          f"before {before}, press seen {down}, release seen {up}")

    fresh(rig, 0, 1)
    twist, order = node.create_publisher(Twist, "/cmd_vel", 10), Twist()
    order.linear.x = 0.2
    spin(lambda: twist.get_subscription_count() > 0)

    def drive(message, seconds):
        t, last = b.ticks_ms(), [0.0]

        def step():
            if time.monotonic() - last[0] > 0.05:
                twist.publish(message)
                last[0] = time.monotonic()
            return b.ticks_ms() - t > 1000 * seconds
        spin(step, 5 * seconds + 5)
    drive(order, 1.0)
    p, t = rig.pose, rig.pose_time
    drive(order, 1.5)
    q, u = rig.pose, rig.pose_time
    speed = travel(p, q) / (u - t)
    check("ROS-03", "/cmd_vel 0.20 m/s drives through the realistic motors", abs(speed - 0.2) < 0.02, f"{speed:.3f} m/s")
    b.sleep(1.5)                                  # no more commands: drive_guard has to stop it
    check("ROS-04", "The robot stops when commands stop coming", true_speed(rig, 0.4) < 0.003, f"{100 * true_speed(rig, 0.3):.2f} cm/s")
    order.linear.x, order.angular.z = 0.0, 1.0
    drive(order, 1.0)
    p, t = rig.pose, rig.pose_time
    drive(order, 1.0)
    rate = math.radians(turned(p[3], rig.pose[3])) / (rig.pose_time - t)
    check("ROS-05", "/cmd_vel 1.0 rad/s turns to the left at that rate", abs(rate - 1) < 0.12, f"{rate:.3f} rad/s")
    b.sleep(1.5)

    efforts = node.create_publisher(get_message(kinds["/motor_effort"][0]), "/motor_effort", 10)
    spin(lambda: efforts.get_subscription_count() > 0)
    m = get_message(kinds["/motor_effort"][0])()
    m.data = [0.4, 0.4]
    p = rig.pose
    efforts.publish(m)
    t = b.ticks_ms()
    spin(lambda: b.ticks_ms() - t > 1000)
    m.data = [0.0, 0.0]
    efforts.publish(m)
    t = b.ticks_ms()
    spin(lambda: b.ticks_ms() - t > 500)
    check("ROS-06", "/motor_effort drives the motors directly", travel(p, rig.pose) > 0.05, f"moved {100 * travel(p, rig.pose):.0f} cm in 1 s at 0.4")


def restart(rig):
    from gz.msgs10.boolean_pb2 import Boolean
    from gz.msgs10.world_control_pb2 import WorldControl
    b = rig.robot
    b.drivetrain.set_effort(0.5, 0.5)
    b.sleep(1.5)
    before = b.left_motor.get_position_counts()
    ask = WorldControl()
    ask.reset.all = True
    t = b.ticks_ms()
    # the answer sometimes gets lost although the reset happened, so the clock going back is what counts
    rig.node.request(f"/world/{rig.world}/control", ask, WorldControl, Boolean, 5000)
    rig.wait_real(lambda: b.ticks_ms() < t, 10)
    b.sleep(1.0)
    after, p = b._get("encoder_left"), rig.pose
    check("RST-01", "Reset puts the robot back, motors off, encoders at zero",
          abs(after) <= 2 and math.hypot(p[0], p[1]) < 0.02, f"encoder {before} → {after:.0f}, robot at x {p[0]:.3f}, y {p[1]:.3f}")
    b.imu.calibrate(1)
    b.drivetrain.reset_encoder_position()
    b.drivetrain.straight(30, 0.5)
    b.sleep(0.3)
    d, yaw = 100 * travel(p, rig.pose), b.imu.get_yaw()
    check("RST-02", "After a reset motors, encoders and IMU still work", abs(d - 30) < 3 and abs(yaw) < 5,
          f"straight(30 cm) went {d:.1f} cm, IMU heading {yaw:.1f} deg")
    b.servo_one.set_angle(90)
    b.sleep(1.2)
    check("RST-03", "After a reset the servo still works", abs(b._get("servo_deg") - 90) < 3, f"{b._get('servo_deg'):.1f} deg")
    r = distance(rig, 10)
    check("RST-04", "After a reset the ultrasonic sensor still measures", len(set(r)) > 1 or r[0] == 65535, f"{r[0]:.1f}")


SCENARIOS = {  # name: (function, options for Rig, ID used if the group breaks off)
    "motors": (motors, {}, "MOT-99"),
    "low-battery": (low_battery, {"settings": "battery.used=0.9 encoder.counts_per_rev=300"}, "BAT-99"),
    "imu": (imu, {"calibrate": False}, "IMU-99"),
    "ultrasonic": (ultrasonic, {}, "SON-99"),
    "line": (line, {}, "LIN-99"),
    "servo": (servo, {}, "SRV-99"),
    "ros": (ros, {}, "ROS-99"),
    "reset": (restart, {}, "RST-99"),
}


def worker(name, number, out):
    from simulation_rig import Rig
    func, options, broke = SCENARIOS[name]
    rig = None
    try:
        # tested with full grip on both sides, so that motors and encoders can be compared with the true movement;
        # and without the random torque changes, which can hide the set difference between the motors in one short run;
        # the skidding left wheel has its own checks in test_arena.py
        options["settings"] = "wheel.friction_left=0.9 wheel.slip_left=0 motor.ripple=0 " + options.get("settings", "")
        rig = Rig(int(number), **options)
        func(rig)
    except Exception as e:                       # report, never hide
        traceback.print_exc()
        check(broke, f"Rest of the '{name}' checks", None, f"{type(e).__name__}: {str(e)[-300:]}")
    finally:
        if rig:
            rig.close()
    Path(out).write_text(json.dumps(RESULTS))
    os._exit(0)                                  # skip Gazebo's Python teardown


def main(names):
    unknown = [n for n in names if n not in SCENARIOS]
    if unknown:
        print(f"Unknown group: {', '.join(unknown)}. Choose from: {', '.join(SCENARIOS)}")
        return 2
    names = names or list(SCENARIOS)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    print(f"Running {len(names)} group(s) in Gazebo without a window; this takes a few minutes.", flush=True)

    def start(item):
        i, name = item
        time.sleep(6 * i if i < 4 else 0)        # starting all at once overloads the computer
        with tempfile.TemporaryDirectory(prefix="robox_sensors_") as d:
            out, log = Path(d) / "r.json", Path(d) / "log"
            with open(log, "wb") as f:
                try:
                    subprocess.run([sys.executable, __file__, "--worker", name, str(i), str(out)], stdout=f,
                                   stderr=subprocess.STDOUT, timeout=400)
                except subprocess.TimeoutExpired:
                    pass
            if out.exists():
                return json.loads(out.read_text())
            return [{"id": SCENARIOS[name][2], "name": f"'{name}' checks", "status": "NOT RUN",
                     "detail": log.read_text(errors="replace")[-300:]}]

    with ThreadPoolExecutor(4) as pool:
        results = [r for part in pool.map(start, enumerate(names)) for r in part]
    base = ROOT / "data" / "logs" / f"sensors_{stamp}"
    base.with_suffix(".json").write_text(json.dumps(results, indent=1))
    rows = [f"| {r['id']} | {r['name']} | **{r['status']}** | {r['detail'].replace(chr(10), ' ').replace('|', '/')} |" for r in results]
    base.with_suffix(".md").write_text(
        f"# Sensor and actuator test in Gazebo, {stamp}\n\nCompares the simulated parts with their settings, not with the real robot.\n\n"
        "| ID | Check | Result | Measured |\n|---|---|---|---|\n" + "\n".join(rows) + "\n")
    for r in results:
        print(f"{r['status']:8}{r['id']:8}{r['name']}\n{'':16}{r['detail']}")
    passed = sum(r["status"] == "PASS" for r in results)
    print(f"\nSensors and actuators: {passed} of {len(results)} passed.\nReport: {base}.md")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    if sys.argv[1:2] == ["--worker"]:
        worker(*sys.argv[2:5])
    sys.exit(main(sys.argv[1:]))
