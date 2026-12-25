# House of Dragons

Explore Ember Isle, a hand-built voxel valley in Ursina. Find five embers along the forest trail, at the bridge, in the castle courtyard and beside the dragon eggs.

![Opening view](preview.png)

## Run in Windows PowerShell

From the repository root, use Python 3.11. The first two commands set up a fresh checkout.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Move with WASD, hold Shift to run and press Space to jump. Move the mouse to look around and scroll to zoom. The game captures the cursor while playing. Press R to restart or Esc to exit. Cross the river on the bridge.

Hold a movement key and press Space to jump onto each higher ledge. You can walk down freely.

Sprinting spends stamina. Walk or rest to recover it. After exhaustion, sprinting resumes at 25 stamina. Hard landings reduce health. Press R to restart with full health and stamina.

Press **1** for the sword or **2** for the bow. Aim with the mouse and press **X** to swing or shoot. The sword strikes in front of the camera's heading. You start with 10 arrows. The HUD shows the remaining count. Press R to restart the game with a full quiver. Practice on the red diamond targets near the trail. Each hit increments the counter and the target returns after two seconds.

The sword comes with a shield. Hold **Z** to guard against frontal attacks. Release it to swing. Press F in an open area to launch a practice bolt toward yourself. An unblocked bolt costs 10 health.

During combat, press **O** to lock onto the nearest active enemy. A gold diamond marks the target. Move sideways to circle them, press **X** to attack or hold **Z** to block. Press **O** again for free mouse look. Defeating the target also releases the lock.

### Training Castle

Cross the bridge and climb the terraces toward the crimson dragon flag. Five archers and five swordsmen guard the gate. The trainer carries a sword and shield in the center of the ring.

Practice sword swings on four wooden dummies to the left or shoot the two targets in the marked lanes to the right. Both drills add to your hit counter. Press **E** inside the training ground to refill your quiver or **F** to practice blocking.

Reach the bridge or attack a guard to start the five waves. Defeat the active group to start a two-second countdown. Guards with gray health bars wait in formation and cannot take damage until their wave starts.

| Wave | Opponents |
| --- | --- |
| 1 | One swordsman |
| 2 | One swordsman and one archer |
| 3 | One swordsman and two archers |
| 4 | Two swordsmen and two archers |
| 5 | The main trainer alone |

Archers backpedal while shooting when you get within five blocks. They stop at seven blocks or when there is no safe way back.

Hold **Z** with the sword equipped to guard the front 120 degrees. A successful block produces gold sparks. Unblocked hits produce red pixel splashes. Arrows cost 8 health, sword strikes 10 and trainer strikes 15. Your sword and arrows deal 25 damage per hit. Guards have 50 health and the trainer has 100. Press R to restart the encounter and restore both sides.

## Development

Run `main.py --stats` with the project interpreter to show the frame rate.

| Location | Responsibility |
| --- | --- |
| `main.py` | Command line and Ursina startup |
| `game/core/` | Game lifecycle, input snapshots and tuning constants |
| `game/entities/` | Knight model, movement, jumping and ember collection |
| `game/camera/` | Mouse look, zoom, obstacle detection and fading |
| `game/world/` | Layout loading, terrain, vegetation, structures and mesh assembly |
| `game/systems/collision.py` | Walking boundaries, ledges and solid objects |
| `game/ui/` | Controls and score display |
| `data/worlds/ember_isle.json` | Spawn, collectibles, castle layout, limits and random seeds |
| `prototype.py` | Original standalone Pygame version |

Ursina calls `Game.update` each frame. It reads controls and passes them to
`Game.tick`, which updates the view direction, moves the player, checks pickups
and places the camera. Discrete actions such as jumping go through `Game.input`.
World placements use X and Z for the ground plane and Y for height.
Terrain shapes and paths are procedural. When moving landmarks, check their
paths and elevations in the world modules.

NPC health bars show remaining health in red and recent damage in gold. An unblocked attack pushes the target back. Striking a soldier interrupts their swing. After taking damage the hero has 0.23 seconds of protection from follow-up hits.

### Humanoid characters

The player and all ten guards use `game/entities/character/Character` as their
visual rig. The player controller owns its rig and guards inherit from it.
Each character has independent arm, hand and leg transforms. Matching parts
share mesh geometry. Movement, equipment poses and weapon models live in
`animations.py` and `equipment.py` within the character package.

After Ursina starts, create a character from a preset or change individual traits.

```python
from dataclasses import replace
from game.entities.character import Character, HERO

scout = Character(replace(HERO, outfit="army_uniform", hairstyle="knot"))
```

Use `style.py` for appearance options, `clothing.py` for outfits, and
`guards.py` for the garrison's color choices and behavior. A visual rig alone
does not add movement controls, combat AI or a collision box.

### Checks

The unit tests run without a graphics window. The smoke test needs a graphics
driver, refreshes `preview.png` offscreen and completes the five-ember route.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
.\.venv\Scripts\python.exe main.py --smoke
```

For formatting and linting, install the development dependencies once.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\ruff.exe check main.py game tests
.\.venv\Scripts\ruff.exe format --check main.py game tests
```
