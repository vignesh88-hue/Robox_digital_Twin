"""Checks of the sensor and actuator models without Gazebo. Run:  bash scripts/robot.sh test-models"""
import math
import random
import statistics
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from robox_simulation import params
from robox_simulation.actuators.battery import Battery, interpolate
from robox_simulation.actuators.motor import Motor
from robox_simulation.actuators.servo import POSITIONS, Servo
from robox_simulation.adapters.speed_control import PID, SpeedControl, voltage_scale
from robox_simulation.sensors.encoder import Encoder
from robox_simulation.sensors.imu import Imu
from robox_simulation.sensors.line_sensor import LineSensor, Surface, TapeMap
from robox_simulation.sensors.ultrasonic import Ultrasonic

ALL = params.load("")
DT = 0.001


def section(name, **changes):
    return {**ALL[name], **changes}


def rng(seed=1):
    return random.Random(seed)


class Settings(unittest.TestCase):
    def test_override(self):
        p = params.load("battery.used=0.5 motor.gain_right=1.0")
        self.assertEqual((p["battery"]["used"], p["motor"]["gain_right"]), (0.5, 1.0))
        self.assertEqual(p["motor"]["gain_left"], ALL["motor"]["gain_left"])

    def test_unknown_name_is_refused(self):
        with self.assertRaises(Exception):
            params.load("battery.typo=1")


class MotorModel(unittest.TestCase):
    def torque_after_friction(self, effort, volts, speed, **changes):
        s = section("motor", ripple=0, **changes)
        m, c = Motor(s, 1.0, rng()), params.motor_constants(s)
        m.set_effort(effort)
        total = sum(m.step(i * DT, DT, volts, speed) for i in range(1000)) / 1000
        return total - c["friction"] - c["drag"] * speed, m

    def test_matches_data_sheet_points(self):
        stall, m = self.torque_after_friction(1.0, 6.0, 0.0)
        self.assertAlmostEqual(stall, 0.098, delta=0.001)
        self.assertAlmostEqual(m.amps, 0.70, delta=0.01)
        top, _ = self.torque_after_friction(1.0, 6.0, 240 * math.pi / 30)
        self.assertAlmostEqual(top, 0.0, delta=0.001)

    def test_dead_band(self):
        self.assertLess(self.torque_after_friction(0.10, 6.0, 0)[0], 0)
        self.assertGreater(self.torque_after_friction(0.14, 6.0, 0)[0], 0)

    def test_pwm_average_equals_effort(self):
        m = Motor(section("motor"), 1.0, rng())
        for effort in (0.0, 0.013, 0.3, -0.555, 1.0):
            m.set_effort(effort)
            mean = sum(m.pulse(0.0003 + i * DT, DT) for i in range(1000)) / 1000
            self.assertAlmostEqual(mean, abs(effort), delta=0.001)

    def test_direction_limit_and_gain(self):
        s = section("motor", ripple=0, pwm_pulses=False)
        a, b = Motor(s, 1.0, rng()), Motor(s, 0.96, rng())
        a.set_effort(-5)
        b.set_effort(-1)
        self.assertEqual(a.effort, -1)
        ta, tb = a.step(0, DT, 6, 0), b.step(0, DT, 6, 0)
        self.assertLess(ta, 0)
        self.assertAlmostEqual(tb / ta, 0.96)

    def test_torque_ripple_size(self):
        s = section("motor", pwm_pulses=False)
        m = Motor(s, 1.0, rng())
        m.set_effort(1)
        t = [m.step(i * DT, DT, 6, 0) for i in range(200000)]
        self.assertAlmostEqual(statistics.pstdev(t) / statistics.mean(t), s["ripple"], delta=0.008)


