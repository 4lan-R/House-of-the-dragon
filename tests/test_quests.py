import unittest
from types import SimpleNamespace

from game.systems.quest import TrainingQuest


class TrainingQuestTests(unittest.TestCase):
    def test_quest_tracks_sword_shield_and_bow(self):
        quest = TrainingQuest()
        weapons = SimpleNamespace(
            sword=SimpleNamespace(enabled=True),
            guard_held=False,
            trainer_sword_hits=0,
            outside_warrior_arrow_hits=0,
        )

        weapons.guard_held = True
        quest.update(weapons, 0.2)
        weapons.trainer_sword_hits = 1
        quest.update(weapons, 0.1)
        self.assertEqual(quest.stage, 1)

        weapons.outside_warrior_arrow_hits = 1
        quest.update(weapons, 0.04)
        self.assertTrue(quest.completed)

    def test_shield_must_be_raised_before_damon_hit_counts(self):
        quest = TrainingQuest()
        weapons = SimpleNamespace(
            sword=SimpleNamespace(enabled=True),
            guard_held=False,
            trainer_sword_hits=1,
            outside_warrior_arrow_hits=0,
        )
        quest.update(weapons, 0.5)
        self.assertEqual(quest.stage, 0)

        weapons.guard_held = True
        quest.update(weapons, 0.3)
        self.assertEqual(quest.stage, 0)

    def test_reset_returns_to_first_objective(self):
        quest = TrainingQuest()
        quest.stage = 2
        quest.completed = True
        quest.reset()
        self.assertEqual(quest.stage, 0)
        self.assertFalse(quest.completed)
        self.assertIn("sword", quest.objective.lower())
