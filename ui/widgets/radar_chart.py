"""Provides a reusable radar chart widget using Qt painting."""

import math

from collections.abc import Sequence

from PySide6.QtCore import Qt, QPointF, QRectF, QSize

from PySide6.QtGui import (
    QPainter,
    QPaintEvent,
    QPen,
    QColor,
    QPolygonF,
    QPalette
)

from PySide6.QtWidgets import QWidget, QSizePolicy


class RadarChart(QWidget):

    def __init__(
        self,
        labels: Sequence[str],
        maximum: float = 100.0,
        parent: QWidget | None = None
    ) -> None:

        super().__init__(parent)

        if len(labels) < 3:
            raise ValueError(
                "A radar chart requires at least three axes."
            )

        if not math.isfinite(maximum) or maximum <= 0:
            raise ValueError(
                "Maximum value must be positive and finite."
            )

        self._labels = tuple(labels)
        self._maximum = float(maximum)

        self._values = tuple(
            0.0 for _ in self._labels
        )

        self._ring_count = 5

        self.setMinimumSize(320, 280)

        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred
        )

    def sizeHint(self) -> QSize:

        return QSize(520, 350)

    def set_values(
        self,
        values: Sequence[float]
    ) -> None:

        if len(values) != len(self._labels):
            raise ValueError(
                "Each radar chart axis requires a value."
            )

        numeric_values = tuple(
            float(value) for value in values
        )

        if not all(
            math.isfinite(value)
            for value in numeric_values
        ):
            raise ValueError(
                "Radar chart values must be finite."
            )

        self._values = tuple(
            max(0.0, min(value, self._maximum))
            for value in numeric_values
        )

        self.update()

    def _angle(self, index: int) -> float:

        return (
            2 * math.pi * index / len(self._labels)
            - math.pi / 2
        )

    def _point(
        self,
        center: QPointF,
        radius: float,
        index: int
    ) -> QPointF:

        angle = self._angle(index)

        return QPointF(
            center.x() + radius * math.cos(angle),
            center.y() + radius * math.sin(angle)
        )

    def paintEvent(self, event: QPaintEvent) -> None:

        painter = QPainter(self)

        try:

            painter.setRenderHint(
                QPainter.RenderHint.Antialiasing
            )

            center = QPointF(
                self.width() / 2,
                self.height() / 2
            )

            metrics = painter.fontMetrics()

            label_width = max(
                metrics.horizontalAdvance(label)
                for label in self._labels
            ) + 8

            label_height = metrics.height() + 6

            padding = 12
            label_gap = 12

            radius = min(
                self.width() / 2
                - padding
                - label_gap
                - label_width,

                self.height() / 2
                - padding
                - label_gap
                - label_height
            )

            if radius <= 0:
                return

            palette = self.palette()

            text_color = palette.color(
                QPalette.ColorRole.WindowText
            )

            grid_color = palette.color(
                QPalette.ColorRole.Mid
            )

            grid_color.setAlpha(150)

            background_color = palette.color(
                QPalette.ColorRole.Window
            )

            accent_color = QColor(
                "#2dd4bf"
                if background_color.lightness() < 128
                else "#0d9488"
            )

            self._draw_grid(
                painter,
                center,
                radius,
                grid_color,
                text_color
            )

            self._draw_values(
                painter,
                center,
                radius,
                accent_color
            )

            self._draw_labels(
                painter,
                center,
                radius + label_gap,
                label_width,
                label_height,
                text_color
            )

        finally:

            painter.end()

    def _draw_grid(
        self,
        painter: QPainter,
        center: QPointF,
        radius: float,
        grid_color: QColor,
        text_color: QColor
    ) -> None:

        pen = QPen(grid_color)
        pen.setWidthF(1.0)

        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)

        # Draw concentric polygons.

        for ring in range(1, self._ring_count + 1):

            fraction = ring / self._ring_count

            ring_radius = radius * fraction

            points = [
                self._point(center, ring_radius, index)
                for index in range(len(self._labels))
            ]

            painter.drawPolygon(
                QPolygonF(points)
            )

        # Draw the individual axes.

        for index in range(len(self._labels)):

            endpoint = self._point(
                center,
                radius,
                index
            )

            painter.drawLine(
                center,
                endpoint
            )

        # Draw the scale labels.

        scale_color = QColor(text_color)
        scale_color.setAlpha(170)

        painter.setPen(scale_color)

        for ring in range(1, self._ring_count + 1):

            fraction = ring / self._ring_count

            value = self._maximum * fraction

            point = self._point(
                center,
                radius * fraction,
                0
            )

            painter.drawText(
                QRectF(
                    point.x() + 5,
                    point.y() - 15,
                    50,
                    16
                ),
                Qt.AlignmentFlag.AlignLeft
                | Qt.AlignmentFlag.AlignVCenter,
                f"{value:g}"
            )

    def _draw_values(
        self,
        painter: QPainter,
        center: QPointF,
        radius: float,
        accent_color: QColor
    ) -> None:

        points = []

        for index, value in enumerate(self._values):

            fraction = value / self._maximum

            point = self._point(
                center,
                radius * fraction,
                index
            )

            points.append(point)

        fill_color = QColor(accent_color)
        fill_color.setAlpha(60)

        outline_pen = QPen(accent_color)
        outline_pen.setWidthF(2.0)

        painter.setPen(outline_pen)
        painter.setBrush(fill_color)

        painter.drawPolygon(
            QPolygonF(points)
        )

        # Draw markers at each polygon vertex.

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(accent_color)

        for point in points:

            painter.drawEllipse(
                point,
                3.5,
                3.5
            )

    def _draw_labels(
        self,
        painter: QPainter,
        center: QPointF,
        radius: float,
        label_width: float,
        label_height: float,
        text_color: QColor
    ) -> None:

        painter.setPen(text_color)

        for index, label in enumerate(self._labels):

            point = self._point(
                center,
                radius,
                index
            )

            angle = self._angle(index)

            horizontal = math.cos(angle)
            vertical = math.sin(angle)

            x = point.x() - label_width / 2
            y = point.y() - label_height / 2

            if horizontal > 0.1:
                x = point.x()

            elif horizontal < -0.1:
                x = point.x() - label_width

            if vertical > 0.1:
                y = point.y()

            elif vertical < -0.1:
                y = point.y() - label_height

            label_rect = QRectF(
                x,
                y,
                label_width,
                label_height
            )

            painter.drawText(
                label_rect,
                Qt.AlignmentFlag.AlignCenter,
                label
            )