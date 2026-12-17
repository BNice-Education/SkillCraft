"""Calculates skill and attribute progression for SkillCraft."""

from collections.abc import Mapping, Sequence
from math import ceil, fsum

import config

from models.skill import Skill
from models.attribute import Attribute, AttributeType
from models.attribute_weight import (
    AttributeWeight,
    validate_attribute_weights
)


class ProgressionService:

    def skill_xp_for_level(self, level: int) -> int:
        if type(level) is not int:
            raise TypeError("Level must be an integer.")

        if not config.MIN_LEVEL <= level <= config.MAX_LEVEL:
            raise ValueError("Level is outside the permitted range.")

        ratio = (
            (level - config.MIN_LEVEL)
            / (config.MAX_LEVEL - config.MIN_LEVEL)
        )

        return ceil(
            config.MAX_SKILL_XP
            * ratio ** config.SKILL_CURVE_EXPONENT
        )

    def attribute_xp_for_level(self, level: int) -> float:
        return (
            self.skill_xp_for_level(level)
            * config.ATTRIBUTE_XP_MULTIPLIER
        )

    def earned_xp(self, total_minutes: int) -> int:
        if type(total_minutes) is not int:
            raise TypeError("Practice minutes must be an integer.")

        if total_minutes < 0:
            raise ValueError("Practice minutes cannot be negative.")

        return total_minutes * config.XP_PER_MINUTE

    def effective_skill_xp(
        self,
        skill: Skill,
        total_minutes: int
    ) -> int:
        if not isinstance(skill, Skill):
            raise TypeError("Expected a Skill object.")

        starting_xp = self.skill_xp_for_level(
            skill.starting_level
        )

        if skill.starting_level > config.MAX_STARTING_LEVEL:
            raise ValueError(
                "Starting level exceeds the permitted maximum."
            )

        earned_xp = self.earned_xp(total_minutes)

        return min(
            starting_xp + earned_xp,
            config.MAX_SKILL_XP
        )

    def _validate_xp(self, xp: int | float) -> None:
        if type(xp) not in (int, float):
            raise TypeError("XP must be numeric.")

        if not 0 <= xp < float("inf"):
            raise ValueError("XP must be finite and nonnegative.")

    def _level_from_xp(
        self,
        xp: int | float,
        thresholds: Sequence[int | float]
    ) -> float:
        self._validate_xp(xp)

        for index in range(len(thresholds) - 1):
            lower = thresholds[index]
            upper = thresholds[index + 1]

            if xp < upper:
                fraction = (xp - lower) / (upper - lower)

                return config.MIN_LEVEL + index + fraction

        return float(config.MAX_LEVEL)

    def skill_level(self, xp: int | float) -> float:
        thresholds = [
            self.skill_xp_for_level(level)
            for level in range(
                config.MIN_LEVEL,
                config.MAX_LEVEL + 1
            )
        ]

        return self._level_from_xp(xp, thresholds)

    def attribute_level(self, xp: int | float) -> float:
        thresholds = [
            self.attribute_xp_for_level(level)
            for level in range(
                config.MIN_LEVEL,
                config.MAX_LEVEL + 1
            )
        ]

        return self._level_from_xp(xp, thresholds)

    def skill_progress(self, xp: int | float) -> float:
        level = self.skill_level(xp)

        if level >= config.MAX_LEVEL:
            return 1.0

        return level - int(level)

    def contribution_multiplier(self, rank: int) -> float:
        if type(rank) is not int:
            raise TypeError("Contribution rank must be an integer.")

        if rank < 1:
            raise ValueError("Contribution rank must be positive.")

        if rank <= config.FULL_CONTRIBUTION_COUNT:
            return 1.0

        exponent = rank - config.FULL_CONTRIBUTION_COUNT - 1

        return (
            config.INITIAL_DECAY_MULTIPLIER
            * config.CONTRIBUTION_DECAY_RATE ** exponent
        )

    def calculate_attribute_xp(
        self,
        skill_xp_by_id: Mapping[int, int | float],
        weights: Sequence[AttributeWeight]
    ) -> dict[AttributeType, float]:

        grouped_weights: dict[int, list[AttributeWeight]] = {}

        for skill_id, xp in skill_xp_by_id.items():
            if type(skill_id) is not int:
                raise TypeError("Skill ID must be an integer.")

            if skill_id < 1:
                raise ValueError("Skill ID must be positive.")

            self._validate_xp(xp)

            grouped_weights[skill_id] = []

        for weight in weights:
            if not isinstance(weight, AttributeWeight):
                raise TypeError("Expected an AttributeWeight object.")

            if weight.skill_id not in grouped_weights:
                raise ValueError(
                    "Attribute weight references an unknown skill."
                )

            grouped_weights[weight.skill_id].append(weight)

        contributions: dict[AttributeType, list[float]] = {
            attribute_type: []
            for attribute_type in AttributeType
        }

        for skill_id, skill_weights in grouped_weights.items():
            validate_attribute_weights(skill_weights)

            effective_xp = min(
                skill_xp_by_id[skill_id],
                config.MAX_SKILL_XP
            )

            for weight in skill_weights:
                contributions[weight.attribute_type].append(
                    effective_xp * weight.weight
                )

        attribute_xp: dict[AttributeType, float] = {}

        for attribute_type, values in contributions.items():
            ranked = sorted(values, reverse=True)

            attribute_xp[attribute_type] = fsum(
                value * self.contribution_multiplier(rank)
                for rank, value in enumerate(ranked, start=1)
            )

        return attribute_xp

    def calculate_attributes(
        self,
        skill_xp_by_id: Mapping[int, int | float],
        weights: Sequence[AttributeWeight]
    ) -> list[Attribute]:

        attribute_xp = self.calculate_attribute_xp(
            skill_xp_by_id,
            weights
        )

        return [
            Attribute(
                attribute_type,
                self.attribute_level(xp)
            )
            for attribute_type, xp in attribute_xp.items()
        ]