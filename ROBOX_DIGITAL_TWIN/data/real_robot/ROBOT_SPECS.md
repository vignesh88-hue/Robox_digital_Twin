# ROBOX 2026 — Real Robot Specifications

## 1. Controller, Firmware & Software

| Parameter | Value | Unit | Source | Status |
|---|---|---|---|---|
| Controller | SparkFun XRP Controller (Beta) / Raspberry Pi Pico W / RP2040 | — | User prompt & `sys.implementation._machine` | DATASHEET |
| MicroPython firmware | `SPARKFUN_XRP_CONTROLLER_BETA-20260406-v1.28.0.uf2` (RP2040, 3421 blocks, `0xe48bff56`) | — | `Phase1/firmware/`, verified via Thonny Shell reboot banner | MEASURED |
| Previous firmware (replaced) | Generic `Raspberry Pi Pico W with RP2040` `v1.29.0` (2026-08-24) | — | Thonny Shell screenshot (conversation) | MEASURED |
| XRPLib version | `26.10.1` (`V2026.10.1`) | — | `Phase1/vendor/XRPLib/` & `XRP_MicroPython-2026.10.1.zip` | CODE |
| Wireless policy | Wi-Fi and Bluetooth disabled during competition | — | Rule 18; `config.py` (`DISABLE_WIFI_AND_BLE = True`) | CODE |
| `ble.blerepl` / `webserver` / `phew` | Not installed / not imported | — | `Phase1/main.py`, `ROBOX_2026/main.py` | CODE |

## 2. Pin Mapping (Verified vs. `SPARKFUN_XRP_CONTROLLER_BETA v1.28.0/pins.csv`)

| Signal | GPIO | `Pin.board` Alias | Source | Status |
|---|---|---|---|---|
| Left Motor Encoder A | GPIO4 | `MOTOR_L_ENCODER_A` | `ROBOX_2026/config.py` & `pins.csv` | DATASHEET |
| Left Motor Encoder B | GPIO5 | `MOTOR_L_ENCODER_B` | `ROBOX_2026/config.py` & `pins.csv` | DATASHEET |
| Left Motor Phase / IN1 | GPIO6 | `MOTOR_L_IN_1` | `ROBOX_2026/config.py` & `pins.csv` | DATASHEET |
| Left Motor PWM / IN2 | GPIO7 | `MOTOR_L_IN_2` | `ROBOX_2026/config.py` & `pins.csv` | DATASHEET |
| Right Motor Encoder A | GPIO12 | `MOTOR_R_ENCODER_A` | `ROBOX_2026/config.py` & `pins.csv` | DATASHEET |
| Right Motor Encoder B | GPIO13 | `MOTOR_R_ENCODER_B` | `ROBOX_2026/config.py` & `pins.csv` | DATASHEET |
| Right Motor Phase / IN1 | GPIO14 | `MOTOR_R_IN_1` | `ROBOX_2026/config.py` & `pins.csv` | DATASHEET |
| Right Motor PWM / IN2 | GPIO15 | `MOTOR_R_IN_2` | `ROBOX_2026/config.py` & `pins.csv` | DATASHEET |
| Servo 1 | GPIO16 | `SERVO_1` | `ROBOX_2026/config.py` & `calibration.json` | DATASHEET |
| Servo 2 (see Disagreement below) | GPIO17 | `SERVO_2` | `pins.csv` & user Thonny `test_servo.py` screenshot | DATASHEET |
| IMU I2C1 SDA | GPIO18 | `I2C_SDA_1` | `ROBOX_2026/config.py` & `pins.csv` | DATASHEET |
| IMU I2C1 SCL | GPIO19 | `I2C_SCL_1` | `ROBOX_2026/config.py` & `pins.csv` | DATASHEET |
| Ultrasonic Trigger | GPIO20 | `RANGE_TRIGGER` | `ROBOX_2026/config.py` & `pins.csv` | DATASHEET |
| Ultrasonic Echo | GPIO21 | `RANGE_ECHO` | `ROBOX_2026/config.py` & `pins.csv` | DATASHEET |
| User Button | GPIO22 | `BOARD_USER_BUTTON` | `ROBOX_2026/config.py` & `pins.csv` | DATASHEET |
| Left IR Sensor | GPIO26 | `LINE_L` | `ROBOX_2026/config.py` & `pins.csv` | DATASHEET |
| Right IR Sensor | GPIO27 | `LINE_R` | `ROBOX_2026/config.py` & `pins.csv` | DATASHEET |
| VIN / Battery ADC | GPIO28 | `BOARD_VIN_MEASURE` | `ROBOX_2026/config.py` & `pins.csv` | DATASHEET |
| Onboard LED | EXT_GPIO0 | `LED` | `ROBOX_2026/config.py` & `pins.csv` | DATASHEET |

## 3. Chassis & Wheel Geometry

