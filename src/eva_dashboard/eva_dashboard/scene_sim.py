import math
import random

import rclpy
from geometry_msgs.msg import Pose, PoseArray, PoseStamped
from nav_msgs.msg import Path
from rclpy.node import Node

FRAME = "base_link"
MAX_OBSTACLES = 20


class SceneSim(Node):
    def __init__(self):
        super().__init__("scene_sim")

        # --- parametres (modifiables au lancement, certains aussi en cours d'execution) ---
        self.declare_parameter("obstacle_count", 3)
        self.declare_parameter("seed", 42)
        self.declare_parameter("path_amplitude", 4.0)
        self.declare_parameter("publish_enabled", True)

        count = int(self.get_parameter("obstacle_count").value)
        count = max(0, min(MAX_OBSTACLES, count))
        self.rng = random.Random(int(self.get_parameter("seed").value))

        self.pub_path = self.create_publisher(Path, "/planning/path", 10)
        self.pub_obstacles = self.create_publisher(PoseArray, "/perception/obstacles", 10)
        self.t = 0.0

        # Chaque obstacle : [x (m), y (m), vitesse de rapprochement (m/s)]
        self.obstacles = [self._new_obstacle() for _ in range(count)]

        self.create_timer(0.5, self.publish_path)         # 2 Hz
        self.create_timer(0.1, self.publish_obstacles)    # 10 Hz

        resume = ", ".join(f"({o[0]:.1f}, {o[1]:.1f}, {o[2]:.1f})" for o in self.obstacles)
        self.get_logger().info(f"scene_sim demarre : {count} obstacles initiaux : {resume}")

    def _new_obstacle(self):
        return [self.rng.uniform(20.0, 60.0),
                self.rng.uniform(-4.0, 4.0),
                self.rng.uniform(2.0, 7.0)]

    def _publishing(self):
        return bool(self.get_parameter("publish_enabled").value)

    def publish_path(self):
        self.t += 0.5
        if not self._publishing():
            return
        amplitude = float(self.get_parameter("path_amplitude").value)
        msg = Path()
        msg.header.frame_id = FRAME
        msg.header.stamp = self.get_clock().now().to_msg()
        x = 0.0
        while x <= 50.0:
            pose = PoseStamped()
            pose.header = msg.header
            pose.pose.position.x = x
            pose.pose.position.y = amplitude * math.sin(x / 18.0 + 0.1 * self.t)
            pose.pose.orientation.w = 1.0
            msg.poses.append(pose)
            x += 2.5
        self.pub_path.publish(msg)

    def publish_obstacles(self):
        dt = 0.1
        # Le "monde" continue d'evoluer meme si on ne publie plus
        for o in self.obstacles:
            o[0] -= o[2] * dt
            if o[0] < 0.0:                       # passe derriere : nouvel obstacle devant
                o[:] = self._new_obstacle()
                o[0] = 60.0
        if not self._publishing():
            return
        msg = PoseArray()
        msg.header.frame_id = FRAME
        msg.header.stamp = self.get_clock().now().to_msg()
        for o in self.obstacles:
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