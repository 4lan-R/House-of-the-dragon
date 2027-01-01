from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock, patch

from game.core.audio import WorldAudio


class FlightAudioTests(TestCase):
    @patch("game.core.audio.play")
    def test_glide_stops_flaps_until_powered_flight_resumes(self, play):
        mix = WorldAudio.__new__(WorldAudio)
        mix.score, mix.fire = Mock(), Mock()
        mix.volume = 0.23
        mix.burning = False
        mix.wing = mix.voice = None
        mix.pools = {"wing": [Mock(), Mock()]}
        ride = SimpleNamespace(
            active=True,
            gliding=False,
            spread=1,
            time=1,
            attacks=SimpleNamespace(firing=True),
        )
        game = SimpleNamespace(
            ride=ride,
            menu=SimpleNamespace(page=None),
            player=SimpleNamespace(health=100),
            prologue=None,
        )
        mix.update(game, 0.04)
        play.assert_called_once_with("wing", gain=1)
        play.reset_mock()
        ride.gliding = True
        for ride.time in (2, 3, 4):
            mix.update(game, 0.04)
        play.assert_not_called()
        for sound in mix.pools["wing"]:
            sound.stop.assert_called_once_with()
        mix.fire.stop.assert_not_called()
        ride.gliding = False
        mix.update(game, 0.04)
        play.assert_called_once_with("wing", gain=1)
