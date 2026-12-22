# Simulated results

Gazebo simulation, not the real robot. Open a `summary.md` for the table, an `.svg` in a browser for the map with the robot's way in red.

| Folder | What | Result |
|---|---|---|
| `final_new_fields` | **competition files**, 12 fields never used before (21 to 24, levels 2 to 4), both parts | 24 of 24 |
| `final_hard_fields` | competition files, level 4, fields 1 to 5, both parts (used while building the program) | 9 of 10; the tenth test (field 1, part A) hung before a result, and passed when repeated (`final_hard_field1_again`) |
| `final_level1` | competition files, practice pieces | 4 of 4 |
| `wrong_settings` | competition files with one wrong or changed setting each | 12 of 12 |
| `new_fields_robot` | version before the gyro correction | 23 of 24 |
| `smoke` | version before the gyro correction, practice pieces | 4 of 4 |
| `micropython_check` | the program in real MicroPython 1.28 with XRPLib 26.10.1 and an imitated chip | 3 of 3 |
