import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from game.systems.dialogue import TRAINING
from game.systems.quest import QuestManager


class QuestTests(unittest.TestCase):
    def setUp(self):
        self.quest = QuestManager()

    def test_guard_requires_continuous_hold(self):
        q = self.quest
        q.guard(True, 0.2)
        q.guard(False, 0.01)
        q.guard(True, 0.1)
        self.assertEqual(q.stage, 0)
        q.guard(True, 0.15)
        self.assertEqual(q.stage, 1)

    def test_early_events_are_discarded(self):
        q = self.quest
        q.emit("dialogue:four_hits")
        q.emit("arrow:warrior")
        q.guard(True, 0.25)
        self.assertEqual(q.stage, 1)
        q.emit("dialogue:opening")
        self.assertEqual(q.stage, 1)
        q.emit("dialogue:four_hits")
        self.assertEqual(q.stage, 2)
        self.assertFalse(q.completed)
        q.emit("arrow:warrior")
        self.assertEqual(q.completed, {"battle_lesson"})
        self.assertEqual(q.current["id"], "road_to_the_pit")
        self.assertEqual(q.stage, 0)

    def test_recovery_and_first_flight(self):
        q = self.quest
        q.guard(True, 0.25)
        q.emit("dialogue:pulled_blow")
        q.emit("arrow:target")
        q.emit("mount:horse")
        q.emit("ride:dragon_pit")
        q.emit("mount:valerion")
        self.assertEqual(q.stage, 0)
        q.emit("walk:kings_landing")
        q.emit("ride:dragon_pit")
        self.assertEqual(q.stage, 1)
        q.emit("mount:horse")
        q.emit("near:valerion")
        self.assertEqual(q.stage, 2)
        q.emit("ride:dragon_pit")
        self.assertEqual(q.current["id"], "blood_and_fire")
        q.emit("flight:valerion")
        q.emit("near:valerion")
        q.emit("near:valerion")
        self.assertEqual(q.stage, 1)
        q.emit("mount:valerion")
        self.assertFalse(q.finished)
        q.emit("flight:valerion")
        q.emit("flight:valerion")
        self.assertTrue(q.finished)
        self.assertEqual(
            q.completed, {"battle_lesson", "road_to_the_pit", "blood_and_fire"}
        )
        self.assertIn("complete", q.detail)
        q.reset()
        self.assertFalse(q.completed)
        self.assertIn("sword", q.detail)
        self.assertIn("1/3", q.title)

    def test_reset_clears_partial_hold(self):
        q = self.quest
        q.guard(True, 0.2)
        q.reset()
        q.guard(True, 0.1)
        self.assertEqual(q.stage, 0)

    def test_each_checkpoint_restores_without_repeating_rewards(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "save" / "quests.json"
            awards = []
            q = QuestManager(awards.append)
            self.assertFalse(q.connect(path))
            for entry in q.chain:
                for step in entry["steps"]:
                    q.emit(step["events"][0], step.get("seconds", 0))
                    restored = QuestManager(awards.append)
                    self.assertTrue(restored.connect(path))
                    self.assertEqual(restored.title, q.title)
                    self.assertEqual(restored.detail, q.detail)
                    self.assertEqual(restored.completed, q.completed)
                    self.assertEqual(restored.bonus, q.bonus)
                    self.assertEqual(restored.gold, 5 * len(awards))
                    q = restored
            q.emit("flight:valerion")
            self.assertEqual(awards, q.chain)
            self.assertEqual(q.bonus, 10)
            self.assertEqual(q.gold, 15)
            q.reset()
            fresh = QuestManager()
            self.assertFalse(fresh.connect(path))
            self.assertEqual(fresh.bonus, 0)
            self.assertEqual(fresh.gold, 0)

    def test_bad_save_does_not_block_play(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "quests.json"
            path.write_text("{", encoding="utf8")
            self.assertFalse(self.quest.connect(path))
            self.assertTrue(self.quest.save_error)
            self.quest.guard(True, 0.25)
            self.assertFalse(self.quest.save_error)
            self.assertTrue(QuestManager().connect(path))

    def test_packaged_objectives(self):
        chain = self.quest.chain
        self.assertEqual(len(chain), len({quest["id"] for quest in chain}))
        for quest in chain:
            self.assertTrue(quest["steps"])
            for step in quest["steps"]:
                self.assertEqual(len(step["detail"].splitlines()), 2)
                for event in step["events"]:
                    if event.startswith("dialogue:"):
                        self.assertIn(event.split(":")[1], TRAINING)
