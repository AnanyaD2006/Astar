from launch import LaunchDescription
from launch_ros.actions import Node
import os
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    pkg_share = get_package_share_directory('omni_base')
    ekf_config = os.path.join(pkg_share, 'config', 'ekf.yaml')
    
    # 1. Read the URDF file
    urdf_file = os.path.join(pkg_share, 'urdf', 'omni_robot.urdf')
    with open(urdf_file, 'r') as infp:
        robot_desc = infp.read()

    # 2. Robot State Publisher (Broadcasts the URDF to Foxglove)
    rsp_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        parameters=[{'robot_description': robot_desc}]
    )

    rplidar_node = Node(
        package='rplidar_ros',
        executable='rplidar_node',
        name='rplidar_node',
        parameters=[{
            'serial_port': '/dev/ttyUSB0',
            'serial_baudrate': 115200,
            'frame_id': 'laser',
            'inverted': False,
            'angle_compensate': True,
        }],
        output='screen'
    )

    slam_node = Node(
        package='slam_toolbox',
        executable='async_slam_toolbox_node',
        name='slam_toolbox',
        output='screen',
        parameters=[
            {'use_sim_time': False},
            {'odom_frame': 'odom'},
            {'base_frame': 'base_link'},
            {'map_frame': 'map'},
            {'scan_topic': '/scan'},
            {'resolution': 0.05}, 
            {'max_laser_range': 12.0} 
        ]
    )

    return LaunchDescription([
        rsp_node, # <--- Added the Robot State Publisher here!
        Node(
            package='omni_base',
            executable='serial_bridge',
            name='serial_bridge'
        ),
        Node(
            package='robot_localization',
            executable='ekf_node',
            name='ekf_filter_node',
            parameters=[ekf_config]
        ),
        Node(
            package='foxglove_bridge',
            executable='foxglove_bridge',
            name='foxglove_bridge'
        ),
        Node(
            package='omni_base',
            executable='astar_planner',
            name='astar_planner',
            output='screen'
        ),
        rplidar_node,
        slam_node
    ])
