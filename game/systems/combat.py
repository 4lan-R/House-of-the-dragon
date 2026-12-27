"""Coordinate the encounter, damage simulation, opponents and projectiles."""

from ursina import Vec3

from game.core import settings as cfg
from game.entities.character.animations import sword_pose
from game.systems.collision import update_hitbox
from game.systems.damage import Damage
from game.systems.enemy_ai import EnemyAI
from game.systems.projectiles import advance_hostile, clear_arrows
from game.systems.waves import Encounter


class Combat:
    def __init__(self, player, weapons, actors, encounter_type=Encounter):
        self.player = player
        self.actors = actors
        self.arrows = []
        self.encounter = encounter_type(actors, self.stop_attacks)
        self.damage = Damage(player, weapons, self.encounter)
        self.ai = EnemyAI(player, self.damage, self.arrows)
        for npc in actors:
            npc.home = Vec3(npc.position)
        self.reset()

    def reset(self):
        self.damage.reset()
        clear_arrows(self.arrows)
        self.encounter.reset()
        for i, npc in enumerate(self.actors):
            npc.enabled = True
            npc.opacity = 1
            for part in (*npc.fade_parts, *npc.gear_parts):
                part.alpha = 1
            npc.position = npc.home
            npc.rotation_y = 180
            npc.max_hp = (
                cfg.TRAINER_HP
                if npc is self.encounter.trainer
                else (cfg.ARCHER_HP if npc.bow else cfg.SOLDIER_HP)
            )
            npc.hp = npc.max_hp
            npc.delay = (
                cfg.ARCHER_FIRST_SHOT
                + (i % 4 if hasattr(npc, "wall_axis") else i) * cfg.ARCHER_SHOT_SPACING
                if npc.bow
                else 0
            )
            npc.attack_time = 0
            if getattr(npc, "knight", False):
                npc.mount.enabled = npc.spear.enabled = True
                npc.lance_pose()
            npc.blade_guard = False
            if npc is self.encounter.trainer:
                npc.reset_duel()
            npc.cut = npc.next_cut = 0
            npc.connected = False
            npc.seek_shot = False
            npc.retreating = False
            if npc.sword:
                sword_pose(npc, npc.sword, 0)
                npc.sword.rotation_z = 12
            else:
                npc.bow.rotation_x = 0
            update_hitbox(npc)

    def stop_attacks(self):
        clear_arrows(self.arrows)
        for npc in self.actors:
            if npc.waiting or not npc.hp:
                continue
            npc.attack_time = 0
            if getattr(npc, "knight", False):
                npc.mount.enabled = npc.spear.enabled = True
                npc.lance_pose()
            npc.blade_guard = False
            if npc is self.encounter.trainer:
                npc.reset_duel()
            if npc.sword:
                sword_pose(npc, npc.sword, 0)

    def tick(self, dt):
        self.damage.tick(dt)
        if self.encounter.advance_wave(dt):
            self.ai.tick(self.encounter.squad, dt)
            advance_hostile(self.arrows, self.player, self.damage, dt)
