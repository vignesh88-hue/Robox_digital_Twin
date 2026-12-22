"""The one hobby servo on GPIO16. It pulls the arm to the commanded angle with limited torque.

Until the first command, and after free(), it does not pull and only the gear friction holds the arm.
Friction and speed limit are in the simulated arm joint (robox.urdf.xacro).
"""
import math

POSITIONS = ("stowed", "pickup", "lift", "carry", "release")


class Servo:
    def __init__(self, settings):
        self.s = settings
        self.target = None                      # arm angle in rad, None = released

    def to_arm(self, servo_deg):
        """Arm angle in rad for a servo command in degrees (0 to 200, as in XRPLib)."""
        servo_deg = max(0.0, min(200.0, servo_deg))
        return math.radians(self.s["zero_deg"] + self.s["direction"] * servo_deg)

    def to_servo(self, arm_deg):
        """Servo command in degrees for an arm angle in degrees."""
        return (arm_deg - self.s["zero_deg"]) / self.s["direction"]

    def set_angle(self, servo_deg):
        self.set_arm(self.to_arm(servo_deg))

    def set_arm(self, arm_rad):
        low, high = math.radians(self.s["min_angle"]), math.radians(self.s["max_angle"])
        self.target = max(low, min(high, arm_rad))

    def free(self):
        self.target = None

    def step(self, arm_rad):
        """Torque in N m on the arm joint."""
        if self.target is None:
            return 0.0
        limit = self.s["hold_torque_n_m"]
        return max(-limit, min(limit, self.s["stiffness_n_m_rad"] * (self.target - arm_rad)))
