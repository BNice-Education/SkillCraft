"""Displays the user's skills and their current progression."""

import sqlite3

from PySide6.QtCore import Qt, Signal

from PySide6.QtWidgets import (
    QWidget,
    QFrame,
    QLabel,
    QPushButton,
    QProgressBar,
    QScrollArea,
    QHBoxLayout,
    QVBoxLayout,
    QComboBox,
)

from config import MAX_LEVEL

from services.skill_service import SkillService, SkillSummary


class SkillsPage(QWidget):

    add_skill_requested = Signal()
    skill_details_requested = Signal(int)
    practice_requested = Signal(int)

    def __init__(self, skill_service: SkillService) -> None:
        super().__init__()
        self.skill_service = skill_service
        self._build_ui()

    def _build_ui(self) -> None:

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        header = QHBoxLayout()

        title = QLabel("Skills")
        title.setObjectName("pageTitle")

        self.add_button = QPushButton("Add Skill")

        self.add_button.clicked.connect(
            lambda: self.add_skill_requested.emit()
        )

        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.add_button)

        subtitle = QLabel("Develop and track your abilities.")

        filter_layout = QHBoxLayout()

        self.filter_input = QComboBox()

        self.filter_input.addItem("Active Skills", "active")
        self.filter_input.addItem("Archived Skills", "archived")
        self.filter_input.addItem("All Skills", "all")

        filter_layout.addWidget(QLabel("Show:"))
        filter_layout.addWidget(self.filter_input)
        filter_layout.addStretch()

        self.status_label = QLabel()
        self.status_label.setWordWrap(True)
        self.status_label.setTextFormat(Qt.TextFormat.PlainText)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)

        self.cards_container = QWidget()

        self.cards_layout = QVBoxLayout(
            self.cards_container
        )

        self.cards_layout.setContentsMargins(0, 0, 0, 0)
        self.cards_layout.setSpacing(12)

        scroll_area.setWidget(self.cards_container)

        layout.addLayout(header)
        layout.addWidget(subtitle)
        layout.addWidget(self.status_label)
        layout.addWidget(scroll_area, 1)

        layout.addLayout(header)
        layout.addWidget(subtitle)
        layout.addLayout(filter_layout)
        layout.addWidget(self.status_label)
        layout.addWidget(scroll_area, 1)

        self.filter_input.currentIndexChanged.connect(
            self.refresh
        )

    def refresh(self) -> None:

        filter_mode = self.filter_input.currentData()

        try:

            summaries = self.skill_service.get_skills(
                include_archived=(filter_mode != "active")
            )

            if filter_mode == "archived":

                summaries = [
                    summary
                    for summary in summaries
                    if summary.skill.is_archived
                ]

        except (sqlite3.Error, ValueError) as error:

            self.status_label.setText(
                f"Unable to refresh skills: {error}"
            )

            return

        self._clear_cards()

        if not summaries:

            messages = {
                "active": "No active skills.",
                "archived": "No archived skills.",
                "all": "No skills yet. Create a skill to get started."
            }

            self.status_label.setText(
                messages[filter_mode]
            )

        else:

            self.status_label.setText(
                f"Skills displayed: {len(summaries)}"
            )

            for summary in summaries:

                card = self._create_skill_card(summary)

                self.cards_layout.addWidget(card)

        self.cards_layout.addStretch()

    def _clear_cards(self) -> None:

        while self.cards_layout.count():

            item = self.cards_layout.takeAt(0)

            widget = item.widget()

            if widget is not None:
                widget.hide()
                widget.deleteLater()

    def _create_skill_card(
        self,
        summary: SkillSummary
    ) -> QFrame:

        skill = summary.skill
        skill_id = skill.skill_id

        if skill_id is None:
            raise ValueError("Skill must have an ID.")

        card = QFrame()
        card.setObjectName("skillCard")
        card.setFrameShape(QFrame.Shape.StyledPanel)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(8)

        header = QHBoxLayout()

        name = QLabel(
            f"{skill.name} (Archived)"
            if skill.is_archived
            else skill.name
        )
        name.setObjectName("skillName")
        name.setTextFormat(Qt.TextFormat.PlainText)
        name.setWordWrap(True)

        level = QLabel(f"Lv. {int(summary.level)}")
        level.setObjectName("skillLevel")

        header.addWidget(name, 1)
        header.addWidget(level)

        layout.addLayout(header)

        if skill.description:

            description = QLabel(skill.description)
            description.setTextFormat(Qt.TextFormat.PlainText)
            description.setWordWrap(True)

            layout.addWidget(description)

        attribute_text = " · ".join(
            f"{weight.attribute_type.value.title()} "
            f"({weight.weight:.0%})"
            for weight in summary.attribute_weights
        )

        attributes = QLabel(attribute_text)
        attributes.setObjectName("skillAttributes")
        attributes.setWordWrap(True)

        layout.addWidget(attributes)

        progress_bar = QProgressBar()
        progress_bar.setRange(0, 100)
        progress_bar.setTextVisible(False)

        if summary.level >= MAX_LEVEL:

            progress_bar.setValue(100)
            progress_text = "Maximum level reached"

        else:

            percentage = int(summary.progress * 100)

            progress_bar.setValue(percentage)
            progress_text = f"{percentage}% to next level"

        layout.addWidget(progress_bar)

        stats = QHBoxLayout()

        hours = QLabel(
            f"{summary.total_hours:,.1f} logged hours"
        )

        progress = QLabel(progress_text)

        stats.addWidget(hours)
        stats.addStretch()
        stats.addWidget(progress)

        layout.addLayout(stats)

        actions = QHBoxLayout()

        details_button = QPushButton("Details")
        practice_button = QPushButton("Log Practice")

        practice_button.setEnabled(not skill.is_archived)

        details_button.clicked.connect(
            lambda checked=False, sid=skill_id:
                self.skill_details_requested.emit(sid)
        )

        practice_button.clicked.connect(
            lambda checked=False, sid=skill_id:
                self.practice_requested.emit(sid)
        )

        actions.addStretch()
        actions.addWidget(details_button)
        actions.addWidget(practice_button)

        layout.addLayout(actions)

        return card