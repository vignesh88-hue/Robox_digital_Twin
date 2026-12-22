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

## Tested on 22 December 2026

- Fast mode: level 3 field 407 (finish 257.6 s, delivered) and level 3 field 603 (finish 212.3 s, delivered, about 5 s per run).
- Gazebo mode with the window: started from the page (level 3, field 603, basket); the Gazebo window opened and the page
  followed the run. Without a window (`gazebo_run.py --no-window`, level 3 field 603): it ran to the end, picked up the basket,
  then got lost in the maze (no pass).
- Page fix 22 December 08:35: the page stayed empty when it drew before the first robot data arrived; fixed in `index.html`
  (old file in `data/backups/20261222_0835_dashboard/`). Press Ctrl+F5 once after updating.

Not tested: `START_DASHBOARD.bat` by double-click (the dashboard was started from Ubuntu with `robot.sh dashboard`).