| Parameter | Value | Unit | Source | Status |
|---|---|---|---|---|
| `wheel_diameter_mm` | `73.99` | mm | User measurement; `ROBOX_2026/data/calibration.json` | MEASURED |
| `wheel_separation_mm` | `149.98` | mm | User measurement; `ROBOX_2026/data/calibration.json` | MEASURED |
| Wheel circumference (`pi * 73.99`) | `232.45` | mm/rev | Calculated from `wheel_diameter_mm` | ESTIMATE |
| Robot mass | `NOT FOUND` | g | Not measured in project or conversation | NOT FOUND |
| Center of mass / inertia | `NOT FOUND` | — | Not measured in project or conversation | NOT FOUND |
| IR sensor height above floor | `NOT FOUND` | mm | Not measured in project or conversation | NOT FOUND |
| IR sensor spacing (L to R) | `NOT FOUND` | mm | Not measured in project or conversation | NOT FOUND |
| IR sensor forward offset from axle | `NOT FOUND` | mm | Not measured in project or conversation | NOT FOUND |
| Ultrasonic height / forward offset | `NOT FOUND` | mm | Not measured in project or conversation | NOT FOUND |

## 4. Encoders & Motors

| Parameter | Value | Unit | Source | Status |
|---|---|---|---|---|
| `battery_v_at_cal` | `6.41` | V | `motor_calibration_offline.py` (`/motor_cal.json`) | MEASURED |
| `left_deadband` | `0.10` | normalized effort (0–1) | `/motor_cal.json`; `data/calibration.json` | MEASURED |
| `right_deadband` | `0.12` | normalized effort (0–1) | `/motor_cal.json`; `data/calibration.json` | MEASURED |
| `left_invert` / `right_invert` | `false` / `false` | bool | `data/calibration.json` | CODE |
| `left_flip_dir` / `right_flip_dir` | `true` / `false` | bool | `test_encoders.py` & `data/calibration.json` | MEASURED |
| `counts_per_rev` (**newest**) | `736.11` | counts/rev | `data/calibration.json` (tuned from 250 mm -> 260/258 mm test) | ESTIMATE |
| `mm_per_count` (at `736.11`) | `0.3158` | mm/count | Calculated: `pi * 73.99 / 736.11` | ESTIMATE |
| Max wheel speed / stall torque | `NOT FOUND` | — | Not measured in project or conversation | NOT FOUND |

### Disagreements for `counts_per_rev`
1. `585.0` counts/rev — `XRPLib/encoder.py` nominal (`12 * (30/14)*(28/16)*(36/9)*(26/8)`), **DATASHEET**.
2. `580.5` counts/rev — avg of 1-turn manual test (`LEFT=576`, `RIGHT=585`), **MEASURED** (earlier).
3. `762.61` counts/rev — calculated after 250 mm command moved `190.3 mm`, **ESTIMATE** (earlier).
4. **`736.11` counts/rev (NEWEST)** — calculated after 250 mm command moved `260 mm` forward / `258 mm` back, **ESTIMATE** (`data/calibration.json`).

## 5. IMU (Gyroscope)

| Parameter | Value | Unit | Source | Status |
|---|---|---|---|---|
| IMU chip | LSM6DSO on I2C1 (default addr `0x6A`) | — | `XRPLib/imu.py` | DATASHEET |
| Internal gyro offsets | `[1165.6, -688.4, 794.8]` | raw | `imu_calibration.py` output (conversation) | MEASURED |
| `gyro_z_bias_dps` | `-187.426` | raw/mdps (reported by `get_gyro_z_rate()`) | `imu_calibration.py` & `data/calibration.json` | MEASURED |
| 5-second stationary yaw drift | `-0.373` | deg | `imu_calibration.py` output (conversation) | MEASURED |
| Yaw after 90 deg CW rotation | `-91.36` | deg | `imu_calibration.py` output (conversation) | MEASURED |
| `turn_right_sign` | `-1` | sign | `data/calibration.json` | MEASURED |
| `gyro_z_scale` | `0.9851` | factor | `data/calibration.json` (`90 / 91.36`) | MEASURED |

## 6. IR Reflectance Sensors

| Parameter | Value | Unit | Source | Status |
|---|---|---|---|---|
| `left_white` | `0.868` | normalized ADC (0–1) | `ir_calibration.py` & `data/calibration.json` | MEASURED |
| `left_black` | `0.938` | normalized ADC (0–1) | `ir_calibration.py` & `data/calibration.json` | MEASURED |
| `right_white` | `0.861` | normalized ADC (0–1) | `ir_calibration.py` & `data/calibration.json` | MEASURED |
| `right_black` | `0.937` | normalized ADC (0–1) | `ir_calibration.py` & `data/calibration.json` | MEASURED |
| `left_threshold` | `0.903` | normalized ADC (0–1) | `ir_calibration.py` & `data/calibration.json` | ESTIMATE |
| `right_threshold` | `0.899` | normalized ADC (0–1) | `ir_calibration.py` & `data/calibration.json` | ESTIMATE |
| `black_is_higher` | `true` | bool | `ir_calibration.py` & `data/calibration.json` | MEASURED |
| Raw black–white span (L / R) | `0.070` / `0.076` | normalized ADC | Derived from `ir_calibration.py` output | ESTIMATE |

## 7. Ultrasonic Rangefinder (HC-SR04)

