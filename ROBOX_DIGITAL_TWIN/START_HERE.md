# Start here: RoboX 2026 digital twin, guide for a teammate

Written 22 December 2026 for a teammate who works on another computer, without the real robot.
It says what is in this folder, how to set it up, how to test and analyse the robot program, and what is
still unproven. Every number below comes from a run that really happened; where something was not tried, it says so.

---

## 1. What this is, in one minute

- A **simulation of our SparkFun XRP robot** (Pico W, two wheels with encoders, gyro, ultrasonic sensor,
  two IR line sensors, one servo arm) on the **ROBOX 2026 competition fields**: line with gaps, roadblock,
  maze, basket pick-up and drop.
- The simulated robot copies ours: wheel 184.7 mm per wheel turn as XRPLib counts it, track 149.98 mm, gyro reading as
  measured (1.01513), **the left wheel skids** (as seen on the real robot), noisy sensors.
- **The robot program for the competition is `robot_programs/competition_robot_full/`.** It is MicroPython for
  the XRP. The simulation runs **the same files, unchanged**, on every field; it does not know the maze in advance.
- Three ways to run it, from fast to realistic:

| Simulation | Time per run | What it is good for |
|---|---|---|
| Fast 2-D (`fast_check.py`) | about 1 s per field, 72 fields in about 1-2 min | many fields quickly, comparing settings |
| MicroPython 1.28 on the computer | about 1 min | proves the code runs in real MicroPython with XRPLib and fits in memory |
| Gazebo 3-D physics | 4-6 min, real time | closest to reality: physical wheels, walls, basket, random gyro error |

**Important:** good simulation results do not prove the real robot works. Nothing has run on the real XRP yet.
Read [documentation/test_results.md](documentation/test_results.md) section 5, "Not tested at all".

---

## 2. Folder map (only what you need)

| Path | What is there |
|---|---|
| `robot_programs/competition_robot_full/` | **the competition program**: `main.py`, `settings.py`, `route_follower.py`, `maze.py`, `mission.py`, `check_robot.py`, `arm_test.py`, `spare/` (compiled `.mpy` if memory runs out), `TEAM_GUIDE.pdf` (2 pages, for the day), `README.md` (every file and setting) |
| `robot_programs/competition_robot_full.zip` | the same folder in one file |
| `robot_programs/competition_robot/` | fallback program: line, gaps, roadblock only |
| `documentation/test_results.md` | **all test results** of the competition program, with the reasons for failures |
| `documentation/` (other files) | how each part was built: [arena](documentation/arena.md), [line and gaps](documentation/line_and_gaps.md), [maze](documentation/maze.md), [mission](documentation/mission.md), [robot model](documentation/robot_model.md), [sensors](documentation/sensor_model.md), [dashboard](documentation/dashboard.md), [testing](documentation/testing.md), [simulation to real robot](documentation/hardware_integration.md), [user guide](documentation/user_guide.md) (all commands) |
| `scripts/robot.sh` | almost every command (run it without arguments for the list) |
| `scripts/test_competition.sh` | **one-line tests of the competition program** (section 5) |
| `START_DASHBOARD.bat` | double-click in Windows: opens the dashboard in the browser |
| `robot_programs/phase10_mission/results/` | Gazebo test runs: one folder each, `summary.md`, a picture and the full robot log per field |
| `robot_programs/phase7_maze/results/` | fast-simulation and MicroPython results |
| `data/backups/` | earlier versions of files, by date and time. Never needed to run anything |
| `competition_arena/` | the field generator (levels 1-4 follow the rulebook) |
| `robox_simulation/`, `robox_control/`, `gazebo_simulation/`, `robot_description/` | the simulation itself; no need to touch |

---

## 3. Setting it up on your computer

You need **Windows 10/11 with WSL2** (or a real Ubuntu 24.04), about 4 GB of free disk and an internet connection.
The setup was done on a laptop with Windows 11, an i7 and an RTX 4060. **The steps 3.2 to 3.4 have only been run on that
laptop, never on a second computer**, so tell us if a step fails and send the last lines it printed.

### 3.1 Get the folder

The whole project folder is about 80 MB. Get it from your teammate (zip `D:\RoboX\ROBOX_DIGITAL_TWIN`, any file
transfer you trust) and unpack it so that the path is **`D:\RoboX\ROBOX_DIGITAL_TWIN`**. Another place also works, but
all commands in the documentation use `/mnt/d/RoboX/ROBOX_DIGITAL_TWIN`, so you would have to change that part.

### 3.2 Ubuntu 24.04

In Windows PowerShell (as administrator), once:

```powershell
wsl --install -d Ubuntu-24.04
```

Restart if asked, open **Ubuntu 24.04** from the Start menu, choose a user name and password.

### 3.3 ROS 2 Jazzy and Gazebo Harmonic (about 2.6 GB on disk; the time depends on your internet)

