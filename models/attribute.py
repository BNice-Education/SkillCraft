from dataclasses import dataclass
from enum import Enum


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
    level: float = 1.0

    def __post_init__(self) -> None:
        if not isinstance(self.attribute_type, AttributeType):
            raise TypeError("Invalid attribute type.")

        if not 1.0 <= self.level <= 100.0:
            raise ValueError("Attribute level must be between 1 and 100.")

    @property
    def name(self) -> str:
        return self.attribute_type.value.title()

    @property
    def attribute_id(self) -> str:
        return self.attribute_type.value