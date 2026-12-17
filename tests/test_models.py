import unittest
from dataclasses import FrozenInstanceError, replace
from datetime import date

from models.skill import Skill
from models.attribute import Attribute, AttributeType
from models.practice_session import PracticeSession
from models.attribute_weight import (
    AttributeWeight,
    validate_attribute_weights
)


class TestSkill(unittest.TestCase):

    def test_default_values(self):
        skill = Skill("Guitar")

        self.assertEqual(skill.name, "Guitar")
        self.assertEqual(skill.description, "")
        self.assertEqual(skill.starting_level, 1)
        self.assertIsNone(skill.skill_id)

    def test_custom_values(self):
        skill = Skill(
            name="Programming",
            description="Software development",
            starting_level=15,
            skill_id=1
        )

        self.assertEqual(skill.name, "Programming")
        self.assertEqual(skill.description, "Software development")
        self.assertEqual(skill.starting_level, 15)
        self.assertEqual(skill.skill_id, 1)

    def test_name_normalization(self):
        skill = Skill("   Guitar   ")

        self.assertEqual(skill.name, "Guitar")

    def test_invalid_name(self):
        for name in ("", "   ", "\t\n"):
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    Skill(name)

    def test_invalid_starting_level(self):
        for level in (0, -1, -10):
            with self.subTest(level=level):
                with self.assertRaises(ValueError):
                    Skill("Guitar", starting_level=level)


class TestAttribute(unittest.TestCase):

    def test_default_level(self):
        attribute = Attribute(AttributeType.VIGOR)

        self.assertEqual(attribute.level, 1.0)

    def test_attribute_properties(self):
        attribute = Attribute(AttributeType.FINESSE)

        self.assertEqual(attribute.name, "Finesse")
        self.assertEqual(attribute.attribute_id, "finesse")

    def test_fractional_level(self):
        attribute = Attribute(AttributeType.WITS, 14.73)

        self.assertAlmostEqual(attribute.level, 14.73)

    def test_level_boundaries(self):
        for level in (1.0, 100.0):
            with self.subTest(level=level):
                attribute = Attribute(AttributeType.VIGOR, level)

                self.assertEqual(attribute.level, level)

    def test_invalid_level(self):
        for level in (0.0, -1.0, 100.01, 101.0):
            with self.subTest(level=level):
                with self.assertRaises(ValueError):
                    Attribute(AttributeType.VIGOR, level)

    def test_invalid_attribute_type(self):
        with self.assertRaises(TypeError):
            Attribute("vigor")

    def test_attribute_count(self):
        self.assertEqual(len(AttributeType), 8)

    def test_immutability(self):
        attribute = Attribute(AttributeType.VIGOR)

        with self.assertRaises(FrozenInstanceError):
            attribute.level = 10.0


class TestPracticeSession(unittest.TestCase):

    def test_default_values(self):
        session = PracticeSession(1, 45)

        self.assertEqual(session.skill_id, 1)
        self.assertEqual(session.duration_minutes, 45)
        self.assertEqual(session.practice_date, date.today())
        self.assertEqual(session.notes, "")
        self.assertIsNone(session.session_id)

    def test_custom_values(self):
        practice_date = date(2026, 1, 1)

        session = PracticeSession(
            skill_id=1,
            duration_minutes=90,
            practice_date=practice_date,
            notes="Practiced chord transitions.",
            session_id=101
        )

        self.assertEqual(session.practice_date, practice_date)
        self.assertEqual(session.notes, "Practiced chord transitions.")
        self.assertEqual(session.session_id, 101)

    def test_duration_hours(self):
        session = PracticeSession(1, 90)

        self.assertAlmostEqual(session.duration_hours, 1.5)

    def test_minimum_duration(self):
        session = PracticeSession(1, 1)

        self.assertEqual(session.duration_minutes, 1)

    def test_invalid_duration(self):
        for duration in (0, -1, -60):
            with self.subTest(duration=duration):
                with self.assertRaises(ValueError):
                    PracticeSession(1, duration)

    def test_invalid_duration_type(self):
        for duration in ("45", 45.5, True, None):
            with self.subTest(duration=duration):
                with self.assertRaises(TypeError):
                    PracticeSession(1, duration)

    def test_invalid_skill_id(self):
        for skill_id in (0, -1):
            with self.subTest(skill_id=skill_id):
                with self.assertRaises(ValueError):
                    PracticeSession(skill_id, 45)

    def test_invalid_skill_id_type(self):
        for skill_id in ("1", 1.5, True, None):
            with self.subTest(skill_id=skill_id):
                with self.assertRaises(TypeError):
                    PracticeSession(skill_id, 45)

    def test_invalid_practice_date(self):
        with self.assertRaises(TypeError):
            PracticeSession(1, 45, practice_date="2026-01-01")

    def test_invalid_notes(self):
        with self.assertRaises(TypeError):
            PracticeSession(1, 45, notes=123)

    def test_invalid_session_id(self):
        with self.assertRaises(ValueError):
            PracticeSession(1, 45, session_id=0)

    def test_invalid_session_id_type(self):
        with self.assertRaises(TypeError):
            PracticeSession(1, 45, session_id="101")

    def test_immutability(self):
        session = PracticeSession(1, 45)

        with self.assertRaises(FrozenInstanceError):
            session.duration_minutes = 60

    def test_session_replacement(self):
        original = PracticeSession(1, 45, session_id=101)

        corrected = replace(original, duration_minutes=60)

        self.assertEqual(original.duration_minutes, 45)
        self.assertEqual(corrected.duration_minutes, 60)
        self.assertEqual(corrected.session_id, original.session_id)


