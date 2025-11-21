import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PythonExpression
from launch_ros.actions import Node


def generate_launch_description():
    ## parameters
    world = DeclareLaunchArgument('world', default_value='empty')
    # rviz = DeclareLaunchArgument(
    #     'rviz',
    #     default_value='false',
    #     description='Whether to start RViz'
    # )
    # headless = DeclareLaunchArgument(
    #     'headless',
    #     default_value='true',
    #     description='Whether to run gz sim headless'
    # )

    # headless_string = PythonExpression([
    #     "'-s --headless-rendering' if ",
    #     LaunchConfiguration('headless'),
    #     " == 'true' else ''"
    # ])

    ## start gz
    gz_resource_path = SetEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=os.path.join(
            get_package_share_directory('poomba_gz'),
            'resources'
        ),
    )

    gz_sim_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('ros_gz_sim'),
                'launch',
                'gz_sim.launch.py'
            )
        ),
        launch_arguments={
            'gz_args': '-r -v 4 worlds/empty.sdf'
        }.items(),
    )

    ## spawn robot
    sdf_file = os.path.join(
        get_package_share_directory('poomba_gz'),
        'resources',
        'robots',
        'poomba',
        'model.sdf'
    ),

    robot_spawner = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-world', 'map',
            '-name', 'poomba',
            '-file', sdf_file,
        ],
        output='screen',
    )

    ## bridge
    ros_gz_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '/poomba/odometry@nav_msgs/msg/Odometry@gz.msgs.OdometryWithCovariance',
            '/tf@tf2_msgs/msg/TFMessage@gz.msgs.Pose_V',
                
            '/poomba/wheel/left/cmd_vel@std_msgs/msg/Float64@gz.msgs.Double',
            '/poomba/wheel/left/cmd_torque@std_msgs/msg/Float64@gz.msgs.Double',
            '/poomba/wheel/left/state@sensor_msgs/msg/JointState@gz.msgs.Model',

            '/poomba/wheel/right/cmd_vel@std_msgs/msg/Float64@gz.msgs.Double',
            '/poomba/wheel/right/cmd_torque@std_msgs/msg/Float64@gz.msgs.Double',
            '/poomba/wheel/right/state@sensor_msgs/msg/JointState@gz.msgs.Model',
        ],
        output='screen',
    )

    return LaunchDescription([
        world,
        gz_resource_path,
        gz_sim_launch,
        robot_spawner,
        ros_gz_bridge,
    ])
