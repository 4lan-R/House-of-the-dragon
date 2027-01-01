# Garrison configuration

Edit STRENGTH in [factions.py](../game/world/factions.py). Each Strength entry lists infantry, archers and mounted knights, in that order. The current roster contains 159 infantry, 69 archers and 56 mounted knights. The commander occupies one of the five infantry posts at Castle Black. The Watch remains noncombatant. Bandits, training squads, trainers, civilians and giants are outside the military roster.

## Placement

ZONES lists preferred locations relative to the stronghold for mounted knights, archers and infantry, in placement order. Each pair of guards starts on opposite sides of the approach. Mounted units get first choice because they need the most space. The placement search checks nearby offsets against ground, obstacles, other posts, resident positions, horses and training yards. A failure identifies the faction, role and preferred location. Adjust the relevant zone before increasing a crowded garrison.

King's Landing uses its street and battlement posts in [city_watch.py](../game/systems/city_watch.py). Castle Black uses the gate and barracks posts in [northern_people.py](../game/entities/northern_people.py). If a larger roster needs more fixed posts, extend those lists.

## Activity and testing

PATROL_RADIUS and COMBAT_RADIUS use horizontal world units. Guards pause outside 36 units of their posts when the player is away. Engaged soldiers continue within 56 units of the player. Nearby attackers share a distance field that expands as they pursue the player. Distant characters retain their positions and health.

From the game folder, run the offscreen check with the project Python environment.

```powershell
.\.venv\Scripts\python.exe -m tests.garrisons
```

The check counts actual equipment and mounts, samples patrol lanes, and verifies that an encounter wakes local guards and stops expanding its pathfinding map after the player leaves. It also measures median simulation time over 30 ticks after five warmup ticks at each location. This measurement excludes frame rendering. If you deliberately change the overall military budget, update the total assertion in the test.
