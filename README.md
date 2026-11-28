# ros2-gps-waypoint-rover

Outdoor GPS waypoint navigation for a 4-wheel skid-steer rover, built on **ROS 2 Humble**.

The rover fuses RTK GPS, IMU and wheel odometry with a dual EKF
(`robot_localization` + `navsat_transform`) and follows lat/lon waypoints with
**Nav2**. A full **Gazebo Classic** simulation (Sonoma Raceway world) and
**Mapviz** satellite-map tools are included for picking and logging waypoints.

> Internship project (Feb – May 2024).

TF tree: [docs/tf_tree.pdf](docs/tf_tree.pdf)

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

- Ubuntu 22.04 + **ROS 2 Humble**
- Gazebo Classic 11 (`gazebo_ros`). This is why the package targets Humble: Jazzy dropped Gazebo Classic.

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

Other launch files:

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
- Robot model and early package work together with teammate [bisalisunil](https://github.com/bisalisunil).

## License

Apache-2.0. See [LICENSE](LICENSE).
