import math
import time

from PyQt5.QtCore import QPointF, Qt, QTimer
from PyQt5.QtGui import QColor, QPainter, QPen, QPolygonF
from PyQt5.QtWidgets import QWidget

OBSTACLE_STALE_S = 1.0   # obstacles publies a 10 Hz
PATH_STALE_S = 2.0       # trajectoire publiee a 2 Hz


class MapWidget(QWidget):
    def __init__(self, view_range_m=50.0, parent=None):
        super().__init__(parent)
        self.view_range_m = view_range_m
        self._path = []
        self._obstacles = []
        self._path_time = None
        self._obstacles_time = None
        self.setMinimumSize(320, 320)

        # Redessine regulierement, meme sans nouveau message, pour que
        # l'alerte "pas de donnees" apparaisse quand tout s'arrete.
        self._refresh = QTimer(self)
        self._refresh.timeout.connect(self.update)
        self._refresh.start(500)

    def set_path(self, points):
        self._path = list(points)
        self._path_time = time.monotonic()
        self.update()

    def set_obstacles(self, points):
        self._obstacles = list(points)
        self._obstacles_time = time.monotonic()
        self.update()

    def _scale(self):
        return (self.height() - 40) / self.view_range_m

    def _to_screen(self, x, y):
        s = self._scale()
        return QPointF(self.width() / 2.0 - y * s, self.height() - 20.0 - x * s)

    def _status(self):
        """Retourne un message d'etat, ou None si les donnees sont recentes."""
        if self._path_time is None and self._obstacles_time is None:
            return "En attente de donnees..."
        now = time.monotonic()
        if self._obstacles_time is None or now - self._obstacles_time > OBSTACLE_STALE_S:
            return "Pas de donnees recentes"
        if self._path_time is None or now - self._path_time > PATH_STALE_S:
            return "Pas de donnees recentes"
        return None

    @staticmethod
    def _obstacle_color(distance_m):
        if distance_m < 15.0:
            return QColor("#ff4d4d")   # rouge : proche
        if distance_m < 30.0:
            return QColor("#ffb020")   # orange : moyen
        return QColor("#8a93a6")       # gris : loin

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor("#0d1016"))
        origin = self._to_screen(0.0, 0.0)
        s = self._scale()

        # anneaux de distance tous les 10 m
        p.setPen(QPen(QColor("#2a3140"), 1))
        r = 10.0
        while r <= self.view_range_m:
            p.drawEllipse(origin, r * s, r * s)
            p.drawText(QPointF(origin.x() + 4, origin.y() - r * s - 2), f"{int(r)} m")
            r += 10.0

        # trajectoire
        if len(self._path) >= 2:
            p.setPen(QPen(QColor("#37d6e0"), 3))
            p.drawPolyline(QPolygonF([self._to_screen(x, y) for x, y in self._path]))

        # obstacles, colores selon la distance au vehicule
        p.setPen(Qt.NoPen)
        nearest = None
        for x, y in self._obstacles:
            dist = math.hypot(x, y)
            nearest = dist if nearest is None else min(nearest, dist)
            p.setBrush(self._obstacle_color(dist))
            p.drawEllipse(self._to_screen(x, y), 7.0, 7.0)

        # vehicule (triangle pointe vers le haut)
        p.setBrush(QColor("#7bd88f"))
        p.drawPolygon(QPolygonF([
            QPointF(origin.x(), origin.y() - 12),
            QPointF(origin.x() - 8, origin.y() + 8),
            QPointF(origin.x() + 8, origin.y() + 8),
        ]))

        # textes d'information
        p.setPen(QColor("#e8eaf0"))
        if nearest is not None:
            p.drawText(10, 20, f"Obstacle le plus proche : {nearest:.1f} m")
        status = self._status()
        if status:
            p.setPen(QColor("#ff4d4d"))
            p.drawText(10, 40, status)
        p.end()