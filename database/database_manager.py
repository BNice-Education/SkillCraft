"""Manages SQLite connections and database initialization."""

import os
import sys
import sqlite3

from pathlib import Path
from contextlib import contextmanager
from collections.abc import Generator

from config import APP_NAME, MIN_LEVEL, MAX_STARTING_LEVEL
from models.attribute import AttributeType

def get_default_db_path() -> Path:

    if getattr(sys, "frozen", False):
        local_data = Path(os.environ.get("LOCALAPPDATA") or (Path.home() / "AppData" / "Local"))
        return local_data / APP_NAME / "skillcraft.db"

    return (Path(__file__).resolve().parent.parent / "data" / "skillcraft.db")

DEFAULT_DB_PATH = get_default_db_path()


class DatabaseManager:

    def __init__(self,db_path: str | Path = DEFAULT_DB_PATH) -> None:

        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def connect(self) -> Generator[sqlite3.Connection, None, None]:

        connection = sqlite3.connect(self.db_path)

        try:
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA foreign_keys = ON")

            with connection:
                yield connection

        finally:
            connection.close()

    def initialize_database(self) -> None:

        attribute_types = ", ".join(f"'{attribute.value}'"for attribute in AttributeType)

        with self.connect() as connection:

            connection.executescript(f"""
                BEGIN;

                CREATE TABLE IF NOT EXISTS skills (
                    skill_id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL
                        CHECK (length(trim(name)) > 0),
                    description TEXT NOT NULL DEFAULT '',
                    starting_level INTEGER NOT NULL
                        DEFAULT {MIN_LEVEL}
                        CHECK (
                            starting_level BETWEEN
                            {MIN_LEVEL} AND {MAX_STARTING_LEVEL}
                        ),
                    is_archived INTEGER NOT NULL DEFAULT 0
                        CHECK (is_archived IN (0, 1))
                );

                CREATE TABLE IF NOT EXISTS practice_sessions (
                    session_id INTEGER PRIMARY KEY,
                    skill_id INTEGER NOT NULL,
                    duration_minutes INTEGER NOT NULL
                        CHECK (duration_minutes > 0),
                    practice_date TEXT NOT NULL,
                    notes TEXT NOT NULL DEFAULT '',

                    FOREIGN KEY (skill_id)
                        REFERENCES skills(skill_id)
                        ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS attribute_weights (
                    skill_id INTEGER NOT NULL,
                    attribute_type TEXT NOT NULL
                        CHECK (attribute_type IN ({attribute_types})),
                    weight REAL NOT NULL
                        CHECK (weight > 0 AND weight <= 1),

                    PRIMARY KEY (skill_id, attribute_type),

                    FOREIGN KEY (skill_id)
                        REFERENCES skills(skill_id)
                        ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS
                    idx_practice_sessions_skill_id
                    ON practice_sessions(skill_id);

                CREATE TABLE IF NOT EXISTS app_metadata (
                    key TEXT PRIMARY KEY NOT NULL,
                    value TEXT NOT NULL
                );

                COMMIT;
            """)

            # Migrate existing databases to support archiving.

            connection.execute("BEGIN IMMEDIATE")

            columns = {
                row["name"]
                for row in connection.execute("PRAGMA table_info(skills)")
            }

            if "is_archived" not in columns:

                connection.execute("""
                    ALTER TABLE skills
                    ADD COLUMN is_archived INTEGER NOT NULL
                        DEFAULT 0
                        CHECK (is_archived IN (0, 1))
                """)