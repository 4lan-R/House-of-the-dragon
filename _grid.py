from random import Random
from types import SimpleNamespace as NS
from game.world.catalog import WORLDS
from game.world import kings_landing
from game.world.regions import REGIONS
from game.systems.garrisons import posts
from game.systems.collision import CollisionWorld
from game.entities.river_houses import posts as nobles
for r in [REGIONS[1]]:
 spec=WORLDS[r]
 boxes=[]
 def b(x,y,z,w,h,d,t):
  boxes.append(((x-w/2,x+w/2),(y,y+h),(z-d/2,z+d/2)))
 spec.structures(b,lambda name:None,Random(20))
 w=CollisionWorld([(NS(boxes=boxes),None)],surface=spec.surface,limit=spec.limit)
 if r==kings_landing:w.residents=[NS(x=x,z=z) for _,x,z,*_ in nobles()]
 for v in range(20,-35,-1):print(v,"".join(" " if r.ground(*r.xy(u,v))==None else "." if w.clearance(*r.xy(u,v),0)==(0,float("inf")) else "o" if w.walkable(*r.xy(u,v),0) else "#" for u in range(-31,32)))
 try:
  p=list(posts(NS(district=r,collisions=w,guards=[],trainees=[])))
  print(r.NAME,len(p),[(x,z) for house,role,i,x,z,s in p if house=='Greyjoy' or role=='mounted'])
 except ValueError as e:print(e)
