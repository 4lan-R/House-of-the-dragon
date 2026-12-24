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
