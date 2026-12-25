import unreal as u
import random, math
path="/Game/DreamFarm/Maps/Farm_Blockout_A1"
w=u.EditorLoadingAndSavingUtils.load_map(path)
s=u.get_editor_subsystem(u.EditorActorSubsystem)
actors=s.get_all_level_actors()
if any(a.get_actor_label()=="REF_Forest" for a in actors): raise RuntimeError("Forest already added")
base="/Game/DreamFarm/Environment/Materials/Reference/M_Ref_"
wood=u.load_asset(base+"DoorWood")
grout=u.load_asset(base+"Foundation")
for a in actors:
    n=a.get_actor_label()
    if n=="B_POLISH_Hills": s.destroy_actor(a)
    elif n=="REF_Eaves":
        a.get_component_by_class(u.StaticMeshComponent).set_material(0,wood)
r=random.Random(812)
scatter=u.load_class(None,"/Script/DreamFarm.FarmSceneryInstances")
leaf=u.load_asset("/Game/DreamFarm/Environment/Meshes/Architecture/SM_Farm_LeafCluster")
def tr(x,y,z,sx,sy,sz,yaw=0):
    return u.Transform(location=u.Vector(x,y,z),rotation=u.Rotator(yaw=yaw),scale=u.Vector(sx,sy,sz))
def group(label,mesh,mat,items):
    a=s.spawn_actor_from_class(scatter,u.Vector())
    a.set_actor_label(label); a.set_folder_path("Environment/Reference")
    a.set_editor_property("mesh",mesh); a.set_editor_property("material",mat)
    a.set_editor_property("instances",items); a.rebuild_instances()
fol=[[],[],[]]; trunks=[]
for i in range(95):
    angle=i*math.tau/95+r.uniform(-.035,.035)
    radius=r.uniform(3600,5300)
    x,y=math.cos(angle)*radius,math.sin(angle)*radius*.88
    h=r.uniform(420,680)
    trunks.append(tr(x,y,h/2,.38,.38,h/100))
    for j in range(4):
        t=j*math.tau/3
        dx,dy=(0,0) if j==3 else (math.cos(t)*110,math.sin(t)*110)
        fol[r.randrange(3)].append(tr(x+dx,y+dy,h+r.uniform(-40,55),r.uniform(3.4,5),r.uniform(3.4,5),r.uniform(4,6),r.uniform(0,360)))
for i in range(3):
    group("REF_Forest" if i==0 else "REF_ForestFoliage",leaf,u.load_asset(base+"Leaf"+str(i)),fol[i])
group("REF_ForestTrunks",u.load_asset("/Engine/BasicShapes/Cylinder"),wood,trunks)
# Thin joints on the porch tile surface and risers.
joints=[]
for sign,edge in ((1,-1700),(-1,-2500)):
    for y in range(-120,121,30):
        joints.append(tr(edge+sign*95,y,30.15,1.9,.012,.003))
        joints.append(tr(edge+sign*220,y,12.15,1,.012,.003))
    for d in range(30,190,30):
        joints.append(tr(edge+sign*d,0,30.15,.012,2.8,.003))
group("REF_TileJoints",u.load_asset("/Engine/BasicShapes/Cube"),grout,joints)
if not u.EditorLoadingAndSavingUtils.save_map(w,path): raise RuntimeError("Save failed")
u.log("REF_GARDEN_SAVED")