class BatteryModel(unittest.TestCase):
    def test_sag_and_use(self):
        b = Battery(section("battery"))
        rest = b.step(DT, 0)
        loaded = b.step(DT, 1.4)
        self.assertAlmostEqual(rest - loaded, 1.4 * ALL["battery"]["resistance_ohm"], delta=0.001)
        b.step(3600, 0.92)                                  # 1 A for one hour out of 2 Ah
        self.assertAlmostEqual(b.used, 0.5, delta=0.001)
        self.assertLess(b.step(DT, 0), rest)

    def test_curve(self):
        self.assertEqual([interpolate(x, [0, 1, 2], [5, 3, 0]) for x in (-1, 0.5, 2, 9)], [5, 4, 0, 0])


class ServoModel(unittest.TestCase):
    def test_no_force_until_commanded_and_when_free(self):
        s = Servo(section("servo"))
        self.assertEqual(s.step(1.0), 0)
        s.set_angle(90)
        self.assertGreater(s.step(0.0), 0)
        s.free()
        self.assertEqual(s.step(0.0), 0)

    def test_force_limit_and_named_positions(self):
        cfg = section("servo")
        s = Servo(cfg)
        s.set_angle(180)
        self.assertAlmostEqual(s.step(0.0), cfg["hold_torque_n_m"])
        for name in POSITIONS:
            self.assertTrue(cfg["min_angle"] <= cfg[name] <= cfg["max_angle"], name)
            self.assertAlmostEqual(s.to_servo(math.degrees(s.to_arm(cfg[name]))), cfg[name])


class EncoderModel(unittest.TestCase):
    def test_turns_there_and_back(self):
        e = Encoder(section("encoder"), rng())
        e.update(0.0)
        steps = 5000
        for i in range(steps + 1):
            c = e.update(2 * math.pi * 3 * i / steps)
        self.assertAlmostEqual(c, 3 * 585, delta=1)
        for i in range(steps, -1, -1):
            c = e.update(2 * math.pi * 3 * i / steps)
        self.assertAlmostEqual(c, 0, delta=1)

    def test_resolution_and_lost_counts(self):
        for per_rev, missed in ((585, 0.0), (1000, 0.0), (585, 0.1)):
            e = Encoder(section("encoder", counts_per_rev=per_rev, missed_chance=missed), rng())
            for i in range(20001):
                c = e.update(2 * math.pi * 20 * i / 20000)
            self.assertAlmostEqual(c / (20 * per_rev), 1 - missed, delta=0.01)


class ImuModel(unittest.TestCase):
    def still(self, seconds, seed=1, **changes):
        imu = Imu(section("imu", **changes), rng(seed))
        rows = []
        for _ in range(int(seconds * 208)):
            imu.update([0, 0, 0], [0, 0, 1000])
            rows.append((imu.gyro[2], imu.acc[2]))
        return imu, rows

    def test_noise_and_rounding(self):
        _, rows = self.still(20, gyro_drift_dps=0)
        g = [r[0] for r in rows]
        self.assertAlmostEqual(statistics.pstdev(g), math.hypot(38, 70 / math.sqrt(12)), delta=5)
        self.assertTrue(all(abs(v / 70 - round(v / 70)) < 1e-9 for v in g))

    def test_bias_differs_per_seed(self):
        biases = [self.still(0.02, seed)[0].gyro_bias[2] for seed in range(300)]
        self.assertAlmostEqual(statistics.pstdev(biases), ALL["imu"]["gyro_bias_dps"], delta=0.12)

    def test_drift_grows_with_square_root_of_time(self):
        change = []
        for seed in range(60):
            imu = Imu(section("imu"), rng(seed))
            first = imu.gyro_bias[2]
            for _ in range(100 * 208):
                imu.update([0] * 3, [0] * 3)
            change.append(imu.gyro_bias[2] - first)
        self.assertAlmostEqual(statistics.pstdev(change), ALL["imu"]["gyro_drift_dps"] * 10, delta=3 * ALL["imu"]["gyro_drift_dps"])

    def test_range_limit(self):
        imu = Imu(section("imu"), rng())
        imu.update([0, 0, 9999], [99999, 0, 0])
        self.assertAlmostEqual(imu.gyro[2], 2e6, delta=70)
        self.assertAlmostEqual(imu.acc[0], 16000, delta=1)


