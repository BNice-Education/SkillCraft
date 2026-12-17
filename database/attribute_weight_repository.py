"""Handles database operations for skill attribute weights."""

import sqlite3

from collections.abc import Sequence

from models.attribute import AttributeType
from models.attribute_weight import (
    AttributeWeight,
    validate_attribute_weights
)


class AttributeWeightRepository:

    def __init__(
        self,
        connection: sqlite3.Connection
    ) -> None:

        self.connection = connection

    @staticmethod
    def _row_to_weight(row: sqlite3.Row) -> AttributeWeight:

        return AttributeWeight(
            skill_id=row["skill_id"],
            attribute_type=AttributeType(row["attribute_type"]),
            weight=row["weight"]
        )

    def get_for_skill(
        self,
        skill_id: int
    ) -> list[AttributeWeight]:

        rows = self.connection.execute(
            """
            SELECT *
            FROM attribute_weights
            WHERE skill_id = ?
            ORDER BY weight DESC, attribute_type
            """,
            (skill_id,)
        ).fetchall()

        return [
            self._row_to_weight(row)
            for row in rows
        ]

    def save_weights(
        self,
        skill_id: int,
        weights: Sequence[AttributeWeight]
    ) -> None:

        validate_attribute_weights(weights)

        if weights[0].skill_id != skill_id:
            raise ValueError(
                "Attribute weights must belong to the specified skill."
            )

        self.connection.execute(
            """
            DELETE FROM attribute_weights
            WHERE skill_id = ?
            """,
            (skill_id,)
        )

        self.connection.executemany(
            """
            INSERT INTO attribute_weights (
                skill_id,
                attribute_type,
                weight
            )
            VALUES (?, ?, ?)
            """,
            [
                (
                    weight.skill_id,
                    weight.attribute_type.value,
                    weight.weight
                )
                for weight in weights
            ]
        )