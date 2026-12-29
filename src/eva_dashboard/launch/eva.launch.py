"""Lance toute la chaine : simulateurs + tableau de bord (+ voix en option).

    ros2 launch eva_dashboard eva.launch.py
    ros2 launch eva_dashboard eva.launch.py voice:=true
"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument("voice", default_value="false",
                              description="Lancer la commande vocale (P5)"),
        Node(package="eva_dashboard", executable="vehicle_sim", output="screen"),
        Node(package="eva_dashboard", executable="scene_sim", output="screen"),
        Node(package="eva_dashboard", executable="dashboard", output="screen"),
        Node(package="eva_dashboard", executable="voice_cmd", output="screen",
             condition=IfCondition(LaunchConfiguration("voice"))),
    ])
