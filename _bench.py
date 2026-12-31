from ursina import Ursina
app=Ursina(window_type='offscreen',size=(640,360),development_mode=False,editor_ui_enabled=False)
from game.core.game import Game
from game.core.input import Controls
from time import perf_counter
from statistics import median
g=Game()
g.start_city()
for loc in [(0,-36),(-210,-158)]:
 g.player.body.position=(loc[0],0,loc[1])
 times=[]
 for i in range(35):
  t=perf_counter()
  g.tick(Controls(),.03)
  times.append(1000*(perf_counter()-t))
 print(loc,len(g.guards),median(times[5:]),flush=True)
