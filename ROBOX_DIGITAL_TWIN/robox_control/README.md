# robox_control

The robot's own logic is **not** here: it is the MicroPython program in `robot_programs/competition_robot_full/`
(line following, gaps, roadblock, maze, basket, the 22 mission states), so that exactly the same files run in the simulation
and on the real XRP (no ROS on the robot).

| Folder | Content |
|---|---|
| `dashboard/` | the browser dashboard (phase 13), see `documentation/dashboard.md` |
| `mission/recorder.py` | records every 0.1 s what the program believes and the true position from the simulation, for the dashboard and for tests |
| `config/ control/ maze/ navigation/ perception/` | empty placeholders from the first plan; the code for these parts is in the robot program |
