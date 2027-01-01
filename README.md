# House of Dragons

Explore Ember Isle, a hand-built voxel valley in Ursina. Find five embers along the forest trail, at the bridge, in the castle courtyard and beside the dragon eggs.

![Aeron rides Valerion toward the castle towers of King's Landing](docs/screenshots/flight.jpg)

## Screenshots

| Training Pit | King's Landing |
| --- | --- |
| ![Aeron faces Daemon in the sparring ring](docs/screenshots/training.jpg) | ![City guards flank the road to the castle gate](docs/screenshots/city.jpg) |
| **The Founding** | **The Dragon Bond** |
| ![Three dragons fly in formation over the castle in the prologue](docs/screenshots/founding.jpg) | ![A rider rests a hand on a black dragon's snout as embers rise](docs/screenshots/bond.jpg) |

## Share the Windows game

Double-click `Build Windows ZIP.bat` in this project to build and test `dist\House of Dragons.zip`. The script uses the project's Python 3.11 virtual environment with `requirements-dev.txt` installed. It replaces the previous ZIP only after the extracted EXE renders the opening scene offscreen.

Send the whole ZIP. On a Windows x64 PC, choose **Extract All**, open the extracted **House of Dragons** folder, and double-click **House of Dragons.exe**. Keep the `_internal` folder next to the EXE. Players do not need Python.

## Run in Windows PowerShell

From the repository root, use Python 3.11. The first two commands set up a fresh checkout.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

The seven-shot **Roots of Blood** prologue plays on launch. Press **Esc**, **Space** or **Enter** to skip directly to the Training Pit. Subtitles and narration clips live in `data/prologue`. Each shot follows its WAV file?s duration.

Move with WASD, hold Shift to run and press Space to jump. Move the mouse to look around and scroll to zoom. The game captures the cursor while playing. Press R to restart. Press Esc to pause and view **Settings > Controls**, resume or quit. Press M to open the world map. The teal diamond marks your current location. Click a road, castle or gold training ring to set a waypoint. Use the wheel to zoom, arrow keys to pan, **T** to switch between shortest and alternative routes where available, and right-click to clear the waypoint. Select a castle icon and choose **Restart here** to begin a fresh run. Press M again to resume without restarting. Cross the river on the bridge.

**Battle Lesson** starts automatically. Equip the sword with **1** and hold **Z** continuously for a quarter second. Spar with Daemon using **X**. His closing dialogue advances the lesson whether you land four hits or he pulls the final blow. Equip the bow with **2** and use **X** to hit a sword-bearing warrior or a red diamond target. Early arrow hits do not carry over.

**Road to the Pit** begins after archery. Walk through the gate into King's Landing, find the gold stable west of the castle and press **E** beside a horse. Ride east from the Lower Ward through the rocky pass until you reach the first terrace of the Dragon Pit.

**Blood and Fire** begins on arrival. Press **E** to dismount, walk to Valerion's teal ring and press **E** beside him while the pit is calm. Press **Space** in open ground to take flight. Travel keeps progress.

Press **J** to pause and open the quest journal. Use the **arrow keys** to browse the three chapters, objectives and rewards. Press **J** or **Esc** to return. The gold diamond shows the objective or next waypoint and its distance in blocks. Each quest awards **5 gold coins**, a full refill and a permanent quiver upgrade. Press **J** to see your gold balance. Completed quests on existing saves count toward the total. Battle Lesson adds 2 slots, Road to the Pit adds 3 and Blood and Fire adds 5 for a total of 20.

The game saves each objective to `%USERPROFILE%\.house-of-dragons\quests.json`. Loading resumes at the Training Pit, King's Landing or Dragon Pit with earned upgrades. Mounts, exact position and battle state reset. Remount with **E** if needed. **R** and **Restart here** preserve quests. To clear progress and rewards, open **J**, press **N** and confirm with **Enter**. **Esc** cancels.

The main quest sequence lives in `data/quests/main.json`. Each step accepts any one of its listed events and supplies two lines of tracker text. The guard step uses continuous seconds. The last quest supplies the completion text. New event types need a matching gameplay trigger.

Hold a movement key and press Space to jump onto each higher ledge. You can walk down freely.

Sprinting spends stamina. Sword swings cost 12 stamina, bow shots cost 10 and successful blocks cost 15. Holding the shield alone is free. Walk or rest to recover it. After exhaustion, sprinting resumes at 25 stamina. Hard landings reduce health. Press R to restart with full health and stamina.

Press **1** for the sword or **2** for the bow. Press **H** to put your weapons away or draw the last weapon again. Aim with the mouse and press **X** to swing or shoot. The sword strikes in front of the camera's heading. You start with 10 arrows. The HUD shows the remaining count. Press R to restart the game with a full quiver. Practice on the red diamond targets near the trail. Each hit increments the counter and the target returns after two seconds.

The sword comes with a shield. Hold **Z** to guard against frontal attacks. Release it to swing. Press F in an open area to launch a practice bolt toward yourself. An unblocked bolt costs 10 health.

During combat, press **O** to lock onto the nearest active enemy. A gold diamond marks the target. Move sideways to circle them, press **X** to attack or hold **Z** to block. Press **O** again for free mouse look. Defeating the target also releases the lock.

### Sword fighting

Tap **X** again as a swing finishes to chain a return cut and an overhead strike. Each swing costs 12 stamina. Press **O** to lock on for a side view at close range.

Hold **Z** to guard or press it just before a sword connects to parry. A parry costs the usual 15 block stamina and staggers the attacker. Release **Z** and strike during the opening. Press **C** with a movement key to quickstep, or **C** alone to hop back. Each quickstep costs 18 stamina.

### Sparring with Daemon

Strike Daemon to start a nonlethal duel. Watch his shield. A frontal strike against his raised guard gives him a quick counterattack. Hold **Z** facing him to catch the blow, release it, then press **X** while his guard is down. Four clean hits end the lesson.

Dialogue uses the scene names in `data/dialogue/training.json`. Each optional voice clip lives in `data/audio/<scene>-<line>.wav`, with line numbers starting at zero. Missing clips play as subtitles only.

### Roads from the Lower Ward

Leave King's Landing through the north gate and follow the ring road around the city walls. Take a lantern-lined bridge to a stronghold and follow it back to return. Your health, arrows and equipment carry over. For a fresh start, press **M**, select a landmark and choose **Restart here**.

| Destination | Exit from the ring road | Landmarks |
| --- | --- | --- |
| Casterly Rock | West at the midpoint of the west side | Golden domes, crimson banners and twin stairways to the terraces |
| The Eyrie | East from the northeast corner | Marble bridge, blue spires and a frozen waterfall above the clouds |
| High Tide | East from the southeast corner | Two moored warships, a striped lighthouse and timber piers |
| Storm's End | South at the midpoint of the south side | Round granite walls, rain and a ring of braziers |

The road east from the midpoint of the east side still leads to the Dragon Pit. The ships at High Tide are scenery.

| Casterly Rock | The Eyrie |
| --- | --- |
| ![Casterly Rock carved into the mountain](docs/screenshots/casterly.jpg) | ![White towers above the clouds](docs/screenshots/eyrie.jpg) |
| **High Tide** | **Storm's End** |
| ![Teal sails beside the harbor](docs/screenshots/high-tide.jpg) | ![Rain over the round fortress](docs/screenshots/storms-end.jpg) |

### Horses and knights

Look for the gold stable on the minimap. In King's Landing the shed stands west of the castle. In Winterfell it faces the market. On the other four approaches the shed sits opposite the training arena.

Each city breeds its own horses. Look for the coat and breed in the mount prompt. All breeds have the same speed and unlimited stamina.

| City | Breed and build | Coats |
| --- | --- | --- |
| King's Landing | Crown Courser (45 HP), tall and upright | Bay, black, chestnut |
| Winterfell | Northern Draft (55 HP), broad with a thick neck | Snow white, iron grey, dark bay |
| Casterly Rock | Lion Warhorse (50 HP), muscular | Gold, copper, liver chestnut |
| The Eyrie | Vale Pony (35 HP), compact and short | Silver, slate, cream |
| High Tide | Coastal Runner (40 HP), lean and long-legged | Sand, pearl, blue roan |
| Storm's End | Storm Charger (60 HP), heavy with a deep chest | Coal, storm grey, seal brown |

Walk up to any of the three horses and press **E**. Use **WASD** to ride, hold **Shift** to gallop without spending stamina and press **E** again on open ground to dismount. Your horse stays there until you remount or restart. Dismount before switching to a dragon, jumping or quickstepping.

The bar below your stamina shows the health of your current horse or dragon. Outside sparring, unblocked attacks hit the horse first. When the horse dies, the rider jumps clear and takes no damage from that hit. Unhorsed knights switch to swords. Dismounting keeps its current health. Restarting restores all horses.

Mounted city guards carry spears. They join fights when provoked. An unblocked thrust deals 50 damage. Face the knight with sword and shield equipped and hold **Z** to block.

### Casterly Rock

Follow the west bridge into the sandstone mountain. Turn left at the split for Miners' Row or right for the gold market. Both paths loop back to the bridge. Continue through the gold-domed gate, under the cliff and past the gallery stairs to find the Lion Hall. Approach Queen Maris, Prince Edric and Prince Alden for their greetings. Lord Gilt attends court in King's Landing.

### Storm's End

Turn left for Beacon Watch or right for the forge on Iron Row. Both roads meet before the granite gate. Cross the courtyard to shelter in Stag Hall and greet Queen Rowan, Prince Bram and Prince Torren. Lord Hart remains in King's Landing.

### High Tide

Take either side of the wooden crossroads to reach the piers. Follow the path beside the ships through Net Makers' Row to the north or the Fishers' Quarter to the south. Both routes lead back to the castle gate. In Seahorse Hall, approach Queen Nerida, Prince Corin and Prince Maren to hear their greetings. Leinor Bellyanor attends court in King's Landing.

### The Eyrie

On the east bridge, turn left for the brass bell at Bell Crag or right for the striped awnings of the Silk Market. Both paths rejoin the main approach before the white towers. Follow the blue carpet into Falcon Hall to meet Queen Lyra, Prince Orin and Prince Cael. Lord Vale's seat stays empty while he attends court in King's Landing.

### Winterfell

Leave King's Landing through the north gate and continue straight through the Lower Ward. At the forest crossroads turn left (west) for Winterfell. Follow the torches and turn right (north) at the snowy bend. You can walk or ride Valerion both ways without restarting. Going straight at the original crossroads takes you to the Training Pit.

The road splits at Winter Town just south of the moat. Head west for the striped market stalls and covered well, east for the forge, or straight north for the castle bridge. The southern lane connects both districts. The outer road loops around the frozen moat past the cottages and back to town.

For a fresh run, press **M**, select **Winterfell** in the northwest, and choose **Restart here**. Follow the torchlit bridge across the frozen moat. The road leads between the gate towers to the great hall. Eight northern guards patrol the fortress and respond if attacked.

Inside the Great Hall, walk up to Queen Elara, Prince Rowan or Prince Torren to hear their greetings. Lord Frost's chair opposite the queen is empty while he attends court in King's Landing.

![Winterfell](docs/screenshots/winterfell.jpg)

### King's Landing

Open Maps with M and select **King's Landing**. Follow the lanterns north along the main avenue. Pass the market and enter the central gate to reach the empty black throne. Side streets run between timber houses and around the castle. The houses are exterior scenery.

From the King's Landing spawn, turn around and look slightly left for the gold-trimmed stairs on the south wall. Hold W and tap Space at each step to reach the ramparts.

Twelve archers patrol the walls and twenty-four soldiers guard the streets. Patrols stay neutral until attacked. Hitting a guard alerts nearby soldiers. Press R to restart in the city or use Maps to return to the Training Pit.

### Dragon Pit

Follow the east road from the Lower Ward through the rocky pass, or press **M**, select **Dragon Pit** and choose **Restart here** for a fresh run.

The first two pits each house two wyverns facing opposite directions across a wide aisle. They occasionally sleep or groom their wings and respond to a trainer even when asleep. The smallest pair lives at the entrance. Valerion is yours, marked with a teal ring on the minimap. Solflare spreads its wider wings during fire practice. Zyrax and Karaxes share the middle pit. All three keepers in the upper pit train Melys in one central ring. Follow the central path east and jump up each stone step with **Space** to reach the upper pits. Each pit tracks its own three drills.

Stand near a staff-carrying trainer on a gold-edged platform and press **E**. Each trainer signals a different drill. The drills are bowing, spreading wings and breathing fire into the air. The drills are harmless and repeatable. Valerion will approach you when you enter its sight. A keeper steps in with a staff. The other four defend their space. Back away immediately if a warning appears. Solflare and Zyrax alternate three claw swipes up close. Face them and hold **Z** with the sword equipped to block, or move out of reach. Karaxes and Melys deliver a lethal bite, lift the hero and lower him before releasing him. Fire reaches up to 8 units from a provoked dragon. Sidestep after it starts breathing fire to leave the stream. A landed arrow or sword hit makes the dragon breathe skyward. If you dodge a committed attack or escape, it turns on the keepers and sweeps fire across the ring. Four reinforcements run in with staffs. A survivor takes over the station once the dragon calms. A defeated wyvern rests until restart. Your own dragon is immune to friendly fire. Complete all three to fill the training counter.

| Dragon | Health | Stamina | Fire damage/sec | Burst | Claw damage |
| --- | ---: | ---: | ---: | ---: | ---: |
| Valerion | 125 | 100 | 25 | 2 s | 30 |
| Solflare | 150 | 120 | 30 | 3 s | 35 |
| Zyrax | 225 | 150 | 40 | 4 s | 45 |
| Karaxes | 300 | 180 | 50 | 5 s | 60 |
| Melys | 400 | 220 | 65 | 6 s | 80 |

### Mounted combat

Valerion is the rideable dragon. Hold **X** to breathe fire and move the mouse to steer the stream. Release **X** to stop. Fire reaches up to 15 blocks from the mouth and costs 20 stamina per second. A burst lasts up to two seconds. Wait five seconds after the burst before firing again.

Tap **Z** to swipe once for 10 stamina. On the ground, face an enemy within three blocks. In flight, Valerion sweeps both hind talons beneath him while his wings keep flying. Skim directly over a target at three blocks or lower. Claws have a one-second cooldown. You can attack while perched or flying, including while hovering.

Boosting and attacks share the blue bar under Valerion's health. Stamina recovers at 10 per second after three seconds without attacking, provided you are not boosting. On foot, **X** and **Z** retain their weapon controls.

### Riding Valerion

Approach the black wyvern on the first terrace while the pit is calm. Press **E** beside Valerion to mount. Hold **W** to walk forward or **S** to back up. Steer with the mouse while walking or turn in place with **A/D**. Press **Space** to take off in open space. Steer with the mouse or bank with **A/D**. Hold **W** to fly, release to hover, or press **S** to brake faster. **Space** climbs and **Ctrl** descends. Hold **Shift** while flying forward to boost. Cruising restores Valerion's stamina.

Fly freely over land and water inside the world boundary. The minimap zooms out and the purple line points directly to your waypoint. Climb above peaks before crossing them. Look for snowcaps near Winterfell, pale spires near the Eyrie, rust-colored mesas near Casterly Rock, white sea cliffs near High Tide, dark crags near Storm's End and ember-red peaks near the Dragon Pit. Press **F** above clear ground, a house, a cottage or the castle roof to land. Valerion lines up with the roof ridge automatically. Press **E** to dismount. Flight tops out two units above the tallest tower flag. Valerion waits there until you remount or restart. Restarting returns him to the Dragon Pit.

### Outer roads and regional training

Use the lantern-lined outer roads to move between castle approaches without entering the capital. Follow the winding trails to Westwatch, Pine Pass and Saltwind. Press **E** at a camp or beside a merchant carrying a rolled green bedroll to refill arrows. Mounted patrols and merchants travel the east and west outer roads.

### Wilderness trails

Take the northeast trail toward Pine Pass to find the stone bridge below Pine Falls. Narrow paths through the pines lead to a ruined watchtower and a clearing with red tents. Westwatch has a second tower and a trail to another hideout farther south. Bandits attack when you approach. The three marked supply camps remain safe. The southern trail crosses the Saltwind River.

King's Landing has its Training Pit to the north and Dragon Pit to the east. At each other stronghold, look for the short side bridge on the approach road. The gold crossed blades on the map mark the training ring. Hit a soldier to start waves or strike the shield trainer to spar. Press **E** in the ring to refill arrows. Castle patrols stay separate from the training squad.

| Land | Main trainer | Swords | Bows |
|---|---|---:|---:|
| Winterfell | Harl Snow | 7 | 3 |
| Casterly Rock | Roland Hill | 6 | 4 |
| The Eyrie | Alar Stone | 5 | 5 |
| High Tide | Corlys Waters | 4 | 6 |
| Storm's End | Bryce Storm | 3 | 7 |

### Lower Ward

The Lower Ward surrounds all four walls of King's Landing. Walk around the
castle to the north gate and approach the portcullis. Follow the dirt road
to the ring road, which loops through the four neighborhoods. Return through
the same gate. Crossing keeps the city watch and hero in the same session.

### Forest trail to Training Pit

Head north from the Lower Ward ring road, directly in line with the city gate.
Walk between the paired lanterns through the gap in the wooden fence. Stay
on the pale path when walking. At the fork, turn west for Winterfell
or continue north along the 52-unit forest trail. Cross the bridge and jump up the terraces to the Training
Pit. For the return trip, go south past the bridge and follow the lanterns to
the Lower Ward. Walking preserves your equipment, health, stamina, collectibles
and encounter progress. Arrows in flight disappear at the forest crossing.

### Minimap

The bottom-left map follows your heading. Press **N** while the world map is open to toggle north-up mode.
Gold marks the gate, ivory marks neutral guards and the trainer, red marks
hostile soldiers, and teal marks residents.

### Training Pit

Cross the bridge and climb the terraces toward the crimson dragon flag. Five archers and five swordsmen guard the gate. The trainer carries a sword and shield in the center of the ring.

Practice sword swings on four wooden dummies to the left or shoot the two targets in the marked lanes to the right. Both drills add to your hit counter. Press **E** inside the training ground to refill your quiver or **F** to practice blocking.

Hit a soldier to start a wave. The soldier you hit joins the active group. The four waves have one, two, three and four soldiers. After clearing a wave, wait two seconds and hit another soldier to continue. Gray health bars mark waiting opponents.

Hit the trainer at any time to spar. Soldiers stand down during the lesson. Land four hits or let the trainer pull a finishing blow to end the lesson with both fighters standing. Hit a soldier to resume any remaining waves.

Archers backpedal while shooting when you get within five blocks. They stop at seven blocks or when there is no safe way back.

Hold **Z** with the sword equipped to guard the front 120 degrees. A successful block produces gold sparks. Unblocked soldier hits produce red pixel splashes. Arrows cost 10 health, soldier sword strikes 14 and trainer strikes 25. Your sword and arrows deal 25 damage per hit. Swordsmen have 100 health, archers have 75 and the trainer has 300. Press R to restart the encounter and restore both sides.

## Development

Run `main.py --stats` with the project interpreter to show the frame rate.

| Location | Responsibility |
| --- | --- |
| `main.py` | Command line and Ursina startup |
| `game/core/` | Game lifecycle, input snapshots and tuning constants |
| `game/entities/` | Character rigs, equipment, movement, dragons and collectibles |
| `game/camera/` | Mouse look, zoom, obstacle detection and fading |
| `game/world/` | Layout loading, terrain, vegetation, structures and mesh assembly |
| `game/world/catalog.py` | Terrain builders, collision surfaces, world bounds, camera orientation and atmosphere |
| `game/world/travel.py` | Paired exits and coordinate translations for walking and dragon riding |
| `game/world/strongholds.py` | Shared towers, roofs, gates, stairs, piers and braziers |
| `game/world/weather.py` | Snow and rain particles, drift and shelter handling |
| `game/systems/dialogue.py` | Proximity selection, subtitle pages, training audio and timing |
| `game/systems/collision.py` | Walking boundaries, ledges and solid objects |
| `game/systems/combat.py` | Coordinates encounter updates and resets |
| `game/systems/waves.py` | Soldier selection, pauses and sparring progression |
| `game/systems/damage.py` | Damage, hit reactions, recoil and defeat |
| `game/systems/enemy_ai.py` | Attack decisions, pursuit and archer retreat |
| `game/systems/projectiles.py` | Arrow travel and collision checks for both sides |
| `game/entities/weapons.py` | Hero attacks, guarding, ammo and practice targets |
| `game/entities/character/weapon_motion.py` | Hero weapon poses and sword trails |
| `game/ui/` | Controls, health bars, score and subtitles |
| `data/dialogue/` | Training scenes and court greetings |
| `data/characters/` | Character appearances, guard palettes, court seating and proportions |
| `data/worlds/realms.json` | Regional roads, atlas positions, land footprints, colors and castle builders |
| `data/worlds/winterfell.json` | Northern spawn, atmosphere and guard posts |
| `data/worlds/ember_isle.json` | Spawn, collectibles, castle layout, limits and random seeds |
| `prototype.py` | Original standalone Pygame version |

Ursina calls `Game.update` each frame. It reads controls and passes them to
`Game.tick`, which updates the view direction, moves the player, checks pickups
and places the camera. Discrete actions such as jumping go through `Game.input`.
World placements use X and Z for the ground plane and Y for height.
Terrain shapes and paths are procedural. When moving landmarks, check their
paths and elevations in the world modules.

NPC health bars show remaining health in red and recent damage in gold. An unblocked attack pushes the target back. After a melee hit, swordsmen raise their blade across their chest. A frontal follow-up during this guard gets deflected and gives them a counterattack. Step around the guard, wait for the blade to drop or parry the counter. After taking damage the hero has 0.23 seconds of protection from follow-up hits.

Edit `game/core/settings.py` to tune health, stamina, damage, attack delays,
ranges and movement speeds. Edit the speaker and line pairs in
`data/dialogue/training.json` to change subtitles. Keep the scene keys in sync
with the lesson outcomes in `damage.py` and the opening scene in `game/systems/dialogue.py`.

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
`data/characters/guards.json` for garrison colors and hairstyles. A visual rig alone
does not add movement controls, combat AI or a collision box.

For a new court greeting, add the speaker to `data/characters/court.json` and
use the same name in `data/dialogue/court.json`. Royal appearances come from
`people.json`. For another group of NPCs, give each speaker a name, a line
and a `distance(hero)` method. Use `Proximity.tick` to select the speaker
and pass the result to `Hud.greeting` each frame, including frames with no speaker.

### Adding a road destination

1. Add a record in `data/worlds/realms.json`. The direction points away from
   the city. The shift selects the road's Z offset. Check the road opening
   against the fences and hills in `lower_ward.py`.
2. Select a builder registered in `game/world/regions.py` or register a new
   module with `landscape(block, rng)` and `build(block, finish)`. Local
   coordinates follow the road, with positive Z pointing into the settlement.
   The realm rotates geometry, guard posts and map footprints together.
3. Set `POSTS` for custom guard locations or use the default patrols.
   To enable precipitation, set the builder's `precipitation` to
   `weather.RAIN` or `weather.SNOW`.
4. Test both directions of travel and the fresh start from the atlas.
   The Training Pit, Winterfell and King's Landing have custom layouts
   registered in `game/world/catalog.py`.

### Checks

The transition check compares matching offscreen views on both sides of each border and checks the chase camera in flight. The game prepares scenery and minimaps at startup to keep the landscape continuous during travel.

The unit tests run without a graphics window. The smoke test needs a graphics
driver and checks combat and the five-ember route offscreen.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
.\.venv\Scripts\python.exe -m tests.transitions
.\.venv\Scripts\python.exe main.py --smoke
```

For formatting and linting, install the development dependencies once.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\ruff.exe check main.py game tests
.\.venv\Scripts\ruff.exe format --check main.py game tests
```
