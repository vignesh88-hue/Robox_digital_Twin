# Requirements

| Item | Needed | This computer |
|---|---|---|
| System | Ubuntu 24.04, 64-bit | Ubuntu 24.04.5 in WSL2 on Windows 11 |
| ROS 2 | Jazzy (supported until May 2029) | installed, 259 ROS packages |
| Gazebo | Harmonic (Sim 8), the version paired with Jazzy | installed, Sim 8.15.0 |
| Python | 3.12 (from Ubuntu) | 3.12.3 |
| Free disk | 6 GB (installer limit) | 578 GB on D: before installing, where the Ubuntu disk file lives |
| Graphics | OpenGL 3.3 or newer | RTX 4060 Laptop, OpenGL 4.6 through Direct3D 12 |
| Memory | | 7.6 GB given to Ubuntu, of 15.7 GB |

The package list is [scripts/packages.txt](scripts/packages.txt). `ros-base` plus selected
packages is used instead of the larger `desktop` set.

Compatibility sources: [ROS 2 Jazzy install guide](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html),
[REP 2000](https://www.ros.org/reps/rep-2000.html), [Gazebo with ROS](https://gazebosim.org/docs/latest/ros_installation/).

ROS 2 is only for the laptop. The Pico W runs MicroPython with XRPLib and never needs ROS.
