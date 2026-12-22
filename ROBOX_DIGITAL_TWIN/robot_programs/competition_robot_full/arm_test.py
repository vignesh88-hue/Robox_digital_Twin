# Finds the four arm angles for settings.py. Open it in Thonny, robot on the USB cable, battery switched ON, press Run (F5).
# Put the basket behind the robot, its handle across the robot, as it stands in the pick-up zone.
# The arm must reach BEHIND the robot: the program backs into the station. If your arm works at the front, leave BASKET = 0.
import time

import settings as S
from XRPLib.servo import Servo

servo = Servo.get_default_servo(S.SERVO)
now = S.ARM_STOW
names = {"stow": S.ARM_STOW, "pick": S.ARM_PICK, "carry": S.ARM_CARRY, "release": S.ARM_RELEASE}


def go(angle, speed=60):
    """Slowly, so that nothing breaks when an angle is wrong."""
    global now
    angle = min(200.0, max(0.0, angle))
    steps = max(1, int(abs(angle - now) * 50 / speed))
    for k in range(1, steps + 1):
        servo.set_angle(now + (angle - now) * k / steps)
        time.sleep_ms(20)
    now = angle


def show():
    print("\nCopy these lines into settings.py:")
    for name in ("stow", "pick", "carry", "release"):
        print("ARM_%s = %.1f" % (name.upper(), names[name]))
    print("HOOK_BEHIND = ?    # ruler: wheel axle back to the middle of the hook, arm at the pick angle, in mm")


print("""
  90           the arm goes to 90 degrees (0 to 200); go in small steps near the ends
  + or -       2 degrees more or less
  = pick       remember this angle as pick (also: stow, carry, release)
  pick         go to the remembered angle (also: stow, carry, release)
  try          lift the basket, hold it 3 s, put it down, let go
  free         servo without force, move it by hand
  end          show the lines for settings.py

What each angle must do
  pick     the hook passes through the opening of the handle without touching it, when the robot rolls backwards
  carry    the basket hangs at least 15 mm above the floor and does not touch the robot
  release  the basket stands on the floor and the hook is free of the handle (mostly the same as pick)
  stow     no part of the arm in front of the line sensors or the sonar, nothing touches the floor
""")
print("The arm moves to %.0f degrees now." % now)
servo.set_angle(now)
while True:
    text = input("%.0f > " % now).strip().lower()
    try:
        if text == "end":
            break
        elif text in ("+", "-"):
            go(now + (2 if text == "+" else -2))
        elif text.startswith("="):
            if text[1:].strip() in names:
                names[text[1:].strip()] = now
                print("remembered:", names)
            else:
                print("= stow, = pick, = carry or = release")
        elif text in names:
            go(names[text])
        elif text == "try":
            go(names["pick"])
            time.sleep_ms(500)
            go(names["carry"])
            time.sleep_ms(3000)
            go(names["release"])
        elif text == "free":
            servo.free()
        elif text:
            go(float(text))
    except ValueError:
        print("not understood")
show()
