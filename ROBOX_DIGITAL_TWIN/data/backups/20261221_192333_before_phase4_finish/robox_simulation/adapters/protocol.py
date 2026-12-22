"""Names shared by the Gazebo side (gazebo_plugin.py) and the robot side (xrp_sim.py).

The complete state goes out as one list of numbers, so all values belong to the same moment.
"""
STATE_TOPIC = "/robox/hal/state"        # gz.msgs.Double_V with the FIELDS below
MOTORS_TOPIC = "/robox/hal/motors"      # gz.msgs.Float_V: [left effort, right effort], -1 to 1, stays until changed
SERVO_TOPIC = "/robox/hal/servo"        # gz.msgs.Double: degrees 0 to 200, nan = release
LED_TOPIC = "/robox/led"
BUTTON_TOPIC = "/robox/button"

FIELDS = ("t encoder_left encoder_right line_left line_right range_cm range_count battery_v servo_deg button "
          "gyro_x gyro_y gyro_z acc_x acc_y acc_z "
          "gyro_sum_x gyro_sum_y gyro_sum_z acc_sum_x acc_sum_y acc_sum_z imu_samples").split()
INDEX = {name: i for i, name in enumerate(FIELDS)}
