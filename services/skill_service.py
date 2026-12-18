"""Coordinates skill management and practice logging."""

from collections.abc import Mapping
from dataclasses import dataclass, replace

from database.database_manager import DatabaseManager
from database.skill_repository import SkillRepository
from database.practice_session_repository import (
    PracticeSessionRepository
)
from database.attribute_weight_repository import (
    AttributeWeightRepository
)

from models.skill import Skill
from models.practice_session import PracticeSession
from models.attribute import AttributeType
from models.attribute_weight import AttributeWeight

from services.progression_service import ProgressionService


@dataclass(frozen=True)
class SkillSummary:

    skill: Skill
    total_minutes: int
    earned_xp: int
    effective_xp: int
    level: float
    progress: float
    attribute_weights: tuple[AttributeWeight, ...]

    @property
    def total_hours(self) -> float:
        return self.total_minutes / 60


class SkillService:

    def __init__(self, database: DatabaseManager) -> None:

        self.database = database
        self.progression = ProgressionService()

    def _validate_skill(self, skill: Skill) -> Skill:

        skill = replace(skill)

        self.progression.effective_skill_xp(skill, 0)

        return skill

    @staticmethod
    def _build_weights(
        skill_id: int,
        allocations: Mapping[AttributeType, float]
    ) -> list[AttributeWeight]:

        return [
            AttributeWeight(
                skill_id=skill_id,
                attribute_type=attribute_type,
                weight=weight
            )
            for attribute_type, weight in allocations.items()
        ]

    def _build_summary(
        self,
        skill: Skill,
        sessions: PracticeSessionRepository,
        weights: AttributeWeightRepository
    ) -> SkillSummary:

        if skill.skill_id is None:
            raise ValueError("Skill must have an ID.")

        total_minutes = sessions.get_total_minutes(
            skill.skill_id
        )

        earned_xp = self.progression.earned_xp(
            total_minutes
        )

        effective_xp = self.progression.effective_skill_xp(
            skill,
            total_minutes
        )

        return SkillSummary(
            skill=skill,
            total_minutes=total_minutes,
            earned_xp=earned_xp,
            effective_xp=effective_xp,
            level=self.progression.skill_level(effective_xp),
            progress=self.progression.skill_progress(effective_xp),
            attribute_weights=tuple(
                weights.get_for_skill(skill.skill_id)
            )
        )

    def create_skill(
        self,
        skill: Skill,
        allocations: Mapping[AttributeType, float]
    ) -> Skill:

        skill = self._validate_skill(skill)

        with self.database.connect() as connection:

            skills = SkillRepository(connection)
            weights = AttributeWeightRepository(connection)

            saved_skill = skills.create(skill)

            attribute_weights = self._build_weights(
                saved_skill.skill_id,
                allocations
            )

            weights.save_weights(
                saved_skill.skill_id,
                attribute_weights
            )

            return saved_skill

    def get_skill(self, skill_id: int) -> SkillSummary | None:

        with self.database.connect() as connection:

            skills = SkillRepository(connection)
            sessions = PracticeSessionRepository(connection)
            weights = AttributeWeightRepository(connection)

            skill = skills.get_by_id(skill_id)

            if skill is None:
                return None

            return self._build_summary(
                skill,
                sessions,
                weights
            )

    def get_skills(
        self,
        include_archived: bool = True
    ) -> list[SkillSummary]:

        with self.database.connect() as connection:

            skills = SkillRepository(connection)
            sessions = PracticeSessionRepository(connection)
            weights = AttributeWeightRepository(connection)

            return [
                self._build_summary(skill, sessions, weights)
                for skill in skills.get_all()
                if include_archived or not skill.is_archived
            ]

    def update_skill(
        self,
        skill: Skill,
        allocations: Mapping[AttributeType, float]
    ) -> bool:

        skill = self._validate_skill(skill)

        with self.database.connect() as connection:

            skills = SkillRepository(connection)
            weights = AttributeWeightRepository(connection)

            if not skills.update(skill):
                return False

            attribute_weights = self._build_weights(
                skill.skill_id,
                allocations
            )

            weights.save_weights(
                skill.skill_id,
                attribute_weights
            )

            return True

    def delete_skill(self, skill_id: int) -> bool:

        with self.database.connect() as connection:

            skills = SkillRepository(connection)

            return skills.delete(skill_id)

    def archive_skill(self, skill_id: int) -> bool:

        with self.database.connect() as connection:

            skills = SkillRepository(connection)

            return skills.set_archived(skill_id, True)

    def restore_skill(self, skill_id: int) -> bool:

        with self.database.connect() as connection:

            skills = SkillRepository(connection)

            return skills.set_archived(skill_id, False)

    def log_practice(
        self,
        session: PracticeSession
    ) -> PracticeSession:

        with self.database.connect() as connection:

            skills = SkillRepository(connection)
            sessions = PracticeSessionRepository(connection)

            skill = skills.get_by_id(session.skill_id)

            if skill is None:
                raise ValueError("Skill does not exist.")

            if skill.is_archived:
                raise ValueError(
                    "Restore this skill before logging practice."
                )

            return sessions.create(session)

    def get_practice_history(
        self,
        skill_id: int
    ) -> list[PracticeSession]:

        with self.database.connect() as connection:

            sessions = PracticeSessionRepository(connection)

            return sessions.get_for_skill(skill_id)

    def update_practice(
        self,
        session: PracticeSession
    ) -> bool:

        with self.database.connect() as connection:

            sessions = PracticeSessionRepository(connection)

            return sessions.update(session)

    def delete_practice(self, session_id: int) -> bool:

        with self.database.connect() as connection:

            sessions = PracticeSessionRepository(connection)

            return sessions.delete(session_id)