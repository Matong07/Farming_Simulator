"""Original Z-up OBJ meshes for the farmhouse and garden."""
from pathlib import Path
import math, random

out = Path(__file__).parent / "generated_house"
out.mkdir(exist_ok=True)
class Mesh:
    def __init__(self): self.v, self.f = [], []
    def vert(self, p):
        self.v.append(tuple(p)); return len(self.v)
    def face(self, *f): self.f.append(f)
    def save(self, name, smooth=False):
        with (out/(name+".obj")).open("w", encoding="ascii") as f:
            for v in self.v: f.write("v %.5f %.5f %.5f\n" % v)
            for x,y,z in self.v: f.write("vt %.6f %.6f\n" % (x/100, y/100))
            if smooth: f.write("s 1\n")
            for p in self.f: f.write("f " + " ".join(f"{i}/{i}" for i in p) + "\n")

def mix(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
def upface(m, ids):
    a,b,c = [m.v[i-1] for i in ids[:3]]
    cross = (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    m.face(*(ids if cross >= 0 else list(reversed(ids))))

# Four sloped roof planes with overlapping, curved terracotta tiles.
m = Mesh()
corners = [(-480,-460,350),(480,-460,350),(480,460,350),(-480,460,350)]
ridge = [(0,-196,614),(0,196,614)]
faces = [(corners[0],corners[1],ridge[0],ridge[0]),
         (corners[1],corners[2],ridge[0],ridge[1]),
         (corners[2],corners[3],ridge[1],ridge[1]),
         (corners[3],corners[0],ridge[1],ridge[0])]
for a,b,c,d in faces:
    base = [m.vert(p) for p in (a,b,d,c)]
    upface(m,base[:3])
    if c != d: upface(m,[base[0],base[2],base[3]])
    for row in range(15):
        v0 = row/15
        v1 = min(1, (row+1.12)/15)
        left, right = mix(a,c,(v0+v1)/2), mix(b,d,(v0+v1)/2)
        width = math.dist(left,right)
        cols = max(1, round(width/29))
        for col in range(cols):
            grid = []
            for v in (v0,v1):
                l,r = mix(a,c,v),mix(b,d,v)
                line=[]
                for j in range(7):
                    u=(col+(j/6)*.995)/cols
                    x,y,z=mix(l,r,u)
                    line.append(m.vert((x,y,z+1.8+4.5*math.sin(math.pi*j/6))))
                grid.append(line)
            for j in range(6): upface(m,[grid[0][j],grid[0][j+1],grid[1][j+1],grid[1][j]])
            lip=[]
            for i in grid[0]:
                x,y,z=m.v[i-1]; lip.append(m.vert((x,y,z-2.5)))
            for j in range(6): m.face(grid[0][j],lip[j],lip[j+1],grid[0][j+1])

def cap(m,a,b,r):
    direction = tuple(b[i]-a[i] for i in range(3))
    length=math.hypot(direction[0],direction[1])
    sx,sy=-direction[1]/length,direction[0]/length
    count=max(1,round(math.dist(a,b)/32))
    for k in range(count):
        rings=[]
        for t in (k/count,min(1,(k+1.08)/count)):
            x,y,z=mix(a,b,t)
            rings.append([m.vert((x+sx*r*math.cos(j*math.pi/8),y+sy*r*math.cos(j*math.pi/8),z+r*math.sin(j*math.pi/8)+4)) for j in range(9)])
        for j in range(8): upface(m,[rings[0][j],rings[1][j],rings[1][j+1],rings[0][j+1]])
        # Close the sides of the hip caps down into the roof surface.
        for j in (0,8):
            top=[rings[0][j],rings[1][j]]
            bottom=[]
            for index in top:
                x,y,z=m.v[index-1]
                bottom.append(m.vert((x,y,z-22)))
            m.face(top[0],top[1],bottom[1],bottom[0])
            m.face(bottom[0],bottom[1],top[1],top[0])
for a,b in [(corners[0],ridge[0]),(corners[1],ridge[0]),(corners[2],ridge[1]),(corners[3],ridge[1]),tuple(ridge)]:
    cap(m,a,b,12)
m.save("SM_Farm_TerracottaHipRoof", True)

# Clustered foliage with irregular lobes and small leaf silhouettes.
def lobe(m, center, scale, rng, sides=7):
    rings=[]
    for z,r in [(-.75,.48),(-.2,1),(.45,.88),(.85,.42)]:
        rings.append([m.vert((center[0]+math.cos(i*math.tau/sides)*scale[0]*r*rng.uniform(.86,1.13),
                               center[1]+math.sin(i*math.tau/sides)*scale[1]*r*rng.uniform(.86,1.13),
                               center[2]+z*scale[2]+rng.uniform(-.08,.08)*scale[2])) for i in range(sides)])
    m.face(*reversed(rings[0])); m.face(*rings[-1])
    for a,b in zip(rings,rings[1:]):
        for i in range(sides): m.face(a[i],a[(i+1)%sides],b[(i+1)%sides],b[i])
rng=random.Random(24); m=Mesh()
for i in range(36):
    theta=rng.random()*math.tau; rad=math.sqrt(rng.random())*37
    center=(math.cos(theta)*rad,math.sin(theta)*rad,rng.uniform(-14,15)*(1-rad/70))
    lobe(m,center,(rng.uniform(11,17),rng.uniform(11,17),rng.uniform(10,17)),rng)
for i in range(180):
    theta=rng.random()*math.tau; rad=rng.uniform(27,49)
    x,y,z=math.cos(theta)*rad,math.sin(theta)*rad,rng.uniform(-17,17)
    ids=[m.vert((x-2,y,z)),m.vert((x,y-2,z+1)),m.vert((x+3,y,z+1.5)),m.vert((x,y+2,z+.5))]
    m.face(*ids); m.face(*reversed(ids))
m.save("SM_Farm_LeafCluster", True)

# Flowers with a small central disk and five petals.
m=Mesh()
for x,y,z in [(-18,-12,14),(15,-14,20),(-4,17,17),(22,14,12),(-24,16,19)]:
    for i in range(5):
        a=i*math.tau/5
        cx,cy=x+math.cos(a)*3,y+math.sin(a)*3
        ids=[m.vert((x,y,z)),m.vert((cx-math.sin(a)*2,cy+math.cos(a)*2,z+1)),
             m.vert((x+math.cos(a)*6,y+math.sin(a)*6,z+2)),m.vert((cx+math.sin(a)*2,cy-math.cos(a)*2,z+1))]
        m.face(*ids); m.face(*reversed(ids))
m.save("SM_Farm_Flowers")
