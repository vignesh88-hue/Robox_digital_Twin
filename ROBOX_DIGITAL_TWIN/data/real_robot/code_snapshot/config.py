"""
ROBOX 2026 - Central Configuration (MicroPython compatible)
All measurements in millimeters (mm), degrees (deg), and milliseconds (ms) unless noted.
Values marked CALIBRATION_PENDING must be measured in Phase 4 before autonomous runs.
"""

# ---------------------------------------------------------------------------
# Competition Field Geometry (Official ROBOX 2026 Rulebook)
# ---------------------------------------------------------------------------
ARENA_SIZE_MM = 3150
GRID_ROWS = 9
GRID_COLS = 9
CELL_SIZE_MM = 350
LINE_WIDTH_MM = 19

MAZE_ROWS = 5
MAZE_COLS = 5
MAZE_CELL_SIZE_MM = 350
MAZE_MIN_CORRIDOR_MM = 338
MAZE_WALL_HEIGHT_MM = 150

OBSTACLE_SIZE_MM = 120
ROADBLOCK_DEPTH_MM = 120
GAP_LENGTH_MM = 700
ROADBLOCK_STOP_MIN_MM = 100
ROADBLOCK_STOP_MAX_MM = 300
DROP_ZONE_SIZE_MM = 200

PAR_TIME_S = 300
MAX_TIME_S = 480

# ---------------------------------------------------------------------------
# Hardware Pin Aliases (Verified against SPARKFUN_XRP_CONTROLLER_BETA v1.28.0)
# ---------------------------------------------------------------------------
PIN_MOTOR_L_ENC_A = "MOTOR_L_ENCODER_A"   # GPIO4
PIN_MOTOR_L_ENC_B = "MOTOR_L_ENCODER_B"   # GPIO5
PIN_MOTOR_L_IN_1 = "MOTOR_L_IN_1"         # GPIO6
PIN_MOTOR_L_IN_2 = "MOTOR_L_IN_2"         # GPIO7

PIN_MOTOR_R_ENC_A = "MOTOR_R_ENCODER_A"   # GPIO12
PIN_MOTOR_R_ENC_B = "MOTOR_R_ENCODER_B"   # GPIO13
PIN_MOTOR_R_IN_1 = "MOTOR_R_IN_1"         # GPIO14
PIN_MOTOR_R_IN_2 = "MOTOR_R_IN_2"         # GPIO15

PIN_SERVO_1 = "SERVO_1"                   # GPIO16 (only permitted servo)
PIN_I2C_SDA = "I2C_SDA_1"                 # GPIO18
PIN_I2C_SCL = "I2C_SCL_1"                 # GPIO19
PIN_RANGE_TRIGGER = "RANGE_TRIGGER"       # GPIO20
PIN_RANGE_ECHO = "RANGE_ECHO"             # GPIO21
PIN_BUTTON = "BOARD_USER_BUTTON"          # GPIO22
PIN_LINE_L = "LINE_L"                     # GPIO26
PIN_LINE_R = "LINE_R"                     # GPIO27
PIN_VIN_MEASURE = "BOARD_VIN_MEASURE"     # GPIO28
PIN_LED = "LED"                           # EXT_GPIO0

# ---------------------------------------------------------------------------
# Safety & Competition Restrictions
# ---------------------------------------------------------------------------
DISABLE_WIFI_AND_BLE = True
ALLOW_MOTORS_ON_BOOT = False
CALIBRATION_FILE = "data/calibration.json"
MAZE_MAP_FILE = "data/maze_map.json"
