"""Displays overall character statistics and attribute progression."""

import sqlite3

from PySide6.QtCore import Qt

from PySide6.QtWidgets import (
    QWidget,
    QFrame,
    QLabel,
    QProgressBar,
    QScrollArea,
    QHBoxLayout,
    QVBoxLayout,
    QGridLayout
)

from config import MAX_LEVEL

from models.attribute import AttributeType

from services.character_service import (
    CharacterService,
    CharacterSummary
)

from ui.widgets.radar_chart import RadarChart


class DashboardPage(QWidget):

    def __init__(
        self,
        character_service: CharacterService
    ) -> None:

        super().__init__()

        self.character_service = character_service

        self.attribute_widgets: dict[
            AttributeType,
            tuple[QLabel, QLabel, QProgressBar]
        ] = {}

        self._build_ui()

    def _build_ui(self) -> None:

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()

        layout = QVBoxLayout(content)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # Page header

        title = QLabel("Character Overview")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Your experience. Your abilities. Your progression."
        )

        subtitle.setWordWrap(True)

        self.status_label = QLabel()
        self.status_label.setWordWrap(True)
        self.status_label.setTextFormat(
            Qt.TextFormat.PlainText
        )

        self.status_label.hide()

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(self.status_label)

        # Lifetime statistics

        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(12)

        skills_card, self.skills_value = (
            self._create_stat_card("Skills Tracked")
        )

        hours_card, self.hours_value = (
            self._create_stat_card("Practice Hours")
        )

        xp_card, self.xp_value = (
            self._create_stat_card("Earned XP")
        )

        stats_layout.addWidget(skills_card, 1)
        stats_layout.addWidget(hours_card, 1)
        stats_layout.addWidget(xp_card, 1)

        layout.addLayout(stats_layout)

        # Radar chart container

        radar_card = QFrame()
        radar_card.setObjectName("radarCard")
        radar_card.setFrameShape(QFrame.Shape.StyledPanel)

        self.radar_layout = QVBoxLayout(radar_card)
        self.radar_layout.setContentsMargins(16, 16, 16, 16)

        radar_heading = QLabel("The Heroic Eight")
        radar_heading.setObjectName("sectionTitle")

        self.radar_chart = RadarChart(
            labels=[
                attribute_type.value.title()
                for attribute_type in AttributeType
            ],
            maximum=MAX_LEVEL
        )

        self.radar_layout.addWidget(radar_heading)
        self.radar_layout.addWidget(self.radar_chart)

        layout.addWidget(radar_card)

        # Individual attributes

        attribute_heading = QLabel("Attributes")
        attribute_heading.setObjectName("sectionTitle")

        layout.addWidget(attribute_heading)

        attribute_grid = QGridLayout()
        attribute_grid.setSpacing(12)

        attribute_grid.setColumnStretch(0, 1)
        attribute_grid.setColumnStretch(1, 1)

        for index, attribute_type in enumerate(AttributeType):

            card = self._create_attribute_card(
                attribute_type
            )

            row, column = divmod(index, 2)

            attribute_grid.addWidget(
                card,
                row,
                column
            )

        layout.addLayout(attribute_grid)

        # Highest-level skill

        highest_card, self.highest_skill_value = (
            self._create_stat_card("Highest-Level Skill")
        )

        self.highest_skill_value.setWordWrap(True)

        layout.addWidget(highest_card)

        layout.addStretch()

        scroll_area.setWidget(content)

        outer_layout.addWidget(scroll_area)

    @staticmethod
    def _create_stat_card(
        title: str
    ) -> tuple[QFrame, QLabel]:

        card = QFrame()
        card.setObjectName("statCard")
        card.setFrameShape(QFrame.Shape.StyledPanel)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(6)

        heading = QLabel(title)
        heading.setObjectName("statTitle")

        value = QLabel("—")
        value.setObjectName("statValue")
        value.setTextFormat(Qt.TextFormat.PlainText)

        layout.addWidget(heading)
        layout.addWidget(value)

        return card, value

    def _create_attribute_card(
        self,
        attribute_type: AttributeType
    ) -> QFrame:

        card = QFrame()
        card.setObjectName("attributeCard")
        card.setFrameShape(QFrame.Shape.StyledPanel)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        header = QHBoxLayout()

        name = QLabel(
            attribute_type.value.title()
        )

        name.setObjectName("attributeName")

        level = QLabel("—")
        level.setObjectName("attributeLevel")

        header.addWidget(name)
        header.addStretch()
        header.addWidget(level)

        xp = QLabel("— XP")
        xp.setObjectName("attributeXP")

        progress_bar = QProgressBar()
        progress_bar.setRange(0, MAX_LEVEL * 100)
        progress_bar.setTextVisible(False)
        progress_bar.setValue(0)

        layout.addLayout(header)
        layout.addWidget(progress_bar)
        layout.addWidget(xp)

        self.attribute_widgets[attribute_type] = (
            level,
            xp,
            progress_bar
        )

        return card

    def refresh(self) -> None:

        try:

            summary = (
                self.character_service.get_character_summary()
            )

        except (ValueError, sqlite3.Error) as error:

            self.status_label.setText(
                f"Unable to refresh dashboard: {error}\n"
                "Displayed statistics may be out of date."
            )

            self.status_label.show()

            return

        self.status_label.clear()
        self.status_label.hide()

        self._populate_statistics(summary)
        self._populate_attributes(summary)
        self._populate_radar_chart(summary)
        self._populate_highest_skill(summary)

    def _populate_statistics(
        self,
        summary: CharacterSummary
    ) -> None:

        self.skills_value.setText(
            f"{summary.skill_count:,}"
        )

        self.hours_value.setText(
            f"{summary.total_hours:,.1f}"
        )

        self.xp_value.setText(
            f"{summary.total_earned_xp:,}"
        )

    def _populate_attributes(
        self,
        summary: CharacterSummary
    ) -> None:

        for attribute in summary.attributes:

            attribute_type = attribute.attribute_type

            level_label, xp_label, progress_bar = (
                self.attribute_widgets[attribute_type]
            )

            attribute_xp = summary.attribute_xp.get(
                attribute_type,
                0.0
            )

            level_label.setText(
                f"Lv. {attribute.level:.2f}"
            )

            xp_label.setText(
                f"{attribute_xp:,.2f} XP"
            )

            progress_bar.setValue(
                round(attribute.level * 100)
            )

    def _populate_highest_skill(
        self,
        summary: CharacterSummary
    ) -> None:

        highest = summary.highest_skill

        if highest is None:

            self.highest_skill_value.setText(
                "No skills tracked yet."
            )

            return

        archive_status = (
            " (Archived)"
            if highest.skill.is_archived
            else ""
        )

        self.highest_skill_value.setText(
            f"{highest.skill.name}{archive_status}"
            f" — Lv. {highest.level:.2f}"
        )
    def _populate_radar_chart(
        self,
        summary: CharacterSummary
    ) -> None:

        levels_by_type = {
            attribute.attribute_type: attribute.level
            for attribute in summary.attributes
        }

        values = [
            levels_by_type[attribute_type]
            for attribute_type in AttributeType
        ]

        self.radar_chart.set_values(values)