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
        self.elapsed = 0.0
        self.completed = set()
        self.save()

    def connect(self, path):
        """Opt into autosave only for interactive sessions."""
        self.path = path
        try:
            state = json.loads(path.read_text(encoding="utf8"))
            if state["version"] != 1:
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
        except FileNotFoundError:
            return False
        except (OSError, ValueError, KeyError, TypeError):
            self.save_error = True
            return False
        self.index, self.stage = index, stage
        self.elapsed = 0.0
        self.completed = set(ids[: index + int(finished)])
        return bool(index or stage or finished)

    def save(self):
        if self.path is None:
            return
        state = {
            "version": 1,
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
        return GOLD_PER_QUEST * len(self.completed)

    @property
    def bonus(self):
        return sum(q["quiver"] for q in self.chain if q["id"] in self.completed)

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
        name = self.current["title"].upper()
        if self.finished:
            return name
        return f"{name}  {self.stage + 1}/{len(self.current['steps'])}"

    @property
    def detail(self):
        if self.finished:
            return self.current["completion"]
        return self.step["detail"]

    def guard(self, held, dt):
        if held:
            self.emit("guard", dt)
        else:
            self.elapsed = 0.0

    def emit(self, event, dt=0.0):
        if self.finished or event not in self.step["events"]:
            return
        self.elapsed += dt
        if self.elapsed < self.step.get("seconds", 0):
            return
        self.elapsed = 0.0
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