In the Ubuntu terminal:

```bash
cd /mnt/d/RoboX/ROBOX_DIGITAL_TWIN
bash scripts/02_install.sh --dry-run     # only checks; changes nothing
bash scripts/02_install.sh               # installs; asks for your Ubuntu password
bash scripts/04_build.sh                 # builds the robot packages into ~/robox_ws
python3 scripts/03_test_environment.py   # 8 checks; all should say PASS
```

If it stops with "Ubuntu 'universe' is off", run `sudo add-apt-repository universe` and try again.
More in [documentation/installation.md](documentation/installation.md).

### 3.4 MicroPython on the computer (optional, about 5 min)

Only needed for `test_competition.sh micropython`. These are the versions used here (MicroPython v1.28.0 and the
official XRPLib, commit `c8fce80`). **Written from the build on the first laptop, not yet repeated on another computer.**

```bash
sudo apt-get install -y build-essential git pkg-config libffi-dev
mkdir -p ~/robox_mp && cd ~/robox_mp
git clone --depth 1 --branch v1.28.0 https://github.com/micropython/micropython.git mp
git clone https://github.com/Open-STEM/XRP_MicroPython.git xrplib && (cd xrplib && git checkout c8fce80)
make -C mp/mpy-cross
make -C mp/ports/unix submodules && make -C mp/ports/unix
ls mp/ports/unix/build-standard/micropython      # this file must exist
```

---

## 4. Watching the robot: the dashboard

```bash
cd /mnt/d/RoboX/ROBOX_DIGITAL_TWIN
bash scripts/robot.sh dashboard
```

(or double-click `START_DASHBOARD.bat`). Open **http://localhost:8026** in the browser.

1. Top row: choose **Simulation** (Fast or Gazebo), **Level** (2, 3 or 4), **Field** (any number; each number is a
   different field and maze) or press **Other maze**, tick **Basket**, press **Reset and start**.
2. **Fast**: the result is ready in about 5-6 s and then played back; speed it up with the `10x` box or drag the time bar.
3. **Gazebo**: the Gazebo 3-D window opens and the robot drives in real time, 4-6 min. Press **Stop** before starting another.
4. On the page: the field from above with the real path (blue) and where the robot thinks it is (orange), the mission
   steps, everything the robot prints (as in Thonny), all sensors and motors with charts, the maze map the robot
   draws, and the test results.
5. If the page stays empty, press **Ctrl+F5** (a page bug that caused this was fixed on 22 December 08:35).

The dashboard always runs `robot_programs/competition_robot_full/`. To test a changed copy, use section 5 or 6.
Details: [documentation/dashboard.md](documentation/dashboard.md).

---

## 5. Testing the competition program: `scripts/test_competition.sh`

In Ubuntu, in the project folder. Each line was run on 22 December 2026; the result we got is on the right.

| Command | What it does | Our result |
|---|---|---|
| `bash scripts/test_competition.sh` | prints the help | |
| `bash scripts/test_competition.sh fast` | whole mission, levels 2-4, 24 fields each (72), fast sim, about 1-2 min | 72 / 72 finished, 72 baskets delivered, 11 touched something |
| `bash scripts/test_competition.sh fast 1.035` | the same with a gyro 2 % off from `GYRO_SCALE` (tests what happens if `GYRO_SCALE` is wrong) | 72 / 72 finished, 9 touched, 51 delivered |
| `bash scripts/test_competition.sh maze` | maze only, 48 mazes | 48 / 48 through, 7 touched a wall |
| `bash scripts/test_competition.sh one 3 603` | one whole mission (level 3, field 603), prints everything the robot says | finish at 212.3 s, delivered, 0 touched |
| `bash scripts/test_competition.sh micropython 3 603` | the same mission in real MicroPython (needs 3.4) | passed |
| `bash scripts/test_competition.sh gazebo 3 602 3` | 3 whole missions in Gazebo (fields 602-604), no window, about 5 min | see test_results.md section 3: Gazebo is much harder |
| `bash scripts/test_competition.sh gazebo-maze 3 602 3` | maze only in Gazebo | 3 to 5 of 12 mazes without a wall touch |

**How to read the fast result line:** `72 of 72 through` = reached the finish; `touched something` = touched a wall or
obstacle (−5 points each in the rules); `at most 2 cells extra` = the maze way was nearly the shortest; `s on average` = time.
Gazebo writes `robot_programs/phase10_mission/results/<date>_<name>/summary.md` with one row per field and a log per field.

### Testing a changed copy of the program (without touching the original)

1. Copy the folder: `cp -r robot_programs/competition_robot_full robot_programs/my_test`
2. Change `robot_programs/my_test/settings.py` (or the code).
3. Run any test with `ROBOX_FULL` in front:

