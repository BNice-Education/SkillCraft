"""Manages SQLite connections and database initialization."""

import sqlite3

from pathlib import Path
from contextlib import contextmanager
from collections.abc import Iterator

from config import MIN_LEVEL, MAX_STARTING_LEVEL
from models.attribute import AttributeType


DEFAULT_DB_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "skillcraft.db"
)


class DatabaseManager:

    def __init__(
        self,
        db_path: str | Path = DEFAULT_DB_PATH
    ) -> None:

        self.db_path = Path(db_path)

        self.db_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:

        connection = sqlite3.connect(self.db_path)

        try:
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA foreign_keys = ON")

            with connection:
                yield connection

        finally:
            connection.close()

    def initialize_database(self) -> None:

        attribute_types = ", ".join(
            f"'{attribute.value}'"
            for attribute in AttributeType
        )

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
                        )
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