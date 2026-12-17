"""Handles database operations for PracticeSession objects."""

import sqlite3

from dataclasses import replace
from datetime import date

from models.practice_session import PracticeSession


class PracticeSessionRepository:

    def __init__(
        self,
        connection: sqlite3.Connection
    ) -> None:

        self.connection = connection

    @staticmethod
    def _row_to_session(row: sqlite3.Row) -> PracticeSession:

        return PracticeSession(
            session_id=row["session_id"],
            skill_id=row["skill_id"],
            duration_minutes=row["duration_minutes"],
            practice_date=date.fromisoformat(
                row["practice_date"]
            ),
            notes=row["notes"]
        )

    def create(self, session: PracticeSession) -> PracticeSession:

        if session.session_id is not None:
            raise ValueError("Session already has an ID.")

        cursor = self.connection.execute(
            """
            INSERT INTO practice_sessions (
                skill_id,
                duration_minutes,
                practice_date,
                notes
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                session.skill_id,
                session.duration_minutes,
                session.practice_date.isoformat(),
                session.notes
            )
        )

        return replace(
            session,
            session_id=cursor.lastrowid
        )

    def get_by_id(
        self,
        session_id: int
    ) -> PracticeSession | None:

        row = self.connection.execute(
            """
            SELECT *
            FROM practice_sessions
            WHERE session_id = ?
            """,
            (session_id,)
        ).fetchone()

        if row is None:
            return None

        return self._row_to_session(row)

    def get_for_skill(
        self,
        skill_id: int
    ) -> list[PracticeSession]:

        rows = self.connection.execute(
            """
            SELECT *
            FROM practice_sessions
            WHERE skill_id = ?
            ORDER BY practice_date DESC, session_id DESC
            """,
            (skill_id,)
        ).fetchall()

        return [
            self._row_to_session(row)
            for row in rows
        ]

    def get_total_minutes(self, skill_id: int) -> int:

        row = self.connection.execute(
            """
            SELECT COALESCE(
                SUM(duration_minutes), 0
            ) AS total_minutes
            FROM practice_sessions
            WHERE skill_id = ?
            """,
            (skill_id,)
        ).fetchone()

        return row["total_minutes"]

    def update(self, session: PracticeSession) -> bool:

        if session.session_id is None:
            raise ValueError("Session must have an ID.")

        cursor = self.connection.execute(
            """
            UPDATE practice_sessions
            SET skill_id = ?,
                duration_minutes = ?,
                practice_date = ?,
                notes = ?
            WHERE session_id = ?
            """,
            (
                session.skill_id,
                session.duration_minutes,
                session.practice_date.isoformat(),
                session.notes,
                session.session_id
            )
        )

        return cursor.rowcount > 0

    def delete(self, session_id: int) -> bool:

        cursor = self.connection.execute(
            """
            DELETE FROM practice_sessions
            WHERE session_id = ?
            """,
            (session_id,)
        )

        return cursor.rowcount > 0