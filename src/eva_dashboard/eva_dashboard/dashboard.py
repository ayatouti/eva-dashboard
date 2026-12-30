"""Tableau de bord Qt + pont ROS 2 (ROLE P4).

Architecture : ROS 2 tourne dans un thread (rclpy.spin), Qt dans le thread
principal. Les callbacks ROS n'appellent JAMAIS les widgets directement : ils
emettent des signaux Qt (classe Signals), recus dans le thread de l'interface.

Regle de securite : l'interface ne fait que DEMANDER un mode
(/hmi/mode_request). Le mode affiche est toujours celui publie par le
vehicule (/vehicle/mode).
"""
import sys
import threading
from datetime import datetime

import rclpy
from geometry_msgs.msg import PoseArray
from nav_msgs.msg import Path
from PyQt5.QtCore import QObject, Qt, pyqtSignal
from PyQt5.QtGui import QColor
from PyQt5.QtWidgets import (QApplication, QHBoxLayout, QLabel, QListWidget,
                             QListWidgetItem, QMainWindow, QProgressBar,
                             QPushButton, QVBoxLayout, QWidget)
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import BatteryState
from std_msgs.msg import Bool, Float32, String

from eva_dashboard.map_widget import MapWidget

MODES = ("MANUAL", "ASSISTED", "AUTONOMOUS")
MODE_NAMES = {"MANUAL": "Manuel", "ASSISTED": "Assisté", "AUTONOMOUS": "Autonome"}
MODE_COLORS = {"MANUAL": "#cfd3dc", "ASSISTED": "#ffb020", "AUTONOMOUS": "#7bd88f"}
ALERT_COLORS = {"INFO": "#4aa3ff", "WARNING": "#ffb020", "CRITICAL": "#ff4d4d"}


class Signals(QObject):
    speed = pyqtSignal(float)
    battery = pyqtSignal(float, float, float)   # pourcentage 0-1, tension V, temperature C
    mode = pyqtSignal(str)
    alert = pyqtSignal(str)
    path = pyqtSignal(list)
    obstacles = pyqtSignal(list)
    voice = pyqtSignal(str)


class DashboardNode(Node):
    def __init__(self, signals):
        super().__init__("dashboard")
        self.sig = signals
        self.create_subscription(Float32, "/vehicle/speed",
                                 lambda m: self.sig.speed.emit(float(m.data)), 10)
        self.create_subscription(BatteryState, "/vehicle/battery", self._on_battery, 10)
        self.create_subscription(String, "/vehicle/mode",
                                 lambda m: self.sig.mode.emit(m.data), 10)
        self.create_subscription(String, "/vehicle/alert",
                                 lambda m: self.sig.alert.emit(m.data), 10)
        self.create_subscription(Path, "/planning/path", self._on_path, 10)
        self.create_subscription(PoseArray, "/perception/obstacles", self._on_obstacles, 10)
        self.create_subscription(String, "/hmi/voice_text",
                                 lambda m: self.sig.voice.emit(m.data), 10)

        self.pub_request = self.create_publisher(String, "/hmi/mode_request", 10)
        self.pub_estop = self.create_publisher(Bool, "/hmi/emergency_stop", 10)

    def _on_battery(self, msg):
        self.sig.battery.emit(float(msg.percentage), float(msg.voltage), float(msg.temperature))

    def _on_path(self, msg):
        self.sig.path.emit([(p.pose.position.x, p.pose.position.y) for p in msg.poses])

    def _on_obstacles(self, msg):
        self.sig.obstacles.emit([(p.position.x, p.position.y) for p in msg.poses])

    def request_mode(self, mode):
        self.pub_request.publish(String(data=mode))

    def emergency_stop(self, engaged):
        self.pub_estop.publish(Bool(data=engaged))


