import unittest

from models.skill import Skill
from services.progression_service import ProgressionService


class TestProgression(unittest.TestCase):

    def setUp(self):
        self.progression = ProgressionService()

    def test_practice_xp(self):
        self.assertEqual(
            self.progression.earned_xp(60), 60
        )

    def test_skill_progression(self):
        self.assertEqual(
            self.progression.skill_level(0), 1
        )

        self.assertEqual(
            self.progression.skill_level(600_000), 100
        )

        self.assertEqual(
            self.progression.skill_level(700_000), 100
        )

    def test_starting_level(self):
        skill = Skill(name="Guitar", starting_level=20)

        xp = self.progression.effective_skill_xp(skill, 0)

        self.assertEqual(
            self.progression.skill_level(xp), 20
        )

    def test_diminishing_returns(self):
        self.assertEqual(
            self.progression.contribution_multiplier(3), 1.0
        )

        self.assertAlmostEqual(
            self.progression.contribution_multiplier(4), 0.5
        )

        self.assertAlmostEqual(
            self.progression.contribution_multiplier(5), 0.4
        )


if __name__ == "__main__":
    unittest.main()