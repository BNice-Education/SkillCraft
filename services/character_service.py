"""Calculates overall character statistics and attributes."""

from dataclasses import dataclass

from models.attribute import Attribute, AttributeType
from models.attribute_weight import AttributeWeight

from services.skill_service import SkillService, SkillSummary
from services.progression_service import ProgressionService


@dataclass(frozen=True)
class CharacterSummary:

    attributes: tuple[Attribute, ...]
    attribute_xp: dict[AttributeType, float]
    total_minutes: int
    total_earned_xp: int
    skill_count: int
    highest_skill: SkillSummary | None

    @property
    def total_hours(self) -> float:
        return self.total_minutes / 60


class CharacterService:

    def __init__(self, skill_service: SkillService) -> None:

        self.skill_service = skill_service
        self.progression = ProgressionService()

    def get_character_summary(self) -> CharacterSummary:

        skills = self.skill_service.get_skills()

        skill_xp_by_id: dict[int, int] = {}
        weights: list[AttributeWeight] = []

        for summary in skills:

            skill_id = summary.skill.skill_id

            if skill_id is None:
                raise ValueError("Skill must have an ID.")

            skill_xp_by_id[skill_id] = summary.effective_xp

            weights.extend(summary.attribute_weights)

        attribute_xp = self.progression.calculate_attribute_xp(
            skill_xp_by_id,
            weights
        )

        attributes = tuple(
            Attribute(
                attribute_type=attribute_type,
                level=self.progression.attribute_level(xp)
            )
            for attribute_type, xp in attribute_xp.items()
        )

        highest_skill = max(
            skills,
            key=lambda summary: summary.level,
            default=None
        )

        return CharacterSummary(
            attributes=attributes,
            attribute_xp=attribute_xp,
            total_minutes=sum(
                summary.total_minutes for summary in skills
            ),
            total_earned_xp=sum(
                summary.earned_xp for summary in skills
            ),
            skill_count=len(skills),
            highest_skill=highest_skill
        )