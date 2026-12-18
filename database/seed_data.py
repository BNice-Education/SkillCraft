"""Populates a new database with starter skills."""

from config import MIN_LEVEL

from database.database_manager import DatabaseManager
from database.skill_repository import SkillRepository
from database.attribute_weight_repository import (
    AttributeWeightRepository
)

from models.skill import Skill
from models.attribute import AttributeType as A
from models.attribute_weight import AttributeWeight


STARTER_SKILLS = (
    (
        "Strength Training",
        "Develop muscular strength and physical capability.",
        {A.VIGOR: 0.8, A.FINESSE: 0.2}
    ),
    (
        "Running",
        "Develop cardiovascular endurance and pacing.",
        {A.VIGOR: 0.8, A.STRATEGY: 0.2}
    ),
    (
        "Guitar",
        "Develop musical technique and expression.",
        {A.FINESSE: 0.6, A.INSPIRATION: 0.4}
    ),
    (
        "Drawing",
        "Develop visual expression and artistic technique.",
        {A.INSPIRATION: 0.6, A.FINESSE: 0.4}
    ),
    (
        "Creative Writing",
        "Develop storytelling and written expression.",
        {A.INSPIRATION: 0.6, A.ELOQUENCE: 0.4}
    ),
    (
        "Mathematics",
        "Develop quantitative reasoning and problem-solving.",
        {A.WITS: 0.8, A.STRATEGY: 0.2}
    ),
    (
        "Programming",
        "Develop computational thinking and software creation.",
        {A.WITS: 0.6, A.CRAFT: 0.4}
    ),
    (
        "Public Speaking",
        "Develop verbal communication and presentation skills.",
        {A.ELOQUENCE: 0.6, A.PRESENCE: 0.4}
    ),
    (
        "Active Listening",
        "Develop interpersonal awareness and communication.",
        {A.PRESENCE: 0.6, A.ELOQUENCE: 0.4}
    ),
    (
        "Cooking",
        "Develop culinary knowledge and practical techniques.",
        {A.CRAFT: 0.7, A.WITS: 0.3}
    ),
    (
        "Chess",
        "Develop strategic planning and analytical reasoning.",
        {A.STRATEGY: 0.8, A.WITS: 0.2}
    ),
    (
        "Woodworking",
        "Develop craftsmanship and manual precision.",
        {A.CRAFT: 0.7, A.FINESSE: 0.3}
    ),
    (
        "Team Leadership",
        "Develop group coordination and leadership abilities.",
        {A.PRESENCE: 0.6, A.STRATEGY: 0.4}
    )
)


SEED_KEY = "starter_skills_initialized"


def seed_starter_skills(database: DatabaseManager) -> int:

    with database.connect() as connection:

        connection.execute("BEGIN IMMEDIATE")

        initialized = connection.execute(
            """
            SELECT value
            FROM app_metadata
            WHERE key = ?
            """,
            (SEED_KEY,)
        ).fetchone()

        if initialized is not None:
            return 0

        skills = SkillRepository(connection)
        weights = AttributeWeightRepository(connection)

        created_count = 0

        if not skills.get_all():

            for name, description, allocations in STARTER_SKILLS:

                skill = skills.create(
                    Skill(
                        name=name,
                        description=description,
                        starting_level=MIN_LEVEL
                    )
                )

                attribute_weights = [
                    AttributeWeight(
                        skill_id=skill.skill_id,
                        attribute_type=attribute_type,
                        weight=weight
                    )
                    for attribute_type, weight
                    in allocations.items()
                ]

                weights.save_weights(
                    skill.skill_id,
                    attribute_weights
                )

                created_count += 1

        connection.execute(
            """
            INSERT INTO app_metadata (key, value)
            VALUES (?, ?)
            """,
            (SEED_KEY, "1")
        )

        return created_count