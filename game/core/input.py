from dataclasses import dataclass

from ursina import held_keys, mouse

from game.core.settings import PARRY_WINDOW
from game.entities.resident import nearby_merchant
from game.systems.horseback import nearest
from game.systems.horseback import toggle as toggle_horse
from game.world.frontier import at_camp


@dataclass(frozen=True)
class Controls:
    right: float = 0
    forward: float = 0
    running: bool = False
    look_x: float = 0
    look_y: float = 0
    ascend: bool = False
    descend: bool = False


def read_controls() -> Controls:
    return Controls(
        held_keys["d"] - held_keys["a"],
        held_keys["w"] - held_keys["s"],
        bool(held_keys["shift"]),
        mouse.velocity.x,
        mouse.velocity.y,
        bool(held_keys["space"]),
        bool(held_keys["control"]),
    )


def handle_input(game, key: str) -> None:
    if game.prologue:
        if key in ("escape", "space", "enter"):
            game.prologue.finish()
        return
    if game.ride and game.ride.active and key in ("escape", "m"):
        game.ride.attacks.stop()
    if key in ("escape", "m"):
        if game.menu.page == "new_game" and key == "escape":
            game.menu.show("settings")
        elif game.menu.page and (key == "escape" or game.menu.page == "maps"):
            game.menu.close()
        else:
            game.menu.show("maps" if key == "m" else "settings")
        game.audio_mix.pause_line(bool(game.menu.page))
        return
    if game.menu.page:
        if game.menu.page == "maps":
            game.menu.map_input(key)
        if key == "z up":
            game.weapons.guard_held = False
        return
    if key == "r":
        game.reset()
    elif game.player.body in game.combat.damage.jumps and key != "z up":
        return
    elif game.ride and game.ride.active:
        game.ride.input(game, key)
    elif key == "e" and game.player.health:
        if game.player.body.mount:
            toggle_horse(game)
        elif (horse := nearest(game)) is not None:
            toggle_horse(game, horse)
        elif game.ride and game.ride.mount(game):
            return
        elif game.level.school:
            if at_camp(game.player.body.x, game.player.body.z) or nearby_merchant(
                game.player.body, game.level.collisions.residents
            ):
                game.weapons.refill()
            else:
                game.level.school.command(game.player.body)
        elif game.in_training_ground():
            game.weapons.refill()
            game.quest.emit("refill")
    elif game.player.body.mount and key in ("space", "c"):
        return
    elif key == "c" and game.player.health and not game.weapons.swing:
        game.player.evade_pending = True
    elif (game.player.evade or game.player.evade_pending) and key in (
        "space",
        "x",
        "z",
    ):
        return
    elif key == "space":
        game.player.jump()
    elif key in ("1", "2", "h") and game.player.health:
        if key == "h":
            game.weapons.toggle_holster()
        else:
            game.weapons.equip(key)
        game.view.aiming = game.weapons.bow.enabled
        game.view.follow(game.player.body.position, 0)
        game.hud.weapon(game.weapons.equipped, game.weapons.hits, game.weapons.ammo)
    elif key == "x" and game.player.health:
        game.weapons.attack(game.heading(), game.target)
    elif key in ("z", "z up"):
        if (
            key == "z"
            and game.weapons.sword.enabled
            and not game.weapons.guard_held
            and not game.weapons.swing
        ):
            game.weapons.parry_time = PARRY_WINDOW
        game.weapons.guard_held = key == "z" and game.weapons.sword.enabled
        if game.weapons.guard_held:
            game.weapons.queued = False
    elif key == "o" and game.player.health:
        if game.target is not None:
            game.set_target(None)
        elif game.combat.encounter.active:
            candidates = (
                n for n in game.combat.actors if n.enabled and n.hp and not n.waiting
            )
            game.set_target(
                min(
                    candidates,
                    key=lambda n: (n.position - game.player.body.position).length(),
                    default=None,
                )
            )
    elif key == "f" and game.player.health:
        game.weapons.practice(game.view.yaw)
    elif key in ("scroll up", "scroll down"):
        game.view.scroll(1 if key == "scroll down" else -1)
