"""Gazebo Harmonic simulation of the rover (ROS 2 Jazzy).

Starts gz-sim with a GPS-referenced world, spawns the robot from xacro,
runs robot_state_publisher and bridges sensor/drive topics to ROS with
ros_gz_bridge. Replaces the Gazebo Classic launch (test.launch.py) on Jazzy.
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (AppendEnvironmentVariable, DeclareLaunchArgument,
                            IncludeLaunchDescription)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import (Command, LaunchConfiguration,
                                  PythonExpression)
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    pkg_share = get_package_share_directory('gps_waypoint_rover')
    ros_gz_sim_share = get_package_share_directory('ros_gz_sim')

    world = LaunchConfiguration('world')
    headless = LaunchConfiguration('headless')
    use_rviz = LaunchConfiguration('use_rviz')

    xacro_file = os.path.join(pkg_share, 'description', 'rover_gz.urdf.xacro')
    robot_description = ParameterValue(Command(['xacro ', xacro_file]), value_type=str)

    # Let gz resolve package://gps_waypoint_rover/meshes/... URIs
    resource_path = AppendEnvironmentVariable(
        'GZ_SIM_RESOURCE_PATH', os.path.dirname(pkg_share))

    gz_args = PythonExpression([
        "'-r -s --headless-rendering -v 2 ' if '", headless, "' == 'true' else '-r -v 2 '"
    ])
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(ros_gz_sim_share, 'launch', 'gz_sim.launch.py')),
        launch_arguments={
            'gz_args': [gz_args, world],
            'on_exit_shutdown': 'true',
        }.items(),
    )

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_description, 'use_sim_time': True}],
    )

    spawn = Node(
        package='ros_gz_sim',
        executable='create',
        output='screen',
        arguments=['-topic', 'robot_description', '-name', 'rover',
                   '-x', '0', '-y', '0', '-z', '0.2', '-Y', '0'],
    )

    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        output='screen',
        parameters=[{
            'config_file': os.path.join(pkg_share, 'config', 'gz_bridge.yaml'),
            'use_sim_time': True,
        }],
    )

    rviz = Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', os.path.join(pkg_share, 'rviz2', 'main.rviz')],
        parameters=[{'use_sim_time': True}],
        condition=IfCondition(use_rviz),
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'world', default_value=os.path.join(pkg_share, 'worlds', 'sonoma_raceway.sdf'),
            description='Gazebo Harmonic world file (gps_flat.sdf works offline)'),
        DeclareLaunchArgument(
            'headless', default_value='false',
            description='Run gz-sim server only (no GUI)'),
        DeclareLaunchArgument(
            'use_rviz', default_value='false', description='Start RViz'),
        resource_path,
        gazebo,
        robot_state_publisher,
        spawn,
        bridge,
        rviz,
    ])
