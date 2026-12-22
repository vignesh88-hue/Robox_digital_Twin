# Calibration & Real-World Test History

Chronological log extracted from project files and conversation history:

1. **Firmware fix:** Initial board had generic `Raspberry Pi Pico W v1.29.0` (2026-08-24), causing `XRPLib` `NotImplementedError`. Flashed `SPARKFUN_XRP_CONTROLLER_BETA-20260406-v1.28.0.uf2` via `machine.bootloader()` to `/run/media/kundhan/RPI-RP2/`.
2. **Encoder direction:** Spinning left wheel forward returned negative counts while right returned positive. Fixed by setting `flip_dir=True` on left encoder (`left_flip_dir=True`, `right_flip_dir=False`).
3. **Physical wheel measurements:** `wheel_diameter_mm = 73.99 mm`, `wheel_separation_mm = 149.98 mm`.
4. **Encoder count test:** `LEFT total=576`, `RIGHT total=585` (matched 1 full turn against XRPLib nominal `585.0`).
5. **IMU test:** Internal offsets `[1165.6, -688.4, 794.8]`, `gyro_z_bias_dps = -187.426`, `5s yaw drift = -0.373 deg`, `90 deg CW -> -91.36 deg` (`turn_right_sign = -1`, `gyro_z_scale = 0.9851`).
6. **IR test:** Matte white `L=0.868, R=0.861`; 19 mm black tape `L=0.938, R=0.937`; thresholds `L=0.903, R=0.899`, `black_is_higher=True`.
7. **Ultrasonic test:** Ruler `120.0 mm`, avg `126.9 mm` (`25/25` valid), `offset_mm = -6.9 mm`.
8. **Offline motor deadband test:** Initial run saw `battery_v = 1.45` (`ABORT_LOW_VOLTAGE`) because plugging USB back in re-ran `main.py` and overwrote `/motor_cal.json`. Fixed guard in `motor_calibration_offline.py`; valid battery-only result: `battery_v = 6.41 V`, `left_deadband = 0.10`, `right_deadband = 0.12`, `status = OK`.
9. **Servo positions:** `stow = 90°`, `pickup = 45°`, `carry = 30°`, `release = 90°`.
10. **Distance calibration (Phase 5):**
    - First `250 mm` test moved `1835 mm` forward and `1705 mm` back (bug: opposite encoder signs cancelled in `abs(lc + rc)` until `8000 ms` timeout). Fixed by using `0.5 * (abs(lc) + abs(rc))`.
    - Second `250 mm` test moved `190.3 mm` → updated `counts_per_rev` to `762.61`.
    - Third `250 mm` test moved `260 mm` forward / `258 mm` back → updated `counts_per_rev` to **`736.11`**.
    - User reported `90 deg` turns looked good.
11. **Line following (Phase 6):**
    - Initial v1 (`kp=0.32, kd=0.05, base=0.28`) drove straight past sharp 90° right turns.
    - Updated v1 (`kp=0.48, kd=0.06, base=0.22`, pivot `±0.26`).
    - Integrated `line_follower_v2.py` (hysteresis `0.60/0.35`, EMA filter `0.50`, `D_ALPHA=0.35`, `KP=0.30`, `KD=0.008`, `BASE=0.28`, `BASE_CURVE=0.18`, `FOLLOW/PIVOT_SIDE/SWEEP/LOST`).
