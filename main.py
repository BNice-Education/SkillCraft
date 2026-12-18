"""Entry point for the SkillCraft application."""

import sys
import sqlite3

from PySide6.QtWidgets import QApplication, QMessageBox

from database.database_manager import DatabaseManager
from database.seed_data import seed_starter_skills

from services.skill_service import SkillService
from services.character_service import CharacterService

from ui.main_window import MainWindow


def main() -> int:

    app = QApplication(sys.argv)

    app.setApplicationName("SkillCraft")
    app.setApplicationVersion("1.0.0")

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