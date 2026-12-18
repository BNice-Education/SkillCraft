"""Provides the main application window and page navigation."""

from PySide6.QtCore import Qt

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QFrame,
    QLabel,
    QPushButton,
    QButtonGroup,
    QStackedWidget,
    QHBoxLayout,
    QVBoxLayout,
    QDialog,
    QMessageBox
)

from services.skill_service import SkillService
from services.character_service import CharacterService
from ui.pages.dashboard_page import DashboardPage
from ui.pages.skills_page import SkillsPage
from ui.pages.skill_details_page import SkillDetailsPage
from ui.dialogs.skill_dialog import SkillDialog
from ui.dialogs.practice_dialog import PracticeDialog
import sqlite3



class MainWindow(QMainWindow):

    def __init__(
        self,
        skill_service: SkillService,
        character_service: CharacterService
    ) -> None:

        super().__init__()

        self.skill_service = skill_service
        self.character_service = character_service

        self.setWindowTitle("SkillCraft")
        self.resize(1100, 700)
        self.setMinimumSize(800, 500)

        self._build_ui()

        self.show_dashboard()

    def _build_ui(self) -> None:

        central_widget = QWidget()

        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        sidebar = self._build_sidebar()

        self.pages = QStackedWidget()

        self.dashboard_page = DashboardPage(self.character_service)
        
        self.skills_page = SkillsPage(self.skill_service)

        self.skill_details_page = SkillDetailsPage(
            self.skill_service
        )

        self.skills_page.skill_details_requested.connect(
            self.show_skill_details
        )

        self.skill_details_page.back_requested.connect(
            self.show_skills
        )
        self.skills_page.add_skill_requested.connect(
            self.open_add_skill_dialog
        )
        self.skills_page.practice_requested.connect(
            self.open_practice_dialog
        )

        self.pages.addWidget(self.dashboard_page)
        self.pages.addWidget(self.skills_page)
        self.pages.addWidget(self.skill_details_page)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.pages, 1)

    def _build_sidebar(self) -> QFrame:

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(200)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        title = QLabel("SkillCraft")
        title.setObjectName("sidebarTitle")

        self.dashboard_button = QPushButton("Dashboard")
        self.skills_button = QPushButton("Skills")

        self.dashboard_button.setCheckable(True)
        self.skills_button.setCheckable(True)

        self.navigation_group = QButtonGroup(self)
        self.navigation_group.setExclusive(True)

        self.navigation_group.addButton(
            self.dashboard_button
        )

        self.navigation_group.addButton(
            self.skills_button
        )

        self.dashboard_button.clicked.connect(
            self.show_dashboard
        )

        self.skills_button.clicked.connect(
            self.show_skills
        )

        layout.addWidget(title)
        layout.addSpacing(20)

        layout.addWidget(self.dashboard_button)
        layout.addWidget(self.skills_button)

        layout.addStretch()

        version = QLabel("Version 1.0.0")
        version.setObjectName("sidebarVersion")

        layout.addWidget(version)

        return sidebar

    @staticmethod
    def _create_placeholder(
        title: str,
        description: str
    ) -> QWidget:

        page = QWidget()

        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        heading = QLabel(title)
        heading.setObjectName("pageTitle")
        heading.setAlignment(Qt.AlignmentFlag.AlignCenter)

        message = QLabel(description)
        message.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(heading)
        layout.addWidget(message)

        return page

    def show_dashboard(self) -> None:

        self.dashboard_page.refresh()

        self.pages.setCurrentWidget(
            self.dashboard_page
        )

        self.dashboard_button.setChecked(True)

    def show_skills(self) -> None:

        self.skills_page.refresh()

        self.pages.setCurrentWidget(self.skills_page)

        self.skills_button.setChecked(True)

    def open_add_skill_dialog(self) -> None:

        dialog = SkillDialog(
            skill_service=self.skill_service,
            parent=self
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:

            self.show_skills()

    def open_practice_dialog(self, skill_id: int) -> None:

        try:

            summary = self.skill_service.get_skill(skill_id)

            if summary is None:
                raise ValueError("The skill could not be found.")

            if summary.skill.is_archived:
                raise ValueError(
                    "Restore this skill before logging practice."
                )

        except (ValueError, sqlite3.Error) as error:

            QMessageBox.warning(
                self,
                "Unable to Log Practice",
                str(error)
            )

            return

        dialog = PracticeDialog(
            skill_service=self.skill_service,
            skill=summary.skill,
            parent=self
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:

            self.show_skills()

    def show_skill_details(self, skill_id: int) -> None:

        if self.skill_details_page.load_skill(skill_id):
            self.pages.setCurrentWidget(
                self.skill_details_page
            )

            self.skills_button.setChecked(True)