| Parameter | Value | Unit | Source | Status |
|---|---|---|---|---|
| True ruler test distance | `120.0` | mm | `ultrasonic_calibration.py` output (conversation) | MEASURED |
| Measured average (25/25 valid) | `126.9` | mm | `ultrasonic_calibration.py` output (conversation) | MEASURED |
| `offset_mm` | `-6.9` | mm | `data/calibration.json` | MEASURED |
| `max_valid_mm` | `2500.0` | mm | `data/calibration.json` | CODE |
| Timeout sentinel | `65535` | — | `XRPLib/rangefinder.py` (`timeout_us = 30000`) | DATASHEET |

## 8. Servo Mechanism

| Parameter | Value | Unit | Source | Status |
|---|---|---|---|---|
| `stow_deg` | `90` | deg | User report; `data/calibration.json` | MEASURED |
| `pickup_deg` | `45` | deg | User report; `data/calibration.json` | MEASURED |
| `carry_deg` | `30` | deg | User report; `data/calibration.json` | MEASURED |
| `release_deg` | `90` | deg | User report; `data/calibration.json` | MEASURED |
| `min_us` / `max_us` | `NOT FOUND` | µs | `data/calibration.json` (`null`) | NOT FOUND |
| Arm length / linkage geometry | `NOT FOUND` | mm | Not measured in project or conversation | NOT FOUND |

### Disagreement for Servo Pin
- `SERVO_1` / `GPIO16` — User initial prompt & `ROBOX_2026/config.py` & `data/calibration.json` (**CODE**).
- `SERVO_2` / `GPIO17` — User's Thonny screenshot edit (`=== TEST: SERVO_1 (GPIO17) ===`) and question "where to change the pin no of servo" (conversation). No final confirmation of which header stayed wired.

## 9. Motion & Line-Following Control Parameters

| Controller / Parameter | Value | Unit | Source | Status |
|---|---|---|---|---|
| `MotionController.heading_pid` | `kp=0.025, ki=0.0, kd=0.004, out=[-0.35, 0.35]` | — | `control/turn_controller.py` | CODE |
| `MotionController.turn_pid` | `kp=0.018, ki=0.0, kd=0.003, out=[-0.55, 0.55]` | — | `control/turn_controller.py` | CODE |
| `LineFollower` (v1, older) | `kp=0.48, ki=0.0, kd=0.06, out=[-0.65, 0.65], base_effort=0.22, on_black_level=0.55` | — | `control/line_follower.py` | CODE |
| `LineFollowerV2` (**newest**) | `KP=0.30, KI=0.0, KD=0.008, D_ALPHA=0.35, IR_ALPHA=0.50, OUT_LIM=0.40, BASE=0.28, BASE_CURVE=0.18, BLACK_ON=0.60, BLACK_OFF=0.35, SIDE_E=0.35, SIDE_MEM_MM=60.0, WHITE_CONFIRM=3, PIVOT=0.30, PIVOT_MAX_DEG=110, SWEEP_MAX_DEG=220, REACQ_SLOW_MS=200, LOOP_MS=20` | — | `control/line_follower_v2.py` | CODE |

## 10. Official ROBOX 2026 Arena Constants (from `config.py` / Rulebook Summary)

| Parameter | Value | Unit | Source | Status |
|---|---|---|---|---|
| `ARENA_SIZE_MM` | `3150` | mm | `ROBOX_2026/config.py` | DATASHEET |
| `GRID_ROWS` × `GRID_COLS` | `9 × 9` | cells | `ROBOX_2026/config.py` | DATASHEET |
| `CELL_SIZE_MM` | `350` | mm | `ROBOX_2026/config.py` | DATASHEET |
| `LINE_WIDTH_MM` | `19` | mm | `ROBOX_2026/config.py` | DATASHEET |
| `MAZE_ROWS` × `MAZE_COLS` | `5 × 5` | cells | `ROBOX_2026/config.py` | DATASHEET |
| `MAZE_CELL_SIZE_MM` | `350` | mm | `ROBOX_2026/config.py` | DATASHEET |
| `MAZE_MIN_CORRIDOR_MM` | `338` | mm | `ROBOX_2026/config.py` | DATASHEET |
| `MAZE_WALL_HEIGHT_MM` | `150` | mm | `ROBOX_2026/config.py` | DATASHEET |
| `OBSTACLE_SIZE_MM` | `120` | mm | `ROBOX_2026/config.py` | DATASHEET |
| `ROADBLOCK_DEPTH_MM` | `120` | mm | `ROBOX_2026/config.py` | DATASHEET |
| `GAP_LENGTH_MM` | `700` | mm | `ROBOX_2026/config.py` | DATASHEET |
| `ROADBLOCK_STOP_MIN_MM` / `MAX_MM` | `100` / `300` | mm | `ROBOX_2026/config.py` | DATASHEET |
| `DROP_ZONE_SIZE_MM` | `200` | mm | `ROBOX_2026/config.py` | DATASHEET |
| `PAR_TIME_S` / `MAX_TIME_S` | `300` / `480` | s | `ROBOX_2026/config.py` | DATASHEET |
