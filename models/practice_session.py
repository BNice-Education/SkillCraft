from dataclasses import dataclass, field
from datetime import date


@dataclass(frozen=True)
class PracticeSession:
    skill_id: int
    duration_minutes: int
    practice_date: date = field(default_factory=date.today)
    notes: str = ""
    session_id: int | None = None

    def __post_init__(self) -> None:
        if type(self.skill_id) is not int:
            raise TypeError("Skill ID must be an integer.")

        if self.skill_id < 1:
            raise ValueError("Skill ID must be positive.")

        if type(self.duration_minutes) is not int:
            raise TypeError("Practice duration must be an integer.")

        if self.duration_minutes < 1:
            raise ValueError("Practice duration must be at least one minute.")

        if type(self.practice_date) is not date:
            raise TypeError("Practice date must be a date object.")

        if not isinstance(self.notes, str):
            raise TypeError("Notes must be a string.")

        if self.session_id is not None:
            if type(self.session_id) is not int:
                raise TypeError("Session ID must be an integer.")

            if self.session_id < 1:
                raise ValueError("Session ID must be positive.")

    @property
    def duration_hours(self) -> float:
        return self.duration_minutes / 60