"""Mesure de latence de la boucle de commande (ROLE P6).

Envoie des demandes de mode alternees (ASSISTED / MANUAL) sur
/hmi/mode_request et mesure le temps jusqu'a ce que /vehicle/mode confirme.
Cela mesure la boucle  IHM -> controle -> IHM  (objectif du cours : < 50 ms
pour l'affichage). La latence de rendu a l'ecran se mesure separement.

    ros2 run eva_dashboard latency_probe --ros-args -p trials:=30

A faire (P6) : mesurer aussi les donnees continues (vitesse) et le rendu Qt,
exporter les resultats en CSV, tracer un histogramme pour le rapport.
"""
import statistics
import time

import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class LatencyProbe(Node):
    def __init__(self):
        super().__init__("latency_probe")
        self.declare_parameter("trials", 20)
        self.trials = int(self.get_parameter("trials").value)
        self.pub = self.create_publisher(String, "/hmi/mode_request", 10)
        self.create_subscription(String, "/vehicle/mode", self.on_mode, 10)

        self.current = None
        self.pending = None
        self.t0 = 0.0
        self.sent = 0
        self.timeouts = 0
        self.samples_ms = []
        self.done = False
        self.create_timer(0.5, self.tick)

    def on_mode(self, msg):
        self.current = msg.data
        if self.pending is not None and msg.data == self.pending:
            self.samples_ms.append((time.perf_counter() - self.t0) * 1000.0)
            self.pending = None

    def tick(self):
        if self.current is None:
            self.get_logger().info("En attente de /vehicle/mode (vehicle_sim lance ?)")
            return
        if self.pending is not None:
            self.timeouts += 1
            self.pending = None
        if self.sent >= self.trials:
            self.report()
            self.done = True
            return
        target = "ASSISTED" if self.current != "ASSISTED" else "MANUAL"
        self.pending = target
        self.sent += 1
        self.t0 = time.perf_counter()
        self.pub.publish(String(data=target))

    def report(self):
        s = sorted(self.samples_ms)
        print(f"\nEssais : {self.sent}  reponses : {len(s)}  sans reponse : {self.timeouts}")
        if not s:
            return
        p95 = s[min(len(s) - 1, int(0.95 * len(s)))]
        print(f"Latence (ms) : min {s[0]:.2f} | moyenne {statistics.mean(s):.2f} | "
              f"p95 {p95:.2f} | max {s[-1]:.2f}")
        print("Objectif < 50 ms :", "ATTEINT" if p95 < 50.0 else "NON ATTEINT")


def main(args=None):
    rclpy.init(args=args)
    node = LatencyProbe()
    try:
        while rclpy.ok() and not node.done:
            rclpy.spin_once(node, timeout_sec=0.1)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