```bash
ROBOX_FULL=/mnt/d/RoboX/ROBOX_DIGITAL_TWIN/robot_programs/my_test bash scripts/test_competition.sh fast
ROBOX_FULL=/mnt/d/RoboX/ROBOX_DIGITAL_TWIN/robot_programs/my_test bash scripts/test_competition.sh one 3 603
```

Checked on 22 December: a copy with `MAZE_SPEED = 150` gave a different result (216 s, 1 touch) from the original
(212 s, 0 touches) on the same field, so the copy really is the one being run. Compare with the original on **many
fields** (the `fast` line, 72 fields), not on one: one field can be luck.

---

## 6. Testing any other robot code (for example your own program)

Any MicroPython program written for XRPLib can run unchanged on the simulated robot in Gazebo. Put its files in a new
folder, for example `robot_programs/team_code/`. Then, with the dashboard's Gazebo run stopped, use two Ubuntu terminals:

```bash
# terminal 1: open a field in Gazebo (level 1 to 4, then a field number)
cd /mnt/d/RoboX/ROBOX_DIGITAL_TWIN
bash scripts/robot.sh arena 3 603

# terminal 2: run the program; its print() lines appear here, plus a "referee" line with the progress along the route
cd /mnt/d/RoboX/ROBOX_DIGITAL_TWIN
bash scripts/robot.sh run-code robot_programs/team_code/main.py
bash scripts/robot.sh restart        # robot back to the start, to try again
```

Level 1 has practice pieces: `arena 1 line`, `arena 1 corner`, `arena 1 junction`, `arena 1 gap`, `arena 1 maze`, `arena 1 basket`.

The program may use: `time` (sleep, sleep_ms, ticks_ms, ...), `XRPLib.defaults` and the XRPLib device classes with
their `get_default_...()` functions (motors, drivetrain, encoders, IMU, rangefinder, reflectance, servo), `XRPLib.pid`,
`XRPLib.timeout`, and `machine.ADC` / `machine.Pin` for the line sensors, button and LED. The button is pressed for you.
Not simulated: an `EncodedMotor` made with its own pin numbers, any other library, Bluetooth / WiFi.
More in [documentation/arena.md](documentation/arena.md).

---

## 7. Where the program can be tuned

All numbers the team may change are in `robot_programs/competition_robot_full/settings.py`, each with a comment.
`TEAM_GUIDE.pdf` has a table "symptom on the robot → setting to change". The most important ones:

| Setting | Now | Why it matters |
|---|---|---|
| `GYRO_SCALE` | 0.9851 | **the main cause of maze wall touches in Gazebo**; measure it on the robot with `check_robot.py` |
| `MM_PER_COUNT_WHEEL`, `WHEEL_TRACK` | 184.7, 149.98 | measured on our robot |
| `MAZE_SPEED`, `MAZE_SIDE`, `MAZE_HEADING` | 170, 1.0, 2.0 | maze driving; see [maze.md](documentation/maze.md) |
| arm angles | guesses | find them with `arm_test.py` on the robot |

Before a change: copy the folder (section 5), test the copy on all 72 fields, and only then change the original.

---

## 8. Known problems (honest list)

- **Gazebo is much harder than the fast simulation.** Fast: 72 / 72 finished. Gazebo whole missions: few clean passes
  (details and causes in [test_results.md](documentation/test_results.md) section 3). Most maze wall touches come from
  the gyro scale; with a better `GYRO_SCALE` Gazebo went from 3 to 5 of 12 mazes without a touch.
- Some level 4 fields: the robot gets lost on the line or before the maze in Gazebo.
- Never run on the real XRP: motors, sensors, servo angles, memory on the Pico, the hall's lighting.
  See [test_results.md](documentation/test_results.md) section 5.
- MicroPython memory: the `.py` files needed a 256 KB heap on the computer (64-bit); the Pico is 32-bit and should
  need less, but this was not checked. If the robot shows `MemoryError`, use the files in `spare/`.

---

## 9. If something goes wrong

| Problem | What to do |
|---|---|
| "No such file or directory" | run `cd /mnt/d/RoboX/ROBOX_DIGITAL_TWIN` first |
| `ros2` or `gz` "not found" | run `bash scripts/04_build.sh`, or put `bash scripts/run.sh` in front of the command |
| Black or no Gazebo window | close it, start again with `ROBOX_SOFTWARE_GL=1` in front of the command |
| Two robots react, or strange behaviour | close every Gazebo window; only one Gazebo at a time (dashboard Gazebo run, `arena` and `try-fields` all start one) |
| Dashboard page empty | Ctrl+F5; check the terminal where the dashboard runs |
| `micropython` mode says "not built" | do section 3.4 |
| Anything else | `python3 scripts/03_test_environment.py`, and send the printed lines |

Ctrl+C in a terminal ends what runs there. "process has died" while closing Gazebo is harmless.
