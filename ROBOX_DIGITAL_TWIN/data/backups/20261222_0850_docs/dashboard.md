# Dashboard (phase 13)

```bash
cd /mnt/d/RoboX/ROBOX_DIGITAL_TWIN && bash scripts/robot.sh dashboard
```
or double-click `START_DASHBOARD.bat` in Windows. Then open **http://localhost:8026**. Only this computer can open it.
Ctrl+C in the terminal ends the dashboard and any simulation it started.

## What is on the page

| Part | Shows |
|---|---|
| top row | simulation (fast or Gazebo 3D), level 2 to 4, field number, **Other maze** (a new random field), basket on or off, **Reset and start**, **Stop** |
| Arena from above | the field, the real way of the robot, where the robot thinks it is, the planned way, robot and basket; a time slider to play the run again |
| What the robot says | everything the robot program prints, as in Thonny |
| Mission | the current state (one of the 22), the steps done, the end result, time |
| Sensors and motors | wheel speeds, encoder counts, line sensors, ultrasonic, gyro angle and turn rate, position, arm angle, basket status, collisions; charts of the last 20 s |
| Maze map | the walls and cells the robot knows, its plan to the exit, cells entered, different cells, the shortest way |
| Test results | the last automated test reports and field runs (ok / all) |

**Gazebo 3D**: the Gazebo window opens next to the browser (if WSLg shows windows) and the robot drives there in real time;
the page shows the same data. Without a window it runs headless and the page still shows everything. A run takes 4 to 6 minutes.

**Fast**: the whole run is computed in about 6 s and then played on the page.

`fast_run.py LEVEL FIELD --html run.html` writes one run as a page that plays in any browser, for friends without Linux.

## Not tested

The Gazebo mode of the dashboard (`gazebo_run.py`) and `START_DASHBOARD.bat` were written but are listed as untested unless
[testing.md](testing.md) says otherwise. The fast mode was tested (level 3, field 407, finished).