class TestAttributeWeight(unittest.TestCase):

    def test_weight_properties(self):
        weight = AttributeWeight(1, AttributeType.FINESSE, 0.5)

        self.assertEqual(weight.attribute_id, "finesse")
        self.assertAlmostEqual(weight.percentage, 50.0)

    def test_full_weight(self):
        weight = AttributeWeight(1, AttributeType.VIGOR, 1.0)

        self.assertEqual(weight.weight, 1.0)

    def test_invalid_weight(self):
        for value in (0.0, -0.5, 1.01, 2.0):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    AttributeWeight(1, AttributeType.FINESSE, value)

    def test_invalid_weight_type(self):
        for value in ("0.5", True, None):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    AttributeWeight(1, AttributeType.FINESSE, value)

    def test_invalid_attribute_type(self):
        with self.assertRaises(TypeError):
            AttributeWeight(1, "finesse", 0.5)

    def test_invalid_skill_id(self):
        with self.assertRaises(ValueError):
            AttributeWeight(0, AttributeType.FINESSE, 0.5)

    def test_invalid_skill_id_type(self):
        with self.assertRaises(TypeError):
            AttributeWeight(True, AttributeType.FINESSE, 0.5)

    def test_immutability(self):
        weight = AttributeWeight(1, AttributeType.FINESSE, 0.5)

        with self.assertRaises(FrozenInstanceError):
            weight.weight = 0.75


class TestAttributeWeightValidation(unittest.TestCase):

    def test_valid_single_attribute(self):
        weights = [
            AttributeWeight(1, AttributeType.VIGOR, 1.0)
        ]

        validate_attribute_weights(weights)

    def test_valid_two_attributes(self):
        weights = [
            AttributeWeight(1, AttributeType.WITS, 0.7),
            AttributeWeight(1, AttributeType.STRATEGY, 0.3)
        ]

        validate_attribute_weights(weights)

    def test_valid_three_attributes(self):
        weights = [
            AttributeWeight(1, AttributeType.FINESSE, 0.5),
            AttributeWeight(1, AttributeType.INSPIRATION, 0.3),
            AttributeWeight(1, AttributeType.CRAFT, 0.2)
        ]

        validate_attribute_weights(weights)

    def test_empty_collection(self):
        with self.assertRaises(ValueError):
            validate_attribute_weights([])

    def test_too_many_attributes(self):
        weights = [
            AttributeWeight(1, AttributeType.VIGOR, 0.25),
            AttributeWeight(1, AttributeType.FINESSE, 0.25),
            AttributeWeight(1, AttributeType.WITS, 0.25),
            AttributeWeight(1, AttributeType.CRAFT, 0.25)
        ]

        with self.assertRaises(ValueError):
            validate_attribute_weights(weights)

    def test_invalid_collection_item(self):
        with self.assertRaises(TypeError):
            validate_attribute_weights([0.5, 0.5])

    def test_duplicate_attributes(self):
        weights = [
            AttributeWeight(1, AttributeType.FINESSE, 0.5),
            AttributeWeight(1, AttributeType.FINESSE, 0.5)
        ]

        with self.assertRaises(ValueError):
            validate_attribute_weights(weights)

    def test_mixed_skill_ids(self):
        weights = [
            AttributeWeight(1, AttributeType.FINESSE, 0.5),
            AttributeWeight(2, AttributeType.CRAFT, 0.5)
        ]

        with self.assertRaises(ValueError):
            validate_attribute_weights(weights)

    def test_insufficient_total_weight(self):
        weights = [
            AttributeWeight(1, AttributeType.FINESSE, 0.5),
            AttributeWeight(1, AttributeType.CRAFT, 0.3)
        ]

        with self.assertRaises(ValueError):
            validate_attribute_weights(weights)

    def test_excessive_total_weight(self):
        weights = [
            AttributeWeight(1, AttributeType.FINESSE, 0.7),
            AttributeWeight(1, AttributeType.CRAFT, 0.7)
        ]

        with self.assertRaises(ValueError):
            validate_attribute_weights(weights)

    def test_fractional_precision(self):
        weights = [
            AttributeWeight(1, AttributeType.FINESSE, 1 / 3),
            AttributeWeight(1, AttributeType.INSPIRATION, 1 / 3),
            AttributeWeight(1, AttributeType.CRAFT, 1 / 3)
        ]

        validate_attribute_weights(weights)

    def test_tuple_collection(self):
        weights = (
            AttributeWeight(1, AttributeType.FINESSE, 0.6),
            AttributeWeight(1, AttributeType.CRAFT, 0.4)
        )

        validate_attribute_weights(weights)


if __name__ == "__main__":
    unittest.main()