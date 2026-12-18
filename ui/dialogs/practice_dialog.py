"""Provides a dialog for creating and editing practice sessions."""

import sqlite3

from dataclasses import replace
from datetime import date

from PySide6.QtCore import Qt, QDate

from PySide6.QtWidgets import (
    QDialog,
    QLabel,
    QDateEdit,
    QSpinBox,
    QPlainTextEdit,
    QDialogButtonBox,
    QMessageBox,
    QFormLayout,
    QHBoxLayout,
    QVBoxLayout
)

from models.skill import Skill
from models.practice_session import PracticeSession

from services.skill_service import SkillService
from services.progression_service import ProgressionService


class PracticeDialog(QDialog):

    def __init__(
        self,
        skill_service: SkillService,
        skill: Skill,
        session: PracticeSession | None = None,
        parent=None
    ) -> None:

        super().__init__(parent)

        if skill.skill_id is None:
            raise ValueError("Skill must have an ID.")

        if session is not None:

            if session.skill_id != skill.skill_id:
                raise ValueError(
                    "Practice session belongs to another skill."
                )

        self.skill_service = skill_service
        self.progression = ProgressionService()

        self.skill = skill
        self.session = session

        self.setWindowTitle(
            "Log Practice"
            if session is None
            else "Edit Practice"
        )

        self.setMinimumWidth(420)

        self._build_ui()

        if self.session is not None:
            self._populate_fields()

        self._refresh_validation()

    def _build_ui(self) -> None:

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        heading = QLabel(self.skill.name)
        heading.setObjectName("sectionTitle")
        heading.setTextFormat(Qt.TextFormat.PlainText)
        heading.setWordWrap(True)

        layout.addWidget(heading)

        form = QFormLayout()

        self.date_input = QDateEdit()

        self.date_input.setCalendarPopup(True)
        self.date_input.setDisplayFormat("MMM d, yyyy")
        self.date_input.setDate(QDate.currentDate())

        form.addRow("Practice date:", self.date_input)

        duration_layout = QHBoxLayout()

        self.hours_input = QSpinBox()
        self.hours_input.setRange(0, 9999)
        self.hours_input.setSuffix(" h")

        self.minutes_input = QSpinBox()
        self.minutes_input.setRange(0, 59)
        self.minutes_input.setSuffix(" min")
        self.minutes_input.setValue(30)

        duration_layout.addWidget(self.hours_input)
        duration_layout.addWidget(self.minutes_input)

        form.addRow("Duration:", duration_layout)

        self.notes_input = QPlainTextEdit()

        self.notes_input.setPlaceholderText(
            "What did you practice?"
        )

        self.notes_input.setMaximumHeight(120)

        form.addRow("Notes:", self.notes_input)

        layout.addLayout(form)

        self.duration_label = QLabel()
        self.xp_label = QLabel()

        self.xp_label.setObjectName("xpPreview")

        self.validation_label = QLabel()
        self.validation_label.setWordWrap(True)

        layout.addWidget(self.duration_label)
        layout.addWidget(self.xp_label)
        layout.addWidget(self.validation_label)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        self.save_button = buttons.button(
            QDialogButtonBox.StandardButton.Save
        )

        self.save_button.setText(
            "Log Practice"
            if self.session is None
            else "Save Changes"
        )

        buttons.accepted.connect(self._save)
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

        self.hours_input.valueChanged.connect(
            self._refresh_validation
        )

        self.minutes_input.valueChanged.connect(
            self._refresh_validation
        )

    def _populate_fields(self) -> None:

        practice_date = self.session.practice_date

        self.date_input.setDate(
            QDate(
                practice_date.year,
                practice_date.month,
                practice_date.day
            )
        )

        hours, minutes = divmod(
            self.session.duration_minutes,
            60
        )

        self.hours_input.setMaximum(
            max(self.hours_input.maximum(), hours)
        )

        self.hours_input.setValue(hours)
        self.minutes_input.setValue(minutes)

        self.notes_input.setPlainText(
            self.session.notes
        )

    def _get_total_minutes(self) -> int:

        return (
            self.hours_input.value() * 60
            + self.minutes_input.value()
        )

    def _get_practice_date(self) -> date:

        selected_date = self.date_input.date()

        return date(
            selected_date.year(),
            selected_date.month(),
            selected_date.day()
        )

    def _refresh_validation(self) -> None:

        total_minutes = self._get_total_minutes()

        xp = (
            self.progression.earned_xp(total_minutes)
            if total_minutes > 0
            else 0
        )

        self.duration_label.setText(
            f"Total duration: {total_minutes:,} minutes"
        )

        self.xp_label.setText(
            f"Session XP: {xp:,}"
        )

        if total_minutes <= 0:

            error = "Practice duration must be greater than zero."

        elif self.session is None and self.skill.is_archived:

            error = "Restore this skill before logging practice."

        else:

            error = ""

        self.validation_label.setText(error)

        self.save_button.setEnabled(not error)

    def _save(self) -> None:

        self._refresh_validation()

        if not self.save_button.isEnabled():
            return

        duration = self._get_total_minutes()
        practice_date = self._get_practice_date()
        notes = self.notes_input.toPlainText().strip()

        try:

            if self.session is None:

                session = PracticeSession(
                    skill_id=self.skill.skill_id,
                    duration_minutes=duration,
                    practice_date=practice_date,
                    notes=notes
                )

                self.skill_service.log_practice(session)

            else:

                session = replace(
                    self.session,
                    duration_minutes=duration,
                    practice_date=practice_date,
                    notes=notes
                )

                if not self.skill_service.update_practice(
                    session
                ):

                    raise ValueError(
                        "The practice session could not be found."
                    )

        except (ValueError, sqlite3.Error) as error:

            QMessageBox.warning(
                self,
                "Unable to Save Practice",
                str(error)
            )

            return

        self.accept()