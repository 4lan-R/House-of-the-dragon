"""Regression checks that do not create a graphics window."""

import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from game.core.game import simulation_steps
from game.core.data import load_data
from game.entities.character.roster import LORD_BUILDS
from game.entities.character.style import appearance
from game.systems.dialogue import Dialogue, Proximity
from game.world import kings_landing, north_road, winterfell
from game.world.catalog import WORLDS
from game.world.court import seats
from game.world.regions import ROUTES
from game.world.travel import EXITS, crossing
from game.world.weather import RAIN, SNOW


class WorldCatalogTests(unittest.TestCase):
    def test_frame_time_is_split_into_safe_steps(self):
        steps = list(simulation_steps(0.1))
        self.assertAlmostEqual(sum(steps), 0.1)
        self.assertTrue(all(0 < step <= 0.04 for step in steps))
        self.assertAlmostEqual(sum(simulation_steps(0.25)), 0.25)
        self.assertEqual(list(simulation_steps(-1)), [])

    def test_links_match_maps_and_reverse(self):
        self.assertEqual(set(WORLDS), set(EXITS))
        for source, links in EXITS.items():
            for link in links:
                self.assertTrue(
                    any(
                        back.destination is source
                        and (back.dx, back.dz) == (-link.dx, -link.dz)
                        for back in EXITS[link.destination]
                    )
                )

    def test_spawn_and_posts_have_support(self):
        for key, spec in WORLDS.items():
            if key is None:
                continue
            x, y, z = key.SPAWN
            self.assertEqual(spec.surface(x, z), y, key.NAME)
            self.assertIsNone(crossing(key, x, z))
            for x, z in getattr(key, "GUARD_POSTS", ()):
                self.assertIsNotNone(spec.surface(x, z), key.NAME)

    def test_no_immediate_return_after_transfer(self):
        from game.world.realms import HANDOFF

        for route in ROUTES:
            x, z = route.xy(0, HANDOFF + 1)
            z += route.shift
            link = crossing(kings_landing, x, z)
            self.assertIs(link.destination, route)
            self.assertIsNone(crossing(route, x + link.dx, z + link.dz))
        link = crossing(kings_landing, -41, north_road.FORK)
        self.assertIs(link.destination, winterfell)
        self.assertIsNone(
            crossing(winterfell, -41 + link.dx, north_road.FORK + link.dz)
        )

    def test_precipitation_loops(self):
        for spec in (RAIN, SNOW):
            for i, speed in enumerate(spec.speeds):
                start = spec.position(0.1, i)
                end = spec.position(0.1 + spec.height / speed, i)
                for a, b in zip(start, end):
                    self.assertAlmostEqual(a, b)


class DialogueTests(unittest.TestCase):
    def test_court_data_matches_greetings(self):
        names = {m[0] for _, _, m in seats() if m[1]}
        self.assertEqual(names, set(load_data("dialogue/court.json")))
        self.assertEqual(len(LORD_BUILDS), 5)

    def test_invalid_appearance(self):
        fields = load_data("characters/people.json")["Aeron"]
        for key in ("hair_color", "hairstyle", "outfit"):
            with self.assertRaises(ValueError):
                appearance({**fields, key: "invalid"})

    def test_select_one_speaker_and_allow_reentry(self):
        a = SimpleNamespace(distance=lambda x: abs(x))
        b = SimpleNamespace(distance=lambda x: abs(x - 2))
        focus = Proximity([a, b])
        self.assertIsNone(focus.tick(0, 0.1))
        self.assertIs(focus.tick(1.05, 0.3), a)
        self.assertIsNone(focus.tick(1.8, 0.1))
        self.assertIs(focus.tick(1.8, 0.4), b)
        self.assertIsNone(focus.tick(1.8, 0.4, enabled=False))
        self.assertIsNone(focus.tick(1.8, 0.1))

    def test_greeting_pages_play_once(self):
        dialogue = Dialogue(Mock(voice=None))
        person = SimpleNamespace(name="Speaker", line=" ".join(["Word"] * 42))
        lines = []
        for _ in range(5):
            page = dialogue.greet(person, 30)
            if page:
                self.assertLessEqual(len(page.text.splitlines()), 2)
                lines.extend(page.text.split())
        self.assertEqual(lines, person.line.split())
        self.assertIsNone(dialogue.greet(person, 30))
        dialogue.greet(None, 0.1)
        self.assertIsNotNone(dialogue.greet(person, 0.1))

    def test_training_audio_controls_timing(self):
        mix = Mock(voice=None)
        mix.speak.return_value = 4
        playback = Dialogue(mix)
        combat = SimpleNamespace(
            player=SimpleNamespace(health=100),
            encounter=SimpleNamespace(
                lesson=None, trainer=SimpleNamespace(waiting=False, guard=0)
            ),
        )
        first = playback.training(combat, 0.04)
        mix.speak.assert_called_once_with("opening-0")
        self.assertIs(playback.training(combat, 3), first)
        combat.player.health = 0
        self.assertIsNone(playback.training(combat, 0.04))
        self.assertFalse(playback.pending)
