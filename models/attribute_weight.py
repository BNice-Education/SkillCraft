"""Defines and validates skill-to-attribute relationships."""

from dataclasses import dataclass
from collections.abc import Sequence
from math import fsum, isclose

from config import MIN_ATTRIBUTES_PER_SKILL, MAX_ATTRIBUTES_PER_SKILL, ATTRIBUTE_WEIGHT_TOLERANCE

from models.attribute import AttributeType


@dataclass(frozen=True)
class AttributeWeight:

    skill_id: int
    attribute_type: AttributeType
    weight: float

    def __post_init__(self) -> None:

        if type(self.skill_id) is not int:
            raise TypeError("Skill ID must be an integer.")

        if self.skill_id < 1:
            raise ValueError("Skill ID must be positive.")

        if not isinstance(self.attribute_type, AttributeType):
            raise TypeError("Invalid attribute type.")

        if type(self.weight) not in (int, float):
            raise TypeError("Attribute weight must be numeric.")

        if not 0.0 < self.weight <= 1.0:
            raise ValueError("Attribute weight must be greater than 0 and at most 1.")

    @property
    def attribute_id(self) -> str:
        return self.attribute_type.value

    @property
    def percentage(self) -> float:
        return self.weight * 100.0


def validate_attribute_weights(
    weights: Sequence[AttributeWeight]
) -> None:

    if not MIN_ATTRIBUTES_PER_SKILL <= len(weights) <= MAX_ATTRIBUTES_PER_SKILL:
        raise ValueError(
            f"A skill must have between {MIN_ATTRIBUTES_PER_SKILL} "
            f"and {MAX_ATTRIBUTES_PER_SKILL} attributes.")

    for weight in weights:
        if not isinstance(weight, AttributeWeight):
            raise TypeError("All weights must be AttributeWeight objects.")

    skill_id = weights[0].skill_id

    if any(weight.skill_id != skill_id for weight in weights):
        raise ValueError("All weights must belong to the same skill.")

    attribute_types = {weight.attribute_type for weight in weights}

    if len(attribute_types) != len(weights):
        raise ValueError("A skill cannot contain duplicate attributes.")

    total_weight = fsum(weight.weight for weight in weights)

    if not isclose(total_weight, 1.0, rel_tol=0.0, abs_tol=ATTRIBUTE_WEIGHT_TOLERANCE):
        raise ValueError("Attribute weights must total 100%.")