import unittest

from models.skill import Skill
from services.progression_service import ProgressionService


class TestProgression(unittest.TestCase):

    def setUp(self):
        self.progression = ProgressionService()

    def test_practice_xp(self):
        self.assertEqual(
            self.progression.xp_for_practice(60), 60
        )

    def test_skill_progression(self):
        skill = Skill(
            name="Guitar",
            starting_level=1,
            total_xp=0
        )

        self.assertEqual(
            self.progression.level_from_xp(skill), 1
        )

        skill.total_xp = 600000

        self.assertEqual(
            self.progression.level_from_xp(skill), 100
        )

        skill.total_xp = 700000

        self.assertEqual(
            self.progression.level_from_xp(skill), 100
        )

    def test_starting_level(self):
        skill = Skill(
            name="Guitar",
            starting_level=20,
            total_xp=0
        )

        self.assertEqual(
            self.progression.level_from_xp(skill), 20
        )


if __name__ == "__main__":
    unittest.main()