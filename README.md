# ros2-gps-waypoint-rover

Outdoor GPS waypoint navigation for a 4-wheel skid-steer rover, built on **ROS 2 Humble**.

The rover fuses RTK GPS, IMU and wheel odometry with a dual EKF
(`robot_localization` + `navsat_transform`) and follows lat/lon waypoints with
**Nav2**. A full **Gazebo Classic** simulation (Sonoma Raceway world) and
**Mapviz** satellite-map tools are included for picking and logging waypoints.

> Internship project (Feb – May 2024).

<p align="center">
  <img src="docs/images/gazebo_drive.gif" width="640" alt="Rover driving down Sonoma Raceway past obstacles in Gazebo Harmonic">
</p>

## Showcase

Captured from the Gazebo Harmonic simulation (ROS 2 Jazzy) on the Sonoma Raceway world
while the rover follows the four GPS waypoints in `config/demo_waypoints.yaml`.

| Rover model in Gazebo | Nav2 in RViz |
|---|---|
| <img src="docs/images/rover_gazebo.png" alt="Rover model in Gazebo"> | <img src="docs/images/rviz_nav2.png" alt="RViz showing Nav2 path, costmaps and lidar"> |
| SolidWorks-exported URDF: chassis, 4 wheels, lidar, RTK GPS antenna | Global plan (red), lidar hits on the track walls, inflated barrel in the costmap, Nav2 status panel |

**Navigation run in RViz** (10x speed). The view follows the rover; Nav2 replans around the barrels as the lidar picks them up, and keeps clear of the track walls:

<p align="center"><img src="docs/images/rviz_nav2.gif" width="720" alt="RViz recording of a GPS waypoint run"></p>

**GPS track vs. waypoints.** The rover passes within 0.15–0.45 m of every waypoint and detours around both barrels:

<p align="center"><img src="docs/images/gps_track.png" width="640" alt="Plot of GPS track against waypoints"></p>

<details>
<summary><b>TF tree</b> (map → odom → base_footprint → base_link → sensors/wheels)</summary>

<img src="docs/images/tf_tree.png" alt="TF tree">

Source: [docs/tf_tree.pdf](docs/tf_tree.pdf)
</details>

## Features

- URDF/xacro model exported from SolidWorks (chassis, 4 wheels, lidar, RTK GPS antenna) with STL meshes
- `ros2_control` diff-drive controller configured for skid-steer (2 wheels per side)
- Simulated GPS, IMU, lidar and camera sensors in Gazebo
- Dual EKF localization: `odom` (wheel + IMU) and `map` (adds GPS via `navsat_transform`)
- Nav2 configured to run **without a static map**: rolling global costmap, GPS goals
- Waypoint tools:
  - `logged_waypoint_follower.py`: follow waypoints from a YAML file
  - `interactive_waypoint_follower.py`: click a point in Mapviz and the robot drives there
  - `gps_waypoint_logger.py`: small GUI that records the current GPS fix and heading to YAML
- micro-ROS agent support for the microcontroller on the real robot

## Requirements

| | Real robot / original sim | Gazebo Harmonic sim |
|---|---|---|
| OS + ROS | Ubuntu 22.04 + **ROS 2 Humble** | Ubuntu 24.04 + **ROS 2 Jazzy** |
| Simulator | Gazebo Classic 11 (`gazebo_ros`) | Gazebo Harmonic (`ros_gz_sim`, `ros_gz_bridge`) |
| Launch | `gps_waypoint_follower.launch.py` | `gz_gps_waypoint_follower.launch.py` |

The package was written for Humble. Jazzy has no Gazebo Classic, so a
separate Gazebo Harmonic simulation is bridged in with `ros_gz_bridge` (see below).
The Humble files are unchanged.

## Build

```bash
mkdir -p ~/rover_ws/src && cd ~/rover_ws/src
git clone https://github.com/pavanmp140102/ros2-gps-waypoint-rover.git

# optional: micro-ROS agent (only needed on the real robot)
vcs import < ros2-gps-waypoint-rover/dependencies.repos

cd ~/rover_ws
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
```

## Run

**Simulation + localization + Nav2** (Gazebo, dual EKF, navigation):

```bash
ros2 launch gps_waypoint_rover gps_waypoint_follower.launch.py use_mapviz:=True
# or use_rviz:=True
```

Then, in another terminal, pick one:

```bash
# follow the waypoints in config/demo_waypoints.yaml (or pass your own YAML)
ros2 run gps_waypoint_rover logged_waypoint_follower.py [waypoints.yaml]

# click points in Mapviz (publish on /clicked_point)
ros2 run gps_waypoint_rover interactive_waypoint_follower.py

# record waypoints while driving (default: ~/gps_waypoints.yaml)
ros2 run gps_waypoint_rover gps_waypoint_logger.py [output.yaml]
```