class UltrasonicModel(unittest.TestCase):
    H = [math.radians(-20 + 40 * i / 60) for i in range(61)]
    V = [math.radians(-10 + i) for i in range(21)]

    def sensor(self, **changes):
        return Ultrasonic(section("ultrasonic", dropout=0, false_echo=0, **changes), rng())

    def wall(self, x, turn_deg=0, half_width=None):
        """Rays hitting an endless flat wall x metres ahead (or a strip of it)."""
        n = (math.cos(math.radians(turn_deg)), math.sin(math.radians(turn_deg)))
        rows = []
        for v in self.V:
            row = []
            for h in self.H:
                d = math.cos(v) * (math.cos(h) * n[0] + math.sin(h) * n[1])
                r = x * n[0] / d if d > 0.01 else math.inf
                if half_width and abs(r * math.cos(v) * math.sin(h)) > half_width:
                    r = math.inf
                row.append(r)
            rows.append(row)
        return rows

    def test_flat_wall(self):
        s = self.sensor()
        for x in (0.1, 0.5, 1.0, 3.0):
            self.assertAlmostEqual(s.echo(self.wall(x), self.H, self.V), x, delta=0.01)

    def test_floor_in_front_of_a_wall_does_not_shorten_the_distance(self):
        """The sensor sits 30 mm above the floor; the quiet floor echo comes just before the wall's."""
        s = self.sensor()
        for x in (0.18, 0.20, 0.25, 0.30):
            rows = [[min(r, 0.03 / math.sin(-v)) if v < 0 else r for r in row]
                    for v, row in zip(self.V, self.wall(x))]
            self.assertAlmostEqual(s.echo(rows, self.H, self.V), x, delta=0.01, msg=str(x))

    def test_distance_scale_uses_speed_of_sound(self):
        got = statistics.mean(self.sensor().reading(1.0) for _ in range(500))
        # XRPLib assumes 29.1 us per cm; at 25 C sound needs 28.87
        self.assertAlmostEqual(got, 100 * 28.87 / 29.1 + ALL["ultrasonic"]["offset_cm"], delta=0.1)

    def test_noise(self):
        s = self.sensor()
        self.assertAlmostEqual(statistics.pstdev(s.reading(1.0) for _ in range(2000)), 0.2, delta=0.02)

    def test_invalid_readings(self):
        s, bad = self.sensor(), ALL["ultrasonic"]["invalid_value"]
        self.assertEqual([s.reading(d) for d in (None, 0.0, 0.01, 4.2)], [bad] * 4)
        near = [[-math.inf] * 61 for _ in range(21)]
        self.assertEqual(s.echo(near, self.H, self.V), 0.0)
        self.assertIsNone(s.echo([[math.inf] * 61] * 21, self.H, self.V))

    def test_small_far_object_is_not_heard(self):
        s = self.sensor()
        self.assertIsNotNone(s.echo(self.wall(1.0, half_width=0.06), self.H, self.V))
        self.assertIsNone(s.echo(self.wall(3.5, half_width=0.01), self.H, self.V))

    def test_dropout_and_false_echo_rate(self):
        s = Ultrasonic(section("ultrasonic", dropout=0.1, false_echo=0.05), rng())
        r = [s.reading(1.0) for _ in range(5000)]
        self.assertAlmostEqual(sum(v > 1000 for v in r) / 5000, 0.1, delta=0.02)
        self.assertAlmostEqual(sum(v < 95 for v in r) / 5000, 0.045, delta=0.015)


