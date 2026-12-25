# RoboX Garage

A game for learning robot logic: write Python that drives a robot round a line track.

## Start

```
python garage_game/start.py
```

This opens http://127.0.0.1:8060/ in your browser (or the next free port). Ctrl+C stops it.
It needs Python 3 and a current browser. Python for the game (Pyodide) comes from the internet
when the page loads, so you need a connection.

Your code is saved in the browser as you type, and is there again after a reload. To get the
starter code back, delete everything in the editor and reload. The saved code belongs to the
browser and the address, so another browser or another port starts with the starter code.

## Your code

Write `step(robot)`. The game calls it 50 times per simulated second.

| | |
|---|---|
| `robot.left_ir`, `robot.right_ir` | 0.0 (floor) to 1.0 (black line) |
| `robot.drive(left, right)` | motor power, -1 to 1. It stays set until you change it |
| `robot.time` | seconds since the start |
| `print(...)` | shows text under the editor |

- **Run** starts your code. After **Stop** it carries on from where the robot is; after an error
  or going off track it begins at the start.
- **Stop** stops the robot where it is.
- **Restart** puts the robot back at the start and keeps your code.
- Off track means the line is out of reach of both sensors for 1.5 seconds.

## Files

| File | What it does |
|---|---|
| `js/track.js` | track shape, and how dark the floor is at a point |
| `js/robot.js` | robot sizes, motors and sensors |
| `js/game.js` | time, laps, off track |
| `js/view.js` | drawing |
| `js/main.js` | page, editor, buttons, main loop |
| `js/python_runner.js`, `js/python_worker.js` | run Python in a worker, with time limits |
| `js/player_api.py` | the `robot` object the player gets |
| `starter.py` | the code the player starts with |
| `vendor/codemirror/` | the code editor (CodeMirror 5, MIT licence) |

The brief gave no sensor spacing or motor speed. This uses 22 mm between the sensors, as in
`robot_programs/competition_robot_full/settings.py`, and 140 rpm at full power (about 0.54 m/s).
Both are in `js/robot.js`.
