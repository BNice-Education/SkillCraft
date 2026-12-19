"""Entry point for the SkillCraft application."""

import sys
import sqlite3

from pathlib import Path

from PySide6.QtGui import QColor, QPalette

from PySide6.QtWidgets import QApplication, QMessageBox

from database.database_manager import DatabaseManager
from database.seed_data import seed_starter_skills

from services.skill_service import SkillService
from services.character_service import CharacterService

from ui.main_window import MainWindow


def configure_appearance(app: QApplication) -> None:

    app.setStyle("Fusion")

    palette = QPalette()

    colors = {
        QPalette.ColorRole.Window: "#111827",
        QPalette.ColorRole.WindowText: "#F1F5F9",
        QPalette.ColorRole.Base: "#182231",
        QPalette.ColorRole.AlternateBase: "#1E293B",
        QPalette.ColorRole.Text: "#F1F5F9",
        QPalette.ColorRole.Button: "#243244",
        QPalette.ColorRole.ButtonText: "#E2E8F0",
        QPalette.ColorRole.Highlight: "#0F766E",
        QPalette.ColorRole.HighlightedText: "#FFFFFF",
        QPalette.ColorRole.PlaceholderText: "#94A3B8",
        QPalette.ColorRole.ToolTipBase: "#243244",
        QPalette.ColorRole.ToolTipText: "#F1F5F9",
        QPalette.ColorRole.Light: "#475569",
        QPalette.ColorRole.Midlight: "#334155",
        QPalette.ColorRole.Mid: "#64748B",
        QPalette.ColorRole.Dark: "#111827",
        QPalette.ColorRole.Shadow: "#0B1220",
        QPalette.ColorRole.BrightText: "#F87171",
        QPalette.ColorRole.Link: "#2DD4BF"
    }

    for role, color in colors.items():

        palette.setColor(
            role,
            QColor(color)
        )

    disabled_roles = (
        QPalette.ColorRole.WindowText,
        QPalette.ColorRole.Text,
        QPalette.ColorRole.ButtonText
    )

    for role in disabled_roles:

        palette.setColor(
            QPalette.ColorGroup.Disabled,
            role,
            QColor("#64748B")
        )

    app.setPalette(palette)

    stylesheet_path = (
        Path(__file__).resolve().parent
        / "ui"
        / "styles.qss"
    )

    try:

        stylesheet = stylesheet_path.read_text(
            encoding="utf-8"
        )

        app.setStyleSheet(stylesheet)

    except (OSError, UnicodeError) as error:

        print(
            f"Unable to load stylesheet: {error}",
            file=sys.stderr
        )


def main() -> int:

    app = QApplication(sys.argv)

    app.setApplicationName("SkillCraft")
    app.setApplicationVersion("1.0.0")

    configure_appearance(app)

    try:

        database = DatabaseManager()
        database.initialize_database()

        seed_starter_skills(database)

    except (sqlite3.Error, OSError) as error:

        QMessageBox.critical(
            None,
            "Database Error",
            f"Unable to initialize the database:\n{error}"
        )

        return 1

    skill_service = SkillService(database)

    character_service = CharacterService(skill_service)

    window = MainWindow(
        skill_service,
        character_service
    )

    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())