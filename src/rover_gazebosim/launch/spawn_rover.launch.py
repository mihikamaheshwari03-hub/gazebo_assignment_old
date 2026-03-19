import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python import get_package_share_directory
import xacro

def generate_launch_description():
    pkg_share = get_package_share_directory('rover_gazebosim')

    # Set Gazebo Environment Variables
    set_env = SetEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=os.path.join(pkg_share, '..')
    )

    world_path = os.path.join(pkg_share, 'worlds', 'world.sdf')
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory("ros_gz_sim"), "launch", "gz_sim.launch.py")
        ),
        launch_arguments={"gz_args": f"-r {world_path}"}.items()
    )

    urdf_file = os.path.join(pkg_share, 'urdf', 'rover', 'rover.urdf')
    config_file = os.path.join(pkg_share, 'config', 'parameter_bridge.yaml')

# Parse the URDF file using xacro so it can be passed to ROS 2 nodes.
    robot_desc_xml = xacro.process_file(urdf_file).toxml()

# Initialize Core ROS 2 Nodes
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_desc_xml}]
    )

    joint_state_publisher = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher'
    )

    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-string', robot_desc_xml, '-name', 'rover', '-x', '0', '-y', '0', '-z', '2', '-R', '0', '-P', '0', '-Y', '0'],
        output='screen'
    )

# ROS-Gazebo Bridge for parameter communication
    bridge = Node(
            package='ros_gz_bridge',
            executable='parameter_bridge',
            parameters=[{'config_file': config_file}]
        )
    

    return LaunchDescription([
        set_env,
        gazebo,
        robot_state_publisher,
        joint_state_publisher,
        spawn_entity,
        bridge,

    ])