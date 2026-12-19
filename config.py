"""Shared configuration constants for SkillCraft."""

# Application metadata

APP_NAME = "SkillCraft"
APP_VERSION = "1.0.0"

# General progression boundaries
MIN_LEVEL = 1
MAX_LEVEL = 100
MAX_STARTING_LEVEL = 50


# Time and experience conversion
MINUTES_PER_HOUR = 60
XP_PER_MINUTE = 1
HOURS_FOR_MAX_LEVEL = 10_000


# Skill progression
SKILL_CURVE_EXPONENT = 2

MAX_SKILL_XP = (
    HOURS_FOR_MAX_LEVEL
    * MINUTES_PER_HOUR
    * XP_PER_MINUTE
)


# Attribute progression
ATTRIBUTE_XP_MULTIPLIER = 1.75

MAX_ATTRIBUTE_XP = (
    MAX_SKILL_XP * ATTRIBUTE_XP_MULTIPLIER
)


# Skill-attribute relationships
MIN_ATTRIBUTES_PER_SKILL = 1
MAX_ATTRIBUTES_PER_SKILL = 3
ATTRIBUTE_WEIGHT_TOLERANCE = 1e-9


# Attribute contribution diminishing returns
FULL_CONTRIBUTION_COUNT = 3
INITIAL_DECAY_MULTIPLIER = 0.5
CONTRIBUTION_DECAY_RATE = 0.8