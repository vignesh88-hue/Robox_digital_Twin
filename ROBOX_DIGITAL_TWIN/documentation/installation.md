# Installation report (Phase 1)

Status on 21 December 2026: **installed, and all 8 environment tests passed.**

## What was found

- "Ubuntu" on this laptop is Ubuntu 24.04.5 inside WSL2, not a separate Ubuntu system. Windows can be used at the same time and Gazebo windows appear on the Windows desktop.
- i7-13700HX, 24 threads. Intel graphics and an RTX 4060 Laptop (8 GB); `nvidia-smi` works in Ubuntu. See Graphics below for which one draws 3D.
- The Ubuntu disk file is `D:\Local_AI\WSL\Ubuntu\ext4.vhdx`, so the installation uses D: (578 GB free), not C: (17 GB free). The 20 GB limit is not a problem.
- No ROS or Gazebo was present, so nothing conflicts.
- `lightdm.service` was already failing. WSL does not need it and it was left alone.

## Done

| Step | Result |
|---|---|
| Version choice | ROS 2 Jazzy + Gazebo Harmonic, from the official pages listed in `requirements.md` |
| Trial calculation by APT | 940 new packages, 56 upgraded, 0 removed, 564 MB download, 2.57 GB on disk |
| Package download | Complete, in `~/.cache/robox_aptsim/archives`; the installer reuses it |
| Backup | `data/backups/`: package versions, APT settings, `.bashrc`, `.profile`. It is a record, not a full system image |
| Installation | 940 new packages, 40 upgraded, 0 removed. Log: `data/logs/install_20261221_085056.log`; versions: `data/logs/installed_versions.tsv` |
| Environment tests | 8 of 8 passed, once with CPU rendering (09:00) and once on the RTX 4060 (09:03) |

## Install

```bash
bash /mnt/d/RoboX/ROBOX_DIGITAL_TWIN/scripts/02_install.sh
```

It checks the system, makes a new backup, adds the official ROS package source, and stops
before installing if APT would remove anything. It does not edit `.bashrc`.

## Tests

`python3 scripts/03_test_environment.py` writes a report to `data/logs/`.

| ID | Pass condition |
|---|---|
| ENV-01 | ROS packages found and Gazebo Sim is 8.x |
| ENV-02 | A Python node receives 3 messages from a C++ node |
| ENV-03 | 2000 physics steps finish without error |
| ENV-04 | The Gazebo window opens and stays up |
| ENV-05 | RViz2 creates an OpenGL context and stays up |
| ENV-06 | Gazebo's clock arrives in ROS 2 and advances |
| ENV-07 | Example robot stays still, then drives at least 0.3 m on a ROS 2 command |
| ENV-08 | Extra: a rendered range sensor returns real distances |

Reports: `data/logs/env_test_20261221_090050.md` (CPU) and `env_test_20261221_090355.md` (RTX 4060).

ENV-04 and ENV-05 cannot judge the picture. Screenshots of Gazebo's 3D view were checked for
both renderers and show the example shapes correctly. The RViz2 window was checked by eye by the user and looks right.

In ENV-07 the example robot drove 3.15 m and 2.50 m on a command meant to last about 1.5 m.
The probable cause, not verified, is that Gazebo's drive plugin keeps the last command when
messages stop. Our robot therefore needs a command timeout that stops the motors.

## Graphics

Without settings, WSL draws 3D on the CPU. `scripts/env.sh` now selects the RTX 4060
(`GALLIUM_DRIVER=d3d12`, `MESA_D3D12_DEFAULT_ADAPTER_NAME=NVIDIA`). One comparison run each:

| | CPU | RTX 4060 |
|---|---|---|
| Processor use of the Gazebo window | about 780% (8 threads) | about 50% |
| Range sensor scans in 6 s | 59 | 57 |
| Simulation speed (1.0 = real time) | 1.00 | 1.00 |

`libEGL warning: egl: failed to create dri2 screen` appears on the RTX 4060 and did not affect the results.

## If something goes wrong

- Black or crashing Gazebo window: `ROBOX_SOFTWARE_GL=1 python3 scripts/03_test_environment.py` uses the slower CPU renderer.
- Installer stopped: the reason is on the last line and details are in `data/logs/install_*.log`. It can be run again.
- Remove ROS: `sudo apt remove '~nros-jazzy-*'`, then `sudo apt remove ros2-apt-source`. Read the list `sudo apt autoremove` shows before accepting it. The 40 upgraded Ubuntu packages stay upgraded.
