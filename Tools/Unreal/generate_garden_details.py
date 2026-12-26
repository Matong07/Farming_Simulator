from pathlib import Path
import math, random

out=Path(__file__).parent/"generated_garden"
out.mkdir(exist_ok=True)
r=random.Random(85)
class Mesh:
    def __init__(self): self.v=[]; self.f=[]
    def vtx(self,p):
        self.v.append(p); return len(self.v)
    def face(self,*ids): self.f.append(ids)
    def save(self,name):
        with (out/(name+".obj")).open("w",encoding="ascii") as f:
            for x,y,z in self.v: f.write(f"v {x:.5f} {y:.5f} {z:.5f}\n")
            for x,y,z in self.v: f.write(f"vt {x/100:.5f} {y/100:.5f}\n")
            f.write("s 1\n")
            for face in self.f: f.write("f "+" ".join(f"{i}/{i}" for i in face)+"\n")
    def rings(self,rings):
        for a,b in zip(rings,rings[1:]):
            for i in range(len(a)): self.face(a[i],a[(i+1)%len(a)],b[(i+1)%len(a)],b[i])
    def lathe(self,profile,n=20,irregular=0):
        rings=[]
        for rad,z in profile:
            rings.append([self.vtx((rad*(1+r.uniform(-irregular,irregular))*math.cos(i*math.tau/n),
                rad*(1+r.uniform(-irregular,irregular))*math.sin(i*math.tau/n),z)) for i in range(n)])
        self.rings(rings)
    def beam(self,a,b,rad,n=8):
        import math
        d=[b[i]-a[i] for i in range(3)]
        length=math.sqrt(sum(x*x for x in d)); d=[x/length for x in d]
        ref=(0,0,1) if abs(d[2])<.9 else (1,0,0)
        def cross(p,q): return (p[1]*q[2]-p[2]*q[1],p[2]*q[0]-p[0]*q[2],p[0]*q[1]-p[1]*q[0])
        u=cross(d,ref); l=math.sqrt(sum(x*x for x in u)); u=[x/l for x in u]; v=cross(d,u)
        rings=[[self.vtx(tuple(p[k]+rad*(u[k]*math.cos(i*math.tau/n)+v[k]*math.sin(i*math.tau/n)) for k in range(3))) for i in range(n)] for p in (a,b)]
        self.rings(rings); self.face(*reversed(rings[0])); self.face(*rings[1])

# Thin, irregular soil islands sit just above the terrain.
for j in range(3):
    m=Mesh(); n=36
    edge=[r.uniform(.75,1.15) for _ in range(n)]
    rings=[]
    for scale,z in ((1,0),(.72,.35),(.2,.5)):
        rings.append([m.vtx((100*scale*edge[i]*math.cos(i*math.tau/n),65*scale*edge[i]*math.sin(i*math.tau/n),z)) for i in range(n)])
    m.rings(rings); m.face(*rings[-1]); m.save("SM_Garden_SoilPatch"+str(j))
m=Mesh()
m.lathe([(15,0),(17,3),(23,30),(25,32),(25,37),(21,37),(20,32),(15,5)],24)
m.save("SM_Garden_ClayPot")
m=Mesh()
m.lathe([(9,0),(21,3),(26,12),(27,30),(23,43),(12,49),(11,53),(14,55),(9,57)],16,.07)
m.save("SM_Garden_SoilSack")
# Open tray of a small garden cart.
m=Mesh()
for z,xx,yy in ((38,32,23),(65,45,31),(67,45,31),(41,30,21)):
    ring=[m.vtx((x,y,z)) for x,y in ((-xx,-yy),(xx,-yy),(xx,yy),(-xx,yy))]
    if z==38: rings=[ring]
    else: rings.append(ring)
m.rings(rings); m.face(*reversed(rings[0]))
m.save("SM_Garden_CartTray")
m=Mesh()
for y in (-20,20):
    m.beam((-85,y,48),(37,y,38),3)
    m.beam((-25,y,40),(-35,y,2),3)
    m.beam((-85,y,48),(-96,y,49),4)
m.beam((34,-24,24),(34,24,24),3)
m.save("SM_Garden_CartFrame")
m=Mesh()
m.beam((34,-7,24),(34,7,24),23,24)
m.save("SM_Garden_CartWheel")
