"""Simulation de la planification et de la perception (ROLE P3).

Publie, dans le repere du vehicule (base_link : x avant, y gauche, en metres) :
  - /planning/path          (nav_msgs/Path)
  - /perception/obstacles   (geometry_msgs/PoseArray)

A faire (P3) : obstacles plus realistes (differentes tailles, apparition
aleatoire), trajectoire qui evite les obstacles, etc.
"""
import math

import rclpy
from geometry_msgs.msg import Pose, PoseStamped
from geometry_msgs.msg import PoseArray
from nav_msgs.msg import Path
from rclpy.node import Node

FRAME = "base_link"


class SceneSim(Node):
    def __init__(self):
        super().__init__("scene_sim")
        self.pub_path = self.create_publisher(Path, "/planning/path", 10)
        self.pub_obstacles = self.create_publisher(PoseArray, "/perception/obstacles", 10)
        self.t = 0.0
        # [x (m), y (m), vitesse de rapprochement (m/s)]
        self.obstacles = [[25.0, -3.0, 4.0], [40.0, 3.0, 6.0], [55.0, 0.0, 3.0]]
        self.create_timer(0.5, self.publish_path)         # 2 Hz
        self.create_timer(0.1, self.publish_obstacles)    # 10 Hz
        self.get_logger().info("scene_sim demarre")

    def publish_path(self):
        self.t += 0.5
        msg = Path()
        msg.header.frame_id = FRAME
        msg.header.stamp = self.get_clock().now().to_msg()
        x = 0.0
        while x <= 50.0:
            pose = PoseStamped()
            pose.header = msg.header
            pose.pose.position.x = x
            pose.pose.position.y = 4.0 * math.sin(x / 18.0 + 0.1 * self.t)
            pose.pose.orientation.w = 1.0
            msg.poses.append(pose)
            x += 2.5
        self.pub_path.publish(msg)

    def publish_obstacles(self):
        dt = 0.1
        msg = PoseArray()
        msg.header.frame_id = FRAME
        msg.header.stamp = self.get_clock().now().to_msg()
        for o in self.obstacles:
            o[0] -= o[2] * dt
            if o[0] < 0.0:
                o[0] = 60.0
            pose = Pose()
            pose.position.x = float(o[0])
            pose.position.y = float(o[1])
            pose.orientation.w = 1.0
            msg.poses.append(pose)
        self.pub_obstacles.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = SceneSim()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
