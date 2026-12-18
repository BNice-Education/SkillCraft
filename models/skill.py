from dataclasses import dataclass

@dataclass
class Skill:
    name: str
    description: str = ""
    starting_level: int = 1
    skill_id: int | None = None
    is_archived: bool = False

    def __post_init__(self) -> None:
        self.name = self.name.strip()

        if not self.name:
            raise ValueError("Skill name must not be empty.")

        if self.starting_level < 1:
            raise ValueError("Starting level must be at least 1.")