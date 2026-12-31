from pathlib import Path
def edit(file,*pairs):
 p=Path(file+'.py')
 s=p.read_text()
 for a,b in pairs:
  assert a in s,a
  s=s.replace(a,b,1)
 p.write_text(s)
p=Path('game/entities/river_houses.py')
p.write_text(p.read_text().split('def river_guards')[0].rstrip()+'\n')
p=Path('game/core/level.py')
s=p.read_text().replace('import coastal_guards, household, river_guards','import household').replace('from game.systems.horseback','from game.systems.garrisons import muster\nfrom game.systems.horseback')
s=s[:s.index('            self.guards.extend(river_guards')]+s[s.index('        elif district is None:'):]
p.write_text(s.replace('        obstacles.extend((n, n.hitbox)', '        if district:\n            self.guards.extend(muster(self))\n        obstacles.extend((n, n.hitbox)'))
p=Path('game/systems/city_watch.py')
s=p.read_text().replace('from game.world.frontier','from game.world.factions import STRENGTH\nfrom game.world.frontier')
s=s[:s.index('    guards = [')]+'''    strength=STRENGTH["Targaryen"]
    # The six main avenue posts have space for a steed.
    riders=[i for i,(x,z) in enumerate(posts) if abs(x)==3.6 and abs(z) in (22,34,39)]
    riders+= [i for i in range(len(posts)) if i not in riders]
    foot=strength.infantry+strength.mounted
    guards=[]
    for i,(x,z) in enumerate(posts[:foot]):
        guards.append(Guard(world,i,x,z,ground,knight=i in riders[:strength.mounted],archer=False))
    wall_roles=["archer"]*strength.archers+["infantry"]*(foot-len(guards))
    if len(wall_roles)>12 or strength.mounted>len(posts):
        raise ValueError("Capital roster exceeds available guard posts")
'''+s[s.index('    for side in (-1, 1):\n        for along'):]
s=s.replace('                guard = Guard(', '                if not wall_roles:\n                    continue\n                guard = Guard(').replace('WALL_HEIGHT, archer=True','WALL_HEIGHT, archer=wall_roles.pop(0)=="archer"').replace('    for x, z in HIDEOUTS:', '    for guard in guards:\n        guard.faction="Targaryen"\n    for x, z in HIDEOUTS:')
s=s.replace('            npc.waiting = True','            npc.waiting = True\n            npc.dormant=False').replace('                and guard.waiting','                and guard.waiting\n                and getattr(guard,"faction",None)==getattr(npc,"faction",None)').replace('                guard.waiting = False','                guard.waiting = False\n                guard.dormant=False')
s=s.replace('        for g in self.actors:\n            if not g.waiting', '''        px,pz=player.body.x,player.body.z
        for g in self.actors:
            if g.waiting and g.hp:
                g.dormant=(g.home.x-px)**2+(g.home.z-pz)**2>48**2
                if g.dormant:
                    continue
            if not g.waiting''')
p.write_text(s)
edit('game/entities/character/motion',('        hero = body is combat.player.body','        if getattr(body,"dormant",False):\n            return\n        hero = body is combat.player.body'))
edit('game/ui/enemy_health',('        bar.sync(dt)','        if getattr(bar.npc,"dormant",False):\n            if bar.anchor.enabled:\n                bar.anchor.enabled=False\n            continue\n        bar.sync(dt)'))
p=Path('game/entities/northern_people.py')
s=p.read_text().replace('from game.world.far_north','from game.world.factions import STRENGTH\nfrom game.entities.character.equipment import make_bow\nfrom game.world.far_north')
s=s.replace('        self.commander = i == 0','        self.faction="Night\'s Watch"\n        self.commander = i == 0\n        self.archer=i>=STRENGTH[self.faction].infantry')
s=s.replace('        self.uniform_parts = (','''        if self.archer:
            weapon=make_bow(self)
            weapon.position=(.44,.84,.22)
            weapon.rotation_y=67
        else:
            weapon=Entity(parent=self.right_hand, model=voxel_mesh(spear), double_sided=True)
        self.uniform_parts = (''').replace('            Entity(parent=self.right_hand, model=voxel_mesh(spear), double_sided=True),','            weapon,')
s=s[:s.index('    yield Watch(parent, 0')]+'''    strength=STRENGTH["Night's Watch"]
    posts=[(-3,131),(-3,112),(3,112),(-6,139),(6,139),(-3,171),(3,171),(3,182),(-3,182),(-6,123),(6,123),(-3,154),(3,154)]
    if not strength.infantry or strength.mounted or sum(strength)>len(posts):
        raise ValueError("The Watch requires a commander and available foot posts")
    for i,(x,z) in enumerate(posts[:sum(strength)]):
        yield Watch(parent,i,x,z,abs(x)==6)
'''+s[s.index('    for x, z in CAMPS.values():'):]
p.write_text(s)
edit('tests/test_travel',('from game.entities.river_houses import GARRISONS','from game.world.factions import ZONES'),('self.assertEqual(set(GARRISONS), set(standards.SITES))','self.assertTrue(all(name.title() in ZONES for name in standards.HOUSES.values()))'))
