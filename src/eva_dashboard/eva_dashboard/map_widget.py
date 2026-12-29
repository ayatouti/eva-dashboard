"""Widget Qt de carte 2D simplifiee (ROLE P3, integre par P4).

Interface a respecter (contrat entre P3 et P4) :
    MapWidget.set_path(points)       points = [(x, y), ...] en metres
    MapWidget.set_obstacles(points)  points = [(x, y), ...] en metres
Repere : vehicule en bas au centre, x vers le haut (avant), y vers la gauche.
"""
from PyQt5.QtCore import QPointF, Qt
from PyQt5.QtGui import QColor, QPainter, QPen, QPolygonF
from PyQt5.QtWidgets import QWidget


class MapWidget(QWidget):
    def __init__(self, view_range_m=50.0, parent=None):
        super().__init__(parent)
        self.view_range_m = view_range_m
        self._path = []
        self._obstacles = []
        self.setMinimumSize(320, 320)

    def set_path(self, points):
        self._path = list(points)
        self.update()

    def set_obstacles(self, points):
        self._obstacles = list(points)
        self.update()

    def _scale(self):
        return (self.height() - 40) / self.view_range_m

    def _to_screen(self, x, y):
        s = self._scale()
        return QPointF(self.width() / 2.0 - y * s, self.height() - 20.0 - x * s)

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

        # obstacles
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#ff4d4d"))
        for x, y in self._obstacles:
            p.drawEllipse(self._to_screen(x, y), 7.0, 7.0)

        # vehicule
        p.setBrush(QColor("#7bd88f"))
        p.drawPolygon(QPolygonF([
            QPointF(origin.x(), origin.y() - 12),
            QPointF(origin.x() - 8, origin.y() + 8),
            QPointF(origin.x() + 8, origin.y() + 8),
        ]))
        p.end()