class MainWindow(QMainWindow):
    def __init__(self, node, signals):
        super().__init__()
        self.node = node
        self.setWindowTitle("EVA - Tableau de bord")
        self.resize(1100, 680)
        self.setStyleSheet("QWidget{background:#12151c;color:#e8eaf0;}"
                           "QPushButton{background:#232a38;padding:8px;border-radius:4px;}"
                           "QPushButton:hover{background:#2f384b;}")

        # --- colonne de gauche : donnees ---
        self.speed_label = QLabel("0")
        self.speed_label.setStyleSheet("font-size:96px;font-weight:bold;")
        self.speed_label.setAlignment(Qt.AlignCenter)
        unit = QLabel("km/h")
        unit.setAlignment(Qt.AlignCenter)

        self.battery_bar = QProgressBar()
        self.battery_bar.setRange(0, 100)
        self.battery_bar.setFormat("Batterie %p %")
        self.battery_info = QLabel("-")

        self.mode_label = QLabel("Mode : ?")
        self.mode_label.setStyleSheet("font-size:28px;font-weight:bold;")
        self.mode_label.setAlignment(Qt.AlignCenter)

        mode_row = QHBoxLayout()
        self.mode_buttons = {}
        for m in MODES:
            b = QPushButton(MODE_NAMES[m])
            self.mode_buttons[m] = b
            b.clicked.connect(lambda _checked, mode=m: self.node.request_mode(mode))
            mode_row.addWidget(b)

        estop = QPushButton("ARRET D'URGENCE")
        estop.setStyleSheet("background:#b3261e;font-weight:bold;padding:14px;")
        estop.clicked.connect(lambda: self.node.emergency_stop(True))
        rearm = QPushButton("Rearmer")
        rearm.clicked.connect(lambda: self.node.emergency_stop(False))

        left = QVBoxLayout()
        for w in (self.speed_label, unit, self.mode_label):
            left.addWidget(w)
        left.addLayout(mode_row)
        left.addWidget(self.battery_bar)
        left.addWidget(self.battery_info)
        left.addStretch(1)
        left.addWidget(estop)
        left.addWidget(rearm)

        # --- colonne de droite : carte + alertes ---
        self.map = MapWidget()
        self.voice_label = QLabel("Voix : -")
        self.alerts = QListWidget()
        self.alerts.setMaximumHeight(150)

        right = QVBoxLayout()
        right.addWidget(self.map, 1)
        right.addWidget(self.voice_label)
        right.addWidget(QLabel("Alertes"))
        right.addWidget(self.alerts)

        root = QHBoxLayout()
        root.addLayout(left, 1)
        root.addLayout(right, 2)
        central = QWidget()
        central.setLayout(root)
        self.setCentralWidget(central)

        signals.speed.connect(self.on_speed)
        signals.battery.connect(self.on_battery)
        signals.mode.connect(self.on_mode)
        signals.alert.connect(self.on_alert)
        signals.path.connect(self.map.set_path)
        signals.obstacles.connect(self.map.set_obstacles)
        signals.voice.connect(lambda t: self.voice_label.setText(f"Voix : {t}"))

    def on_speed(self, kmh):
        self.speed_label.setText(f"{kmh:.0f}")

    def on_battery(self, pct, volt, temp):
        self.battery_bar.setValue(int(round(pct * 100)))
        # vert > 50 %, orange de 20 a 50 %, rouge sous 20 % (seuil d'alerte)
        color = "#7bd88f" if pct > 0.5 else "#ffb020" if pct >= 0.2 else "#ff4d4d"
        self.battery_bar.setStyleSheet(f"QProgressBar{{text-align:center;border:1px solid #555;}}"
            f"QProgressBar::chunk{{background:{color};}}")
        self.battery_info.setText(f"{volt:.1f} V   {temp:.1f} C")

    def on_mode(self, mode):
        self.mode_label.setText(f"Mode : {MODE_NAMES.get(mode, mode)}")
        # bouton bleu = mode reellement actif (publie par le vehicule)
        for name, button in self.mode_buttons.items():
            style = "background:#1976d2;font-weight:bold;" if name == mode else ""
            if button.styleSheet() != style:
                button.setStyleSheet(style)
        color = MODE_COLORS.get(mode, "#e8eaf0")
        self.mode_label.setStyleSheet(f"font-size:28px;font-weight:bold;color:{color};")

    def on_alert(self, raw):
        level, _, text = raw.partition("|")
        if not text:
            level, text = "INFO", raw
        item = QListWidgetItem(f"{datetime.now():%H:%M:%S}  {text}")
        item.setForeground(QColor(ALERT_COLORS.get(level, "#e8eaf0")))
        self.alerts.insertItem(0, item)
        while self.alerts.count() > 50:
            self.alerts.takeItem(self.alerts.count() - 1)


def _spin(node):
    try:
        rclpy.spin(node)
    except (ExternalShutdownException, KeyboardInterrupt):
        pass


def main(args=None):
    rclpy.init(args=args)
    app = QApplication(sys.argv[:1])
    signals = Signals()
    node = DashboardNode(signals)
    spin_thread = threading.Thread(target=_spin, args=(node,), daemon=True)
    spin_thread.start()

    window = MainWindow(node, signals)
    window.show()
    code = app.exec_()

    rclpy.try_shutdown()
    spin_thread.join(timeout=2.0)
    node.destroy_node()
    sys.exit(code)


if __name__ == "__main__":
    main()
