"""Represents an individual skill"""

from dataclasses import dataclass
from config import MIN_LEVEL, MAX_STARTING_LEVEL


@dataclass
class Skill:
    name: str
    description: str = ""
    starting_level: int = MIN_LEVEL
    skill_id: int | None = None
    is_archived: bool = False

    def __post_init__(self) -> None:

        # Validate the skill's attributes
        if not isinstance(self.name, str):
            raise TypeError("Skill name must be a string.")
        
        self.name = self.name.strip()

        if not self.name:
            raise ValueError("Skill name must not be empty.")

        if not isinstance(self.description, str):
            raise TypeError("Skill description must be a string.")

        if type(self.starting_level) is not int:
            raise TypeError("Starting level must be an integer.")

        if not MIN_LEVEL <= self.starting_level <= MAX_STARTING_LEVEL:
            raise ValueError(
                f"Starting level must be between "
                f"{MIN_LEVEL} and {MAX_STARTING_LEVEL}.")

        if self.skill_id is not None:
            if type(self.skill_id) is not int:
                raise TypeError("Skill ID must be an integer.")
            if self.skill_id < 1:
                raise ValueError("Skill ID must be positive.")

        if not isinstance(self.is_archived, bool):
            raise TypeError("Archive status must be a boolean.")