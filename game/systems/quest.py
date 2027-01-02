"""Ordered main quests. Events only apply to the current objective."""

import json

from game.core.data import load_data

GOLD_PER_QUEST = 5


class QuestManager:
    def __init__(self, on_complete=None):
        self.path = None
        self.save_error = False
        self.on_complete = on_complete
        self.chain = load_data("quests/main.json")
        self.reset()

    def reset(self):
        self.index = self.stage = 0
        self.progress = []
        self.legacy = 0
        self.elapsed = 0.0
        self.completed = set()
        self.save()

    def connect(self, path):
        """Opt into autosave only for interactive sessions."""
        self.path = path
        try:
            state = json.loads(path.read_text(encoding="utf8"))
            if state["version"] == 1:
                old = ["battle_lesson", "road_to_the_pit", "blood_and_fire"]
                earned = old.index(state["quest"]) + int(state["event"] is None)
                event = state["event"]
                if event == "arrow:warrior":
                    event = "arrow:target"
                if not earned and event == "guard":
                    event = "look"
                state = {"quest": "tutorial", "event": event, "legacy": earned}
            elif state["version"] != 2:
                raise ValueError
            ids = [entry["id"] for entry in self.chain]
            index = ids.index(state["quest"])
            steps = self.chain[index]["steps"]
            event = state["event"]
            finished = event is None
            if finished and index != len(ids) - 1:
                raise ValueError
            stage = (
                len(steps) - 1
                if finished
                else [s["events"][0] for s in steps].index(event)
            )
            legacy = state.get("legacy", 0)
            progress = state.get("progress", [])
            if legacy not in range(4) or not isinstance(legacy, int):
                raise ValueError
            if not isinstance(progress, list) or len(progress) >= steps[stage].get(
                "count", 1
            ):
                raise ValueError
        except FileNotFoundError:
            return False
        except (OSError, ValueError, KeyError, TypeError):
            self.save_error = True
            return False
        self.index, self.stage = index, stage
        self.legacy, self.progress = legacy, progress
        self.elapsed = 0.0
        self.completed = set(ids[: index + int(finished)])
        return bool(index or stage or finished)

    def save(self):
        if self.path is None:
            return
        state = {
            "version": 2,
            "legacy": self.legacy,
            "progress": self.progress,
            "quest": self.current["id"],
            "event": None if self.finished else self.step["events"][0],
        }
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            temp = self.path.with_suffix(".tmp")
            temp.write_text(json.dumps(state), encoding="utf8")
            temp.replace(self.path)
            self.save_error = False
        except OSError:
            self.save_error = True

    @property
    def gold(self):
        return GOLD_PER_QUEST * (
            self.legacy if self.legacy == 3 else self.legacy + len(self.completed)
        )

    @property
    def bonus(self):
        return max(
            (0, 2, 5, 10)[self.legacy],
            sum(q["quiver"] for q in self.chain if q["id"] in self.completed),
        )

    @property
    def current(self):
        return self.chain[self.index]

    @property
    def step(self):
        return self.current["steps"][self.stage]

    @property
    def finished(self):
        return self.current["id"] in self.completed

    @property
    def title(self):
        if self.finished:
            return "DRAGONRIDER"
        return f"{self.chapters[self.chapter]['title'].upper()}  {self.stage + 1}/{len(self.current['steps'])}"

    @property
    def chapters(self):
        return self.current["chapters"]

    @property
    def chapter(self):
        return sum(c["start"] <= self.stage for c in self.chapters) - 1

    @property
    def event(self):
        return None if self.finished else self.step["events"][0]

    @property
    def detail(self):
        if self.finished:
            return self.current["completion"]
        detail = self.step["detail"]
        if self.event == "rings":
            if len(self.progress) == 3:
                return "Boost in flight\nHold Shift + W"
            if len(self.progress) == 4:
                return "Glide on the wind\nRelease Shift and keep flying forward"
            return detail.replace("three rings", f"rings {len(self.progress)}/3")
        if "count" in self.step:
            name, hint = detail.splitlines()
            return f"{name} {len(self.progress)}/{self.step['count']}\n{hint}"
        return detail

    def guard(self, held, dt):
        if self.event != "guard":
            return
        if held:
            self.emit("guard", dt)
        else:
            self.elapsed = 0.0

    def emit(self, event, dt=0.0, *, token=None):
        if self.finished or event not in self.step["events"]:
            return
        if token is not None and token in self.progress:
            return
        self.elapsed += dt
        if self.elapsed < self.step.get("seconds", 0):
            return
        self.elapsed = 0.0
        self.progress.append(token)
        if len(self.progress) < self.step.get("count", 1):
            self.save()
            return
        self.progress.clear()
        if self.stage + 1 < len(self.current["steps"]):
            self.stage += 1
            self.save()
            return
        entry = self.current
        self.completed.add(entry["id"])
        if self.index + 1 < len(self.chain):
            self.index += 1
            self.stage = 0
        self.save()
        if self.on_complete:
            self.on_complete(entry)
