"""Headless tests for combat rules and arrow collisions."""

from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock, patch

from ursina import Vec3

from game.core import settings as cfg
from game.systems.collision import CollisionWorld
from game.systems.damage import Damage
from game.systems.enemy_ai import EnemyAI
from game.systems.projectiles import advance_friendly, advance_hostile
from game.systems.waves import Encounter


class Fighter:
    def __init__(self, bow=False, shield=False):
        self.sword = not bow
        self.bow = bow
        self.shield = shield
        self.enabled = True
        self.hp = (
            cfg.TRAINER_HP if shield else (cfg.ARCHER_HP if bow else cfg.SOLDIER_HP)
        )
        self.position = Vec3(0, 0, 0)


class CombatTests(TestCase):
    def setUp(self):
        self.guards = [Fighter(bow=i % 2 == 1) for i in range(10)]
        self.trainer = Fighter(shield=True)
        self.trainer.defend = Mock(return_value=False)
        self.encounter = Encounter([*self.guards, self.trainer], Mock())
        self.player = SimpleNamespace(
            body=Fighter(), health=cfg.MAX_HEALTH, collisions=Mock()
        )
        self.weapons = Mock()
        self.weapons.try_block.return_value = False
        self.damage = Damage(self.player, self.weapons, self.encounter)
        self.damage.splash = Mock()

    def test_dragon_absorbs_attacks_until_health_runs_out(self):
        dragon = SimpleNamespace(hp=30)
        ride = self.damage.ride = SimpleNamespace(active=True, dragon=dragon)
        with patch("game.systems.damage.play"):
            for ranged in (True, False):
                self.damage.grace = 0
                self.damage.hit_hero(Vec3(0, 0, 1), 10, ranged=ranged)
        self.assertEqual(dragon.hp, 10)
        self.assertEqual(self.player.health, cfg.MAX_HEALTH)
        self.assertFalse(self.damage.recoil)
        self.damage.hurt_rider(14)
        self.assertEqual(dragon.hp, 0)
        self.assertEqual(self.player.health, cfg.MAX_HEALTH - 4)
        self.damage.hurt_rider(5)
        self.assertEqual(self.player.health, cfg.MAX_HEALTH - 9)
        ride.active = False
        dragon.hp = 30
        self.damage.hurt_rider(3)
        self.assertEqual(dragon.hp, 30)
        self.assertEqual(self.player.health, cfg.MAX_HEALTH - 12)

    def test_wall_archer_retreats_during_combat_without_patrol_grid(self):
        self.player.collisions = CollisionWorld(surface=lambda x, z: 6)
        self.player.body.position = Vec3(3, 6, 0)
        self.player.body.x = 3
        archer = Fighter(bow=SimpleNamespace())
        archer.wall_axis = "x"
        archer.home = Vec3(0, 6, 0)
        archer.position = Vec3(archer.home)
        archer.x = archer.attack_time = 0
        archer.delay = 1
        archer.blade_guard = archer.retreating = archer.seek_shot = False

        EnemyAI(self.player, self.damage, []).tick([archer], 0.04)

        self.assertTrue(archer.retreating)
        self.assertAlmostEqual(archer.position.x, -cfg.ARCHER_RETREAT_SPEED * 0.04)
        self.assertEqual(archer.position.y, 6)

    def test_first_hit_reorders_roster_without_duplicates(self):
        e = self.encounter
        for npc in self.guards:
            e.reset()
            self.assertFalse(e.advance_wave(60))
            self.assertTrue(e.engage(npc))
            self.assertEqual(e.squad, [npc])
            self.assertEqual([len(s) for s in e.waves], [1, 2, 3, 4, 1])
            self.assertCountEqual([n for s in e.waves for n in s], e.actors)

    def test_pause_requires_a_fresh_hit(self):
        e = self.encounter
        e.engage(self.guards[0])
        self.guards[0].hp = 0
        e.advance_wave(0)
        self.assertFalse(e.engage(self.guards[1]))
        self.assertFalse(e.advance_wave(cfg.WAVE_PAUSE))
        self.assertFalse(e.active)
        self.assertTrue(e.engage(self.guards[1]))

    def test_trainer_pauses_soldiers_and_cannot_fall(self):
        e = self.encounter
        e.engage(self.guards[0])
        for _ in range(cfg.SPARRING_HITS):
            self.assertTrue(self.damage.damage_enemy(self.trainer, 999))
        self.assertEqual(self.trainer.hp, 1)
        self.assertEqual(e.lesson, "four_hits")
        self.assertFalse(e.engage(self.trainer))
        self.assertTrue(e.engage(self.guards[0]))
        self.assertFalse(self.damage.falls)

    def test_pulled_blow_preserves_last_health_point(self):
        self.encounter.engage(self.trainer)
        self.player.health = 1
        self.damage.hit_hero(Vec3(0, 0, 1), cfg.TRAINER_DAMAGE, sparring=True)
        self.assertEqual(self.player.health, 1)
        self.assertEqual(self.encounter.lesson, "pulled_blow")
        self.assertFalse(self.damage.recoil)

    def test_damage_grace_prevents_double_hit(self):
        for _ in range(2):
            self.damage.hit_hero(Vec3(0, 0, 1), cfg.ARROW_DAMAGE, ranged=True)
        self.assertEqual(self.player.health, cfg.MAX_HEALTH - cfg.ARROW_DAMAGE)
        offset, _ = self.damage.recoil[self.player.body]
        self.assertAlmostEqual(offset.length(), cfg.HERO_ARROW_PUSH)

    def arrow(self):
        return SimpleNamespace(
            position=Vec3(0, 1, -1), direction=Vec3(0, 0, 1), remaining=cfg.ARROW_RANGE
        )

    @patch("game.systems.projectiles.destroy")
    def test_wall_stops_incoming_arrow(self, destroy):
        arrows = [self.arrow()]
        self.player.collisions.projectile_blocked.side_effect = lambda x, y, z: (
            z >= -0.7
        )
        advance_hostile(arrows, self.player, self.damage, 0.2)
        self.assertEqual(self.player.health, cfg.MAX_HEALTH)
        self.assertFalse(arrows)
        destroy.assert_called_once()

    @patch("game.systems.projectiles.destroy")
    def test_fast_arrow_hits_thin_target_once(self, destroy):
        arrows = [self.arrow()]
        strike = Mock()
        self.player.collisions.projectile_blocked.return_value = False
        advance_friendly(
            arrows,
            self.player.collisions,
            lambda p: self.trainer if abs(p.z) < 0.06 else None,
            strike,
            0.2,
        )
        strike.assert_called_once_with(self.trainer)
        self.assertFalse(arrows)
        destroy.assert_called_once()
