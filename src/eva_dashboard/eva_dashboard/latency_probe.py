"""Mesures de performance (ROLE P6).

1. Boucle de commande : demande de mode -> confirmation sur /vehicle/mode.
2. Donnees continues : intervalle entre deux messages /vehicle/speed.
   (Float32 n'a pas d'horodatage : la latence aller ne peut pas etre mesuree.)
3. Dessin Qt : temps pour mettre a jour et redessiner la vitesse et la carte
   du tableau de bord. L'ecran physique n'est pas compris.

Resultats : mesures.csv et graphique.svg dans le dossier "outdir".

    ros2 run eva_dashboard latency_probe --ros-args -p trials:=30
"""
import csv
import os
import statistics
import sys
import time

import rclpy
from geometry_msgs.msg import PoseArray
from PyQt5.QtWidgets import QApplication
from rclpy.node import Node
from std_msgs.msg import Float32, String

from eva_dashboard.dashboard import MainWindow, Signals

SERIES = {
    "commande": "Demande de mode -> confirmation (ms)",
    "intervalle_vitesse": "Intervalle entre deux vitesses (ms), attendu 50",
    "dessin_vitesse": "Dessin de la vitesse (ms)",
    "dessin_carte": "Dessin des obstacles sur la carte (ms)",
}


class LatencyProbe(Node):
    def __init__(self):
        super().__init__("latency_probe")
        self.declare_parameter("trials", 30)
        self.declare_parameter("samples", 100)
        self.declare_parameter("outdir", "docs/tests")
        self.trials = int(self.get_parameter("trials").value)
        self.samples = int(self.get_parameter("samples").value)
        self.outdir = self.get_parameter("outdir").value
        self.results = {name: [] for name in SERIES}
        self.current = None
        self.speeds = []       # (instant de reception, valeur)
        self.obstacles = []
        self.pub = self.create_publisher(String, "/hmi/mode_request", 10)
        self.create_subscription(String, "/vehicle/mode", self.on_mode, 10)
        self.create_subscription(Float32, "/vehicle/speed", self.on_speed, 10)
        self.create_subscription(PoseArray, "/perception/obstacles", self.on_obstacles, 10)

    def on_mode(self, msg):
        self.current = msg.data

    def on_speed(self, msg):
        self.speeds.append((time.perf_counter(), float(msg.data)))

    def on_obstacles(self, msg):
        self.obstacles.append([(p.position.x, p.position.y) for p in msg.poses])

    def wait(self, condition, timeout):
        end = time.perf_counter() + timeout
        while rclpy.ok() and not condition() and time.perf_counter() < end:
            rclpy.spin_once(self, timeout_sec=0.001)
        return condition()


def measure_commands(node):
    for _ in range(node.trials):
        target = "ASSISTED" if node.current != "ASSISTED" else "MANUAL"
        start = time.perf_counter()
        node.pub.publish(String(data=target))
        if node.wait(lambda: node.current == target, 1.0):
            node.results["commande"].append((time.perf_counter() - start) * 1000)
        node.wait(lambda: False, 0.2)


def measure_intervals(node):
    node.speeds.clear()
    node.wait(lambda: len(node.speeds) > node.samples, node.samples * 0.2)
    times = [t for t, _ in node.speeds]
    node.results["intervalle_vitesse"] = [(b - a) * 1000 for a, b in zip(times, times[1:])]


def measure_drawing(node):
    app = QApplication.instance() or QApplication(sys.argv[:1])
    window = MainWindow(None, Signals())
    window.show()
    app.processEvents()

    def timed(update, widget):
        start = time.perf_counter()
        update()
        widget.repaint()
        app.processEvents()
        return (time.perf_counter() - start) * 1000

    values = [v for _, v in node.speeds] or [0.0]
    scenes = node.obstacles or [[]]
    for i in range(node.samples):
        value, scene = values[i % len(values)], scenes[i % len(scenes)]
        node.results["dessin_vitesse"].append(
            timed(lambda: window.on_speed(value), window.speed_label))
        node.results["dessin_carte"].append(
            timed(lambda: window.map.set_obstacles(scene), window.map))
    window.close()


def summary(values):
    s = sorted(values)
    p95 = s[min(len(s) - 1, int(0.95 * len(s)))]
    return (f"n={len(s)} | min {s[0]:.2f} | moyenne {statistics.mean(s):.2f} | "
            f"p95 {p95:.2f} | max {s[-1]:.2f}")


def histogram(results, bins=20):
    """Un histogramme par serie, en SVG (aucune bibliotheque a installer)."""
    parts = []
    for row, (name, title) in enumerate(SERIES.items()):
        values = results[name]
        top = row * 220
        parts.append(f'<text x="20" y="{top + 24}" font-size="16">{title.replace(">", "&gt;")}</text>')
        if not values:
            parts.append(f'<text x="20" y="{top + 60}">aucune mesure</text>')
            continue
        low, high = min(values), max(values)
        width = (high - low) / bins or 1.0
        counts = [0] * bins
        for v in values:
            counts[min(bins - 1, int((v - low) / width))] += 1
        for i, count in enumerate(counts):
            h = 140 * count / max(counts)
            x = 20 + i * 33
            parts.append(f'<rect x="{x}" y="{top + 185 - h:.1f}" width="30" height="{h:.1f}" fill="#1976d2"/>')
            if count:
                parts.append(f'<text x="{x + 15}" y="{top + 180 - h:.1f}" font-size="11" text-anchor="middle">{count}</text>')
        parts.append(f'<text x="20" y="{top + 202}" font-size="12">{low:.2f} ms</text>')
        parts.append(f'<text x="677" y="{top + 202}" font-size="12" text-anchor="end">{high:.2f} ms</text>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="700" height="880" font-family="sans-serif">'
            '<rect width="700" height="880" fill="white"/>' + "".join(parts) + "</svg>")


def save(node):
    os.makedirs(node.outdir, exist_ok=True)
    with open(os.path.join(node.outdir, "mesures.csv"), "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["mesure", "essai", "ms"])
        for name, values in node.results.items():
            out.writerows([name, i + 1, f"{v:.3f}"] for i, v in enumerate(values))
    with open(os.path.join(node.outdir, "graphique.svg"), "w") as f:
        f.write(histogram(node.results))


def main(args=None):
    rclpy.init(args=args)
    node = LatencyProbe()
    try:
        if not node.wait(lambda: node.current is not None, 10.0):
            print("Aucun /vehicle/mode : lancez d'abord eva.launch.py")
            return
        print("1/3 boucle de commande...")
        measure_commands(node)
        print("2/3 intervalles de la vitesse...")
        measure_intervals(node)
        print("3/3 temps de dessin...")
        measure_drawing(node)
        save(node)
        for name, values in node.results.items():
            print(f"{name:20s} {summary(values) if values else 'aucune mesure'}")
        print(f"Sans reponse : {node.trials - len(node.results['commande'])}/{node.trials}")
        print(f"Fichiers : {node.outdir}/mesures.csv et {node.outdir}/graphique.svg")
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
