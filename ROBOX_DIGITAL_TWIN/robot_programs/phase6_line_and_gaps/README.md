# Phase 6: line following and gap crossing

`route_follower.py` = the program, the same file as in `../competition_robot`. `settings.py` = settings of the simulated robot.
`results` = what happened in the simulation. `try_fields.py` runs the tests:

```bash
cd /mnt/d/RoboX/ROBOX_DIGITAL_TWIN
bash scripts/robot.sh try-fields --level 3 --fields 2 --first 31 --name my_test    # new fields 31 and 32 of level 3
```

To watch one run: `bash scripts/robot.sh arena 3 21` in one terminal, `bash scripts/robot.sh run-code robot_programs/phase6_line_and_gaps/run_me.py` in a second one.
Report: `documentation/line_and_gaps.md`.
