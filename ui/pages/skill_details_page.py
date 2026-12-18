"""Displays and manages an individual skill and its practice history."""

import sqlite3

from PySide6.QtCore import Qt, Signal

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QProgressBar,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QDialog,
    QMessageBox,
    QHBoxLayout,
    QVBoxLayout
)

from config import MAX_LEVEL

from models.practice_session import PracticeSession

from services.skill_service import SkillService, SkillSummary

from ui.dialogs.skill_dialog import SkillDialog
from ui.dialogs.practice_dialog import PracticeDialog


class SkillDetailsPage(QWidget):

    back_requested = Signal()

    def __init__(self, skill_service: SkillService) -> None:

        super().__init__()

        self.skill_service = skill_service

        self.summary: SkillSummary | None = None
        self.sessions: list[PracticeSession] = []

        self._build_ui()

    def _build_ui(self) -> None:

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(12)

        # Navigation and skill editing

        navigation = QHBoxLayout()

        back_button = QPushButton("Back to Skills")
        back_button.clicked.connect(
            lambda: self.back_requested.emit()
        )

        self.edit_skill_button = QPushButton("Edit Skill")
        self.edit_skill_button.clicked.connect(
            self._edit_skill
        )

        navigation.addWidget(back_button)
        navigation.addStretch()
        navigation.addWidget(self.edit_skill_button)

        layout.addLayout(navigation)

        # Skill information

        self.title_label = QLabel()
        self.title_label.setObjectName("pageTitle")
        self.title_label.setTextFormat(Qt.TextFormat.PlainText)
        self.title_label.setWordWrap(True)

        self.description_label = QLabel()
        self.description_label.setTextFormat(
            Qt.TextFormat.PlainText
        )
        self.description_label.setWordWrap(True)

        self.status_label = QLabel()

        layout.addWidget(self.title_label)
        layout.addWidget(self.description_label)
        layout.addWidget(self.status_label)

        # Progression statistics

        stats = QHBoxLayout()

        self.level_label = QLabel()
        self.hours_label = QLabel()
        self.xp_label = QLabel()

        stats.addWidget(self.level_label, 1)
        stats.addWidget(self.hours_label, 1)
        stats.addWidget(self.xp_label, 1)

        layout.addLayout(stats)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setTextVisible(False)

        self.progress_label = QLabel()

        layout.addWidget(self.progress_bar)
        layout.addWidget(self.progress_label)

        # Attribute assignments

        attribute_heading = QLabel("Attribute Assignments")
        attribute_heading.setObjectName("sectionTitle")

        self.attributes_label = QLabel()
        self.attributes_label.setWordWrap(True)

        layout.addWidget(attribute_heading)
        layout.addWidget(self.attributes_label)

        # Practice history header

        history_header = QHBoxLayout()

        history_heading = QLabel("Practice History")
        history_heading.setObjectName("sectionTitle")

        self.practice_button = QPushButton("Log Practice")
        self.practice_button.clicked.connect(
            self._log_practice
        )

        history_header.addWidget(history_heading)
        history_header.addStretch()
        history_header.addWidget(self.practice_button)

        layout.addLayout(history_header)

        # Practice history table

        self.history_table = QTableWidget()

        self.history_table.setColumnCount(3)

        self.history_table.setHorizontalHeaderLabels(
            ["Date", "Duration", "Notes"]
        )

        self.history_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.history_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.history_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self.history_table.setSortingEnabled(False)
        self.history_table.setAlternatingRowColors(True)
        self.history_table.setWordWrap(False)

        self.history_table.verticalHeader().setVisible(False)

        header = self.history_table.horizontalHeader()

        header.setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            2, QHeaderView.ResizeMode.Stretch
        )

        layout.addWidget(self.history_table, 1)

        self.history_status = QLabel()

        layout.addWidget(self.history_status)

        # Practice history actions

        session_actions = QHBoxLayout()

        self.edit_session_button = QPushButton("Edit Session")
        self.delete_session_button = QPushButton("Delete Session")

        self.edit_session_button.setEnabled(False)
        self.delete_session_button.setEnabled(False)

        self.edit_session_button.clicked.connect(
            self._edit_session
        )

        self.delete_session_button.clicked.connect(
            self._delete_session
        )

        self.history_table.itemSelectionChanged.connect(
            self._update_session_actions
        )

        session_actions.addStretch()
        session_actions.addWidget(self.edit_session_button)
        session_actions.addWidget(self.delete_session_button)

        layout.addLayout(session_actions)

        # Archive and deletion controls

        skill_actions = QHBoxLayout()

        self.archive_button = QPushButton("Archive Skill")
        self.archive_button.clicked.connect(
            self._toggle_archive
        )

        delete_button = QPushButton("Delete Skill")
        delete_button.setObjectName("dangerButton")
        delete_button.clicked.connect(
            self._delete_skill
        )

        skill_actions.addWidget(self.archive_button)
        skill_actions.addStretch()
        skill_actions.addWidget(delete_button)

        layout.addLayout(skill_actions)

    def load_skill(self, skill_id: int) -> bool:

        try:

            summary = self.skill_service.get_skill(skill_id)

            if summary is None:
                raise ValueError("The skill could not be found.")

            sessions = self.skill_service.get_practice_history(
                skill_id
            )

        except (ValueError, sqlite3.Error) as error:

            self._show_error(error)

            return False

        self.summary = summary
        self.sessions = sessions

        self._populate_skill()
        self._populate_history()

        return True

    def refresh(self) -> None:

        if self.summary is None:
            return

        skill_id = self.summary.skill.skill_id

        if not self.load_skill(skill_id):
            self.back_requested.emit()

    def _populate_skill(self) -> None:

        summary = self.summary
        skill = summary.skill

        self.title_label.setText(skill.name)

        self.description_label.setText(
            skill.description or "No description provided."
        )

        self.status_label.setText(
            "Status: Archived"
            if skill.is_archived
            else "Status: Active"
        )

        self.level_label.setText(
            f"Level\n{summary.level:.2f}"
        )

        self.hours_label.setText(
            f"Practice Hours\n{summary.total_hours:,.1f}"
        )

        self.xp_label.setText(
            f"Earned XP\n{summary.earned_xp:,}"
        )

        if summary.level >= MAX_LEVEL:

            self.progress_bar.setValue(100)

            self.progress_label.setText(
                "Maximum level reached"
            )

        else:

            percentage = int(summary.progress * 100)

            self.progress_bar.setValue(percentage)

            self.progress_label.setText(
                f"{percentage}% to next level"
            )

        attributes = "\n".join(
            f"{weight.attribute_type.value.title()}: "
            f"{weight.weight:.2%}"
            for weight in summary.attribute_weights
        )

        self.attributes_label.setText(attributes)

        self.archive_button.setText(
            "Restore Skill"
            if skill.is_archived
            else "Archive Skill"
        )

        self.practice_button.setEnabled(
            not skill.is_archived
        )

    def _populate_history(self) -> None:

        self.history_table.clearSelection()
        self.history_table.setRowCount(0)

        self.history_table.setRowCount(
            len(self.sessions)
        )

        for row, session in enumerate(self.sessions):

            hours, minutes = divmod(
                session.duration_minutes,
                60
            )

            values = (
                session.practice_date.strftime("%b %d, %Y"),
                f"{hours}h {minutes}m",
                session.notes
            )

            for column, value in enumerate(values):

                item = QTableWidgetItem(value)

                self.history_table.setItem(
                    row,
                    column,
                    item
                )

        self.history_status.setText(
            f"Practice sessions: {len(self.sessions)}"
            if self.sessions
            else "No practice sessions recorded."
        )

        self._update_session_actions()

    def _selected_session(self) -> PracticeSession | None:

        selected_rows = (
            self.history_table.selectionModel().selectedRows()
        )

        if not selected_rows:
            return None

        row = selected_rows[0].row()

        if 0 <= row < len(self.sessions):
            return self.sessions[row]

        return None

    def _update_session_actions(self) -> None:

        has_selection = self._selected_session() is not None

        self.edit_session_button.setEnabled(has_selection)
        self.delete_session_button.setEnabled(has_selection)

    def _edit_skill(self) -> None:

        if self.summary is None:
            return

        dialog = SkillDialog(
            skill_service=self.skill_service,
            summary=self.summary,
            parent=self
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.refresh()

    def _log_practice(self) -> None:

        if self.summary is None:
            return

        dialog = PracticeDialog(
            skill_service=self.skill_service,
            skill=self.summary.skill,
            parent=self
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.refresh()

    def _edit_session(self) -> None:

        if self.summary is None:
            return

        session = self._selected_session()

        if session is None:
            return

        dialog = PracticeDialog(
            skill_service=self.skill_service,
            skill=self.summary.skill,
            session=session,
            parent=self
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.refresh()

    def _delete_session(self) -> None:

        session = self._selected_session()

        if session is None:
            return

        if not self._confirm(
            "Delete Practice Session",
            "Permanently delete this practice session?\n\n"
            "Skill and attribute progression will be recalculated."
        ):
            return

        try:

            if not self.skill_service.delete_practice(
                session.session_id
            ):
                raise ValueError(
                    "The practice session could not be found."
                )

        except (ValueError, sqlite3.Error) as error:

            self._show_error(error)

            return

        self.refresh()

    def _toggle_archive(self) -> None:

        if self.summary is None:
            return

        skill = self.summary.skill

        try:

            if skill.is_archived:

                success = self.skill_service.restore_skill(
                    skill.skill_id
                )

            else:

                success = self.skill_service.archive_skill(
                    skill.skill_id
                )

            if not success:
                raise ValueError("The skill could not be found.")

        except (ValueError, sqlite3.Error) as error:

            self._show_error(error)

            return

        self.refresh()

    def _delete_skill(self) -> None:

        if self.summary is None:
            return

        skill = self.summary.skill

        if not self._confirm(
            "Delete Skill",
            f"Permanently delete {skill.name}?\n\n"
            "All associated practice history and attribute "
            "contributions will be removed.\n\n"
            "This action cannot be undone."
        ):
            return

        try:

            if not self.skill_service.delete_skill(
                skill.skill_id
            ):
                raise ValueError("The skill could not be found.")

        except (ValueError, sqlite3.Error) as error:

            self._show_error(error)

            return

        self.summary = None
        self.sessions = []

        self.back_requested.emit()

    def _confirm(self, title: str, message: str) -> bool:

        dialog = QMessageBox(self)

        dialog.setIcon(QMessageBox.Icon.Warning)
        dialog.setWindowTitle(title)
        dialog.setTextFormat(Qt.TextFormat.PlainText)
        dialog.setText(message)

        dialog.setStandardButtons(
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No
        )

        dialog.setDefaultButton(
            QMessageBox.StandardButton.No
        )

        return (
            dialog.exec() == QMessageBox.StandardButton.Yes
        )

    def _show_error(self, error: Exception) -> None:

        QMessageBox.warning(
            self,
            "Skill Management Error",
            str(error)
        )