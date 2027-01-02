import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from game.systems.dialogue import TRAINING
from game.systems.quest import QuestManager


class QuestTests(unittest.TestCase):
    def setUp(self):
        self.quest = QuestManager()

    def reach(self, event):
        q = self.quest
        while q.event != event:
            self.assertFalse(q.finished)
            q.emit(q.event, q.step.get("seconds", 0))
        return q

    def test_guard_requires_continuous_hold(self):
        q = self.reach("guard")
        q.guard(True, 0.2)
        q.guard(False, 0.01)
        q.guard(True, 0.1)
        self.assertEqual(q.event, "guard")
        q.guard(True, 0.15)
        self.assertEqual(q.event, "slash")

    def test_early_events_are_discarded(self):
        q = self.quest
        for event in ("land", "rings", "guard", "map", "journal"):
            q.emit(event, 2)
        self.assertEqual(q.event, "look")
        self.assertEqual(len(q.chapters), 7)
        self.assertEqual(len(q.current["steps"]), 35)
        self.assertEqual(len(q.chain), 1)

    def test_distinct_targets_and_reset(self):
        q = self.reach("targets")
        for token in (0, 1, 1, 0):
            q.emit("targets", token=token)
        self.assertEqual(q.progress, [0, 1])
        q.emit("targets", token=2)
        self.assertEqual(q.event, "refill")
        q.reset()
        self.assertEqual(q.event, "look")
        self.assertEqual(q.progress, [])

    def test_legacy_campaign(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "quests.json"
            path.write_text(
                '{"version":1,"quest":"road_to_the_pit","event":"mount:horse"}'
            )
            self.assertTrue(self.quest.connect(path))
            self.assertEqual(self.quest.event, "mount:horse")
            self.assertEqual(self.quest.gold, 5)
            self.assertEqual(self.quest.bonus, 2)
            path.write_text('{"version":1,"quest":"blood_and_fire","event":null}')
            self.assertTrue(self.quest.connect(path))
            self.assertTrue(self.quest.finished)
            self.assertEqual(self.quest.gold, 15)

    def test_each_checkpoint_restores_without_repeating_rewards(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "save" / "quests.json"
            awards = []
            q = QuestManager(awards.append)
            self.assertFalse(q.connect(path))
            for entry in q.chain:
                for step in entry["steps"]:
                    for _ in range(step.get("count", 1)):
                        q.emit(step["events"][0], step.get("seconds", 0))
                        partial = QuestManager()
                        self.assertTrue(partial.connect(path))
                        self.assertEqual(partial.progress, q.progress)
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
            self.assertEqual(q.gold, 5)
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
            self.quest.emit("look")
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