class LineSensorModel(unittest.TestCase):
    TAPE = TapeMap([(0, 0, math.radians(90), 1.0, 0.019)])         # along y
    WHITE, BLACK = ALL["line_sensor"]["white"], ALL["line_sensor"]["black"]

    def settled(self, x, height=0.0075, offset=0.0, **changes):
        s = LineSensor(section("line_sensor", **changes), offset, self.TAPE, rng())
        return statistics.mean([s.update(x, 0.1, height, 0.005) for _ in range(300)][20:])

    def test_black_white_and_edge(self):
        self.assertAlmostEqual(self.settled(0), self.BLACK, delta=0.002)
        self.assertAlmostEqual(self.settled(0.05), self.WHITE, delta=0.002)
        self.assertTrue(0.25 < (self.settled(0.0095) - self.WHITE) / (self.BLACK - self.WHITE) < 0.75)

    def test_flaws_of_floor_and_tape(self):
        s = section("line_sensor", floor_uneven=0.02, glare_share=0.3, glare_loss=0.5)
        a, b, other = Surface(s, 5), Surface(s, 5), Surface(s, 6)
        places = [(x / 25, y / 25) for x in range(40) for y in range(40)]
        floor = [a.floor(*p) for p in places]
        self.assertEqual(floor, [b.floor(*p) for p in places])
        self.assertNotEqual(floor, [other.floor(*p) for p in places])
        self.assertTrue(0.005 < max(map(abs, floor)) <= 0.02)
        shiny = [a.blackness(*p) for p in places]
        self.assertEqual(set(shiny), {0.5, 1.0})
        self.assertAlmostEqual(shiny.count(0.5) / len(shiny), 0.3, delta=0.05)

    def test_lifted_reads_dark(self):
        self.assertGreater(self.settled(0.05, height=0.05), 0.9)

    def test_noise_and_response(self):
        s = LineSensor(section("line_sensor", response_ms=20, noise=0), 0, self.TAPE, rng())
        s.update(0.05, 0, 0.0075, DT)
        for _ in range(20):
            v = s.update(0, 0, 0.0075, DT)
        self.assertAlmostEqual((v - self.WHITE) / (self.BLACK - self.WHITE), 1 - math.exp(-1), delta=0.01)

    def test_tape_map(self):
        t = TapeMap([(1, 1, math.radians(45), 0.4, 0.02)])
        self.assertTrue(t.is_black(1.1, 1.1))
        self.assertFalse(t.is_black(1.1, 0.9))
        self.assertFalse(t.is_black(1.2, 1.2))

    def test_world_file(self):
        t = TapeMap.from_world(Path(__file__).parents[2] / "gazebo_simulation/worlds/sensor_test.sdf")
        self.assertEqual(t.count, 8)
        self.assertTrue(t.is_black(-1.2, 2.0))
        self.assertFalse(t.is_black(-1.2, 2.02))


class SpeedController(unittest.TestCase):
    def test_pid_limits_and_done(self):
        p = PID(kp=1, min_output=0.2, max_output=0.5, tolerance=0.1, tolerance_count=2)
        self.assertEqual(p.update(9, 0), 0.5)
        self.assertEqual(p.update(-9, 10), -0.5)
        self.assertEqual(p.update(0.05, 20), 0.2)
        self.assertFalse(p.is_done())
        p.update(0.05, 30)
        self.assertTrue(p.is_done())

    def test_low_battery_gets_more_effort(self):
        self.assertAlmostEqual(voltage_scale(6.0), 1.0)
        self.assertGreater(voltage_scale(4.5), 1.3)
        self.assertEqual(voltage_scale(0), 1.6)

    def test_reaches_speed_with_the_motor_model(self):
        s = section("motor", ripple=0, pwm_pulses=False)
        for gain in (1.0, 0.96):
            m, c, control = Motor(s, gain, rng()), params.motor_constants(s), SpeedControl(585)
            control.set_rpm(90)
            speed = angle = 0.0
            for i in range(3000):
                if i % 20 == 0:
                    m.set_effort(control.update(int(angle / 2 / math.pi * 585), i))
                force = m.step(i * DT, DT, 6, speed) - c["friction"] - c["drag"] * speed
                speed = max(0.0, speed + force / 0.0005 * DT)
                angle += speed * DT
            self.assertAlmostEqual(speed * 30 / math.pi, 90, delta=8)


if __name__ == "__main__":
    unittest.main()
