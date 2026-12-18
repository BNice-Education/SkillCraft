"""Handles database operations for Skill objects."""

import sqlite3

from dataclasses import replace
from models.skill import Skill


class SkillRepository:

    def __init__(
        self,
        connection: sqlite3.Connection
    ) -> None:

        self.connection = connection

    @staticmethod
    def _row_to_skill(row: sqlite3.Row) -> Skill:

        return Skill(
            skill_id=row["skill_id"],
            name=row["name"],
            description=row["description"],
            starting_level=row["starting_level"],
            is_archived=bool(row["is_archived"])
        )

    def create(self, skill: Skill) -> Skill:

        if skill.skill_id is not None:
            raise ValueError("Skill already has an ID.")

        cursor = self.connection.execute(
            """
            INSERT INTO skills (
                name,
                description,
                starting_level,
                is_archived
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                skill.name,
                skill.description,
                skill.starting_level,
                int(skill.is_archived)
            )
        )

        return replace(
            skill,
            skill_id=cursor.lastrowid
        )

    def get_by_id(self, skill_id: int) -> Skill | None:

        row = self.connection.execute(
            """
            SELECT *
            FROM skills
            WHERE skill_id = ?
            """,
            (skill_id,)
        ).fetchone()

        if row is None:
            return None

        return self._row_to_skill(row)

    def get_all(self) -> list[Skill]:

        rows = self.connection.execute(
            """
            SELECT *
            FROM skills
            ORDER BY name COLLATE NOCASE, skill_id
            """
        ).fetchall()

        return [
            self._row_to_skill(row)
            for row in rows
        ]

    def update(self, skill: Skill) -> bool:

        if skill.skill_id is None:
            raise ValueError("Skill must have an ID.")

        cursor = self.connection.execute(
            """
            UPDATE skills
            SET name = ?,
                description = ?,
                starting_level = ?
            WHERE skill_id = ?
            """,
            (
                skill.name,
                skill.description,
                skill.starting_level,
                skill.skill_id
            )
        )

        return cursor.rowcount > 0

    def delete(self, skill_id: int) -> bool:

        cursor = self.connection.execute(
            """
            DELETE FROM skills
            WHERE skill_id = ?
            """,
            (skill_id,)
        )

        return cursor.rowcount > 0

    def set_archived(
        self,
        skill_id: int,
        is_archived: bool
    ) -> bool:

        cursor = self.connection.execute(
            """
            UPDATE skills
            SET is_archived = ?
            WHERE skill_id = ?
            """,
            (
                int(is_archived),
                skill_id
            )
        )

        return cursor.rowcount > 0