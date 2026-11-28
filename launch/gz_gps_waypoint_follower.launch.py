"""Full GPS waypoint-following stack in Gazebo Harmonic (ROS 2 Jazzy).

Jazzy counterpart of gps_waypoint_follower.launch.py (Humble / Gazebo Classic):
  sim_gz.launch.py          Gazebo Harmonic + ros_gz_bridge + robot_state_publisher
  dual_ekf_navsat.launch.py robot_localization dual EKF + navsat_transform
  nav2 navigation_launch    Nav2 without a static map (config/nav2_no_map_params_jazzy.yaml)
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory('gps_waypoint_rover')
    nav2_bringup = get_package_share_directory('nav2_bringup')
    launch_dir = os.path.join(pkg_share, 'launch')

    headless = LaunchConfiguration('headless')
    use_rviz = LaunchConfiguration('use_rviz')

    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(launch_dir, 'sim_gz.launch.py')),
        launch_arguments={'headless': headless}.items(),
    )

    localization = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(launch_dir, 'dual_ekf_navsat.launch.py')),
    )

    navigation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(nav2_bringup, 'launch', 'navigation_launch.py')),
        launch_arguments={
            'use_sim_time': 'True',
            'params_file': os.path.join(pkg_share, 'config', 'nav2_no_map_params_jazzy.yaml'),
            'autostart': 'True',
        }.items(),
    )

    rviz = Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', os.path.join(nav2_bringup, 'rviz', 'nav2_default_view.rviz')],
        parameters=[{'use_sim_time': True}],
        output='screen',
        condition=IfCondition(use_rviz),
    )

    return LaunchDescription([
        DeclareLaunchArgument('headless', default_value='false',
                              description='Run Gazebo without its GUI'),
        DeclareLaunchArgument('use_rviz', default_value='true',
                              description='Start RViz with the Nav2 view'),
        sim,
        localization,
        navigation,
        rviz,
    ])
