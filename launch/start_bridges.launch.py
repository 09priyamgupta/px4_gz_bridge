from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():

    # 1. Define the Gazebo Topic names (These are long!)
    # Check your 'gz topic -l' to verify these matches your current simulation
    world_name = 'px4_vision_landing_moving_target'
    # world_name = 'px4_vision_landing_staticTag'
    drone_name = 'x500_mono_cam_down_0'
    
    # Drone Camera Topics
    gz_image_topic = f'/world/{world_name}/model/{drone_name}/link/camera_link/sensor/imager/image'
    gz_info_topic  = f'/world/{world_name}/model/{drone_name}/link/camera_link/sensor/imager/camera_info'

    # Rover Sensor Topics 
    # Base path for the rover sensors
    rover_base = f'/world/{world_name}/model/r1_rover_with_apriltag/model/r1/link/base_link/sensor'
    
    gz_rover_imu = f'{rover_base}/imu_sensor/imu'
    gz_rover_gps = f'{rover_base}/navsat_sensor/navsat'

    return LaunchDescription([

        # ------------------------ 1. Clock Bridge ------------------------
        # Syncs ROS time with Simulation time
        Node(
            package='ros_gz_bridge',
            executable='parameter_bridge',
            name='clock_bridge',
            output='screen',
            arguments=[
                '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'
            ]
        ),

        # ------------------------ 2. Camera Image Bridge ------------------------
        # Uses 'ros_gz_image' which is optimized for image transport
        Node(
            package='ros_gz_image',
            executable='image_bridge',
            name='camera_image_bridge',
            output='screen',
            arguments=[gz_image_topic],
            remappings=[
                (gz_image_topic, 'x500/camera/image_raw')
            ]
        ),

        # ------------------------ 3. Camera Info ------------------------
        # Bridges standard data topics
        Node(
            package='ros_gz_bridge',
            executable='parameter_bridge',
            name='camera_info_bridge',
            output='screen',
            arguments=[
                # Camera Info
                f'{gz_info_topic}@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo',
            ],
            remappings=[
                (gz_info_topic, 'x500/camera/camera_info'),
            ]
        ),

        # ------------------------ 4. R1 Rover Bridge ------------------------
        # Bridges standard data topics
        Node(
            package='ros_gz_bridge',
            executable='parameter_bridge',
            name='rover_control_bridge',
            output='screen',
            arguments=[
                # Control: ROS (Twist) -> Gazebo (Twist)
                # Note the ']' brackets: ROS sends TO Gazebo
                '/r1/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
                
                # Odometry: Gazebo (Odometry) -> ROS (Odometry)
                # Note the '[' brackets: Gazebo sends TO ROS
                '/r1/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
                
                # TF: Gazebo (Pose_V) -> ROS (TFMessage)
                '/r1/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V'
            ],
        ),

        # ------------------------ 5. Rover Sensors (IMU & GPS) ------------------------
        Node(
            package='ros_gz_bridge',
            executable='parameter_bridge',
            name='rover_sensor_bridge',
            output='screen',
            arguments=[
                # IMU
                f'{gz_rover_imu}@sensor_msgs/msg/Imu[gz.msgs.IMU',

                # GPS (NavSat)
                f'{gz_rover_gps}@sensor_msgs/msg/NavSatFix[gz.msgs.NavSat'
            ],
            remappings=[
                # Rename the long Gazebo topics to short ROS topics
                (gz_rover_imu, '/r1/imu'),
                (gz_rover_gps, '/r1/gps/fix')
            ]
        ),
    ])
        