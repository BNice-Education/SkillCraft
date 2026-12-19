"""Model for player attributes"""

from dataclasses import dataclass
from enum import Enum

from config import MIN_LEVEL, MAX_LEVEL


class AttributeType(Enum):

    VIGOR = "vigor"
    FINESSE = "finesse"
    WITS = "wits"
    INSPIRATION = "inspiration"
    ELOQUENCE = "eloquence"
    PRESENCE = "presence"
    CRAFT = "craft"
    STRATEGY = "strategy"


@dataclass(frozen=True)
class Attribute:

    attribute_type: AttributeType
    level: float = float(MIN_LEVEL)

    def __post_init__(self) -> None:

        if not isinstance(self.attribute_type, AttributeType):
            raise TypeError("Invalid attribute type.")

        if type(self.level) not in (int, float):
            raise TypeError("Attribute level must be numeric.")

        if not MIN_LEVEL <= self.level <= MAX_LEVEL:
            raise ValueError(
                f"Attribute level must be between "
                f"{MIN_LEVEL} and {MAX_LEVEL}.")

    @property
    def name(self) -> str:
        return self.attribute_type.value.title()

    @property
    def attribute_id(self) -> str:
        return self.attribute_type.value