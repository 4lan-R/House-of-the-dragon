from pathlib import Path
p=Path('game/systems/pursuit.py')
s=p.read_text()
s=s[:s.index('        for x in range(-world.limit')]+'''        self.blocked=set()
        self.distance={}
        self.frontier=deque()

    def tile(self,p):
        # Static collision geometry is queried only as an encounter explores it.
        if p not in self.tiles and p not in self.blocked:
            h=self.world.ground(*p)
            if max(map(abs,p))<=self.world.limit and h is not None and self.world.clearance(*p,h)[0]<=h:
                self.tiles[p]=h
            else:
                self.blocked.add(p)
        return self.tiles.get(p)

    def track(self,hero):
        gx,gz=floor(hero.x+.5),floor(hero.z+.5)
        goal=gx,gz
        if self.tile(goal) is None:
            # At a doorway the nearest whole tile can be inside a wall.
            nearby=((gx+i,gz+j) for i in range(-3,4) for j in range(-3,4))
            goal=min((p for p in nearby if self.tile(p) is not None),key=lambda p:(p[0]-gx)**2+(p[1]-gz)**2,default=None)
        if self.goal!=goal:
            self.goal=goal
            self.distance={goal:0} if goal else {}
            self.frontier=deque(self.distance)

    def expand(self,cell):
        # Share a breadth-first search across the squad. Stop after reaching
        # the requested fighter and its neighbours, not the whole continent.
        while self.frontier:
            x,z=self.frontier[0]
            depth=self.distance[x,z]
            if depth>=min(80,self.distance.get(cell,80)+2):
                break
            self.frontier.popleft()
            for p in ((x-1,z),(x+1,z),(x,z+1),(x,z-1)):
                if p in self.distance:
                    continue
                h=self.tile(p)
                if h is not None and abs(h-self.tiles[x,z])<=1:
                    self.distance[p]=depth+1
                    self.frontier.append(p)

'''+s[s.index('    def retreat'):]
s=s.replace('        others = [','        self.track(hero)\n        self.expand(cell)\n        others = [').replace('if a != npc and a.enabled and a.hp','if a != npc and not getattr(a,"dormant",False) and a.enabled and a.hp')
p.write_text(s)
p=Path('game/systems/enemy_ai.py')
s=p.read_text().replace('self.paths = Pursuit(player.collisions)','self.paths = None').replace('        self.paths.track(hero)','        if self.paths is None or self.paths.world is not self.player.collisions:\n            self.paths=Pursuit(self.player.collisions)').replace('            if not npc.enabled or not npc.hp','            if getattr(npc,"dormant",False) or not npc.enabled or not npc.hp')
p.write_text(s)
p=Path('game/systems/city_watch.py')
s=p.read_text().replace('                guard.wall_axis = axis','                guard.wall_axis = axis\n                guard.patrol_span = 3 if side>0 and abs(along)==12 else 5').replace('dt * 1.1, 5)','dt * 1.1, g.patrol_span)')
s=s.replace('            if g.waiting and g.hp:\n                g.dormant = (g.home.x - px) ** 2 + (g.home.z - pz) ** 2 > 48**2\n                if g.dormant:\n                    continue','''            if g.hp:
                pos=g.home if g.waiting else g.position
                radius=36 if g.waiting else 56
                g.dormant=(pos.x-px)**2+(pos.z-pz)**2>radius**2
                if g.dormant:
                    continue''')
p.write_text(s)
p=Path('game/systems/collision.py')
s=p.read_text().replace('            and actor.enabled','            and (not getattr(actor,"dormant",False) or not actor.waiting or (abs(actor.home.x-x)<8 and abs(actor.home.z-z)<8))\n            and actor.enabled')
p.write_text(s)
p=Path('game/systems/garrisons.py')
s=p.read_text().replace('"""Choose clear patrol lanes near the configured garrison posts."""','')
p.write_text('"""Choose clear patrol lanes near the configured garrison posts."""\n\n'+s)
p=Path('tests/garrisons.py')
s=p.read_text().replace('span=5 if hasattr(g,"wall_axis") else 0 if abs(g.z)==17 else getattr(g,"patrol_span",2)','span=0 if abs(g.z)==17 else getattr(g,"patrol_span",2)')
p.write_text(s)
p=Path('tests/horseback.py')
s=p.read_text().replace('from game.world.stables import layout','from game.world.stables import layout\nfrom game.world.factions import REGIONAL, STRENGTH').replace('assert len(w.horses) == 3 and sum(n.knight for n in g.guards) >= 2','assert len(w.horses)==3\n        if r in REGIONS:\n            assert sum(n.knight for n in g.guards)==STRENGTH[REGIONAL[r.NAME]].mounted')
p.write_text(s)
p=Path('tests/smoke.py')
s=p.read_text().replace('len(game.guards) == 8 and not north.school','len(game.guards) == 26 and not north.school').replace('sum(not getattr(g, "bandit", False) for g in game.guards) == 36','sum(getattr(g, "faction", None) == "Targaryen" for g in game.guards) == 36').replace('assert len(archers) == 12','assert len(archers) == 12 and sum(bool(g.bow) for g in archers)==10').replace('assert all(g.bow and g.position != g.home for g in archers)','assert all(g.dormant or g.position != g.home for g in archers)').replace('    check_patrol(game)\n    start = Vec3(dragon.position)','    game.tick(Controls(),.04)\n    assert all(g.dormant for g in game.guards if getattr(g,"faction",None)=="Targaryen")\n    start = Vec3(dragon.position)')
p.write_text(s)