### Simulation on ROS 2 Jazzy (Gazebo Harmonic)

```bash
# full stack: Gazebo + ros_gz_bridge + dual EKF + Nav2 + RViz
ros2 launch gps_waypoint_rover gz_gps_waypoint_follower.launch.py
# headless:=true  to run without the Gazebo GUI
# world:=$(ros2 pkg prefix gps_waypoint_rover)/share/gps_waypoint_rover/worlds/gps_flat.sdf  for the offline flat world

# then follow the demo GPS waypoints
ros2 run gps_waypoint_rover logged_waypoint_follower.py

# or just drive it around
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

How the bridge works:

```
 Gazebo Harmonic (sonoma_raceway.sdf)      ros_gz_bridge            ROS 2 Jazzy
 DiffDrive (4 wheels, skid-steer) <-- /cmd_vel ----------------- Nav2 / teleop
                                  --> /odom, /joint_states ----> EKF, robot_state_publisher
 IMU sensor                       --> /imu --------------------> dual EKF
 NavSat sensor (RTK-like noise)   --> /gps/fix ----------------> navsat_transform
 gpu_lidar                        --> /scan -------------------> Nav2 costmaps
 clock                            --> /clock
```

| File | Purpose |
|---|---|
| `description/rover_gz.urdf.xacro` | Robot model + `gz_sim.xacro` (Harmonic plugins and sensors) |
| `config/gz_bridge.yaml` | Topic bridge table |
| `config/nav2_no_map_params_jazzy.yaml` | Nav2 params for Jazzy (no map, GPS goals) |
| `rviz2/gz_sim_nav2.rviz` | RViz view used by the Jazzy launch (follows the rover, Nav2 panel) |
| `worlds/sonoma_raceway.sdf` | Default world: Sonoma Raceway from Gazebo Fuel (downloaded on first launch, needs internet once), same lat/lon origin as the Classic world |
| `worlds/gps_flat.sdf` | Flat offline world with the same lat/lon origin, so `demo_waypoints.yaml` works in both |
| `launch/sim_gz.launch.py` | Simulator + bridge + `robot_state_publisher` only |

Tested headless on Jazzy: the rover completes all 4 waypoints in `demo_waypoints.yaml` (about 60 m) in about 6 minutes on
Sonoma Raceway (under 4 minutes on `gps_flat.sdf`).

> The raceway mesh is used for visuals and the lidar only. As a collision mesh it slows the
> physics to about 1% real time, so collision is a plane fitted to the track around the demo
> route (within 2.4 cm). Driving far off that area, the rover won't follow the hills.

> Note for the real robot: the lidar sees the chassis corner posts at about 0.4 m.
> The sim ignores returns under 0.5 m; on hardware, add a range/box laser filter.

Other launch files (Humble):

| Launch file | Purpose |
|---|---|
| `launch_sim.launch.py` | Gazebo + `robot_state_publisher` + ros2_control spawners |
| `rsp.launch.py` | Publish the robot description only |
| `dual_ekf_navsat.launch.py` | `robot_localization` dual EKF + navsat_transform |
| `navigation_launch.py` / `localization_launch.py` | Nav2 bringup (map-based variants) |
| `online_async_launch.py` | SLAM Toolbox online mapping |
| `mapviz.launch.py` | Mapviz with satellite tiles |

## Repository layout

```
config/        Nav2, EKF, controller, twist_mux, SLAM and Mapviz parameters
description/   URDF / xacro robot model and sensor macros
gps_waypoint_rover/  Python nodes (waypoint follower, logger, GPS utils)
launch/        Launch files
meshes/        STL meshes from SolidWorks
model/robot/   Gazebo model (SDF) of the robot
rviz2/         RViz / Mapviz configs
worlds/        Gazebo worlds (Sonoma Raceway, obstacles, empty)
docs/          TF tree
```

## Credits

- Started from the Articulated Robotics [`my_bot`](https://github.com/joshnewans/my_bot) template.
- Waypoint follower, logger and dual-EKF setup adapted from the Nav2
  [GPS waypoint follower demo](https://github.com/ros-navigation/navigation2_tutorials/tree/master/nav2_gps_waypoint_follower_demo).
- Sonoma Raceway model by Open Robotics ([Gazebo Fuel](https://app.gazebosim.org/OpenRobotics/fuel/models/Sonoma%20Raceway)).
- Robot model and early package work together with teammate [bisalisunil](https://github.com/bisalisunil).

## License

Apache-2.0. See [LICENSE](LICENSE).
