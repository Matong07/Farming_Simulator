"""Generate original OBJ scenery meshes. No external assets are used."""
from pathlib import Path
import math
import random

out = Path(__file__).parent / "generated"
out.mkdir(exist_ok=True)

class Mesh:
    def __init__(self):
        self.vertices, self.faces = [], []
    def vertex(self, x, y, z):
        # Unreal's OBJ importer preserves Z-up coordinates.
        self.vertices.append((x, y, z))
        return len(self.vertices)
    def face(self, *indices):
        self.faces.append(indices)
    def save(self, name):
        with (out / (name + ".obj")).open("w", encoding="ascii") as f:
            for v in self.vertices:
                f.write("v %.5f %.5f %.5f\n" % v)
            for face in self.faces:
                f.write("f " + " ".join(map(str, face)) + "\n")

def rings(mesh, levels):
    ids = [[mesh.vertex(*p) for p in level] for level in levels]
    mesh.face(*reversed(ids[0]))
    for a, b in zip(ids, ids[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            mesh.face(a[i], a[j], b[j], b[i])
    mesh.face(*ids[-1])

# Chamfered block, 100 cm on each axis.
m = Mesh()
def octagon(r, cut, z):
    return [(x, y, z) for x, y in [(-r+cut,-r),(r-cut,-r),(r,-r+cut),(r,r-cut),
                                   (r-cut,r),(-r+cut,r),(-r,r-cut),(-r,-r+cut)]]
rings(m, [octagon(47, 4, -50), octagon(50, 5, -47), octagon(50, 5, 47), octagon(47, 4, 50)])
m.save("SM_A1_ChamferBlock")

for seed in range(3):
    rng = random.Random(seed + 80)
    m = Mesh()
    radial = [rng.uniform(.75, 1.15) for _ in range(8)]
    levels = []
    for z, radius in [(-35, 28), (-15, 49), (20, 36), (34, 13)]:
        levels.append([(math.cos(i*math.tau/8)*radius*radial[i],
                        math.sin(i*math.tau/8)*radius*radial[i], z+rng.uniform(-5,5)) for i in range(8)])
    rings(m, levels)
    m.save("SM_A1_Rock" + str(seed))

for name, height in [("Short", 26), ("Tall", 85)]:
    rng = random.Random(height)
    m = Mesh()
    for i in range(22):
        x, y = rng.uniform(-35,35), rng.uniform(-35,35)
        ang = rng.random()*math.tau
        dx, dy = math.cos(ang)*4, math.sin(ang)*4
        h = height*rng.uniform(.55, 1.2)
        leanx, leany = rng.uniform(-14,14), rng.uniform(-14,14)
        a = m.vertex(x-dx,y-dy,0); b = m.vertex(x+dx,y+dy,0)
        c = m.vertex(x+leanx*.4+dx*.5,y+leany*.4+dy*.5,h*.55)
        d = m.vertex(x+leanx*.4-dx*.5,y+leany*.4-dy*.5,h*.55)
        tip = m.vertex(x+leanx,y+leany,h)
        m.face(a,b,c,d); m.face(d,c,tip)
        m.face(d,c,b,a); m.face(tip,c,d)
    m.save("SM_A1_Grass" + name)
