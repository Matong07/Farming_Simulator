import unreal as u
import random
path="/Game/DreamFarm/Maps/Farm_Blockout_A1"
w=u.EditorLoadingAndSavingUtils.load_map(path)
s=u.get_editor_subsystem(u.EditorActorSubsystem)
if any(a.get_actor_label()=="GUIDE_SoilPatches" for a in s.get_all_level_actors()):
    raise RuntimeError("Garden pass already applied")
r=random.Random(615)
base="/Game/DreamFarm/Environment/Materials/"
earth=u.load_asset(base+"Detail/M_B_Earth")
sand=u.load_asset(base+"Detail/M_B_Sand")
stone=u.load_asset(base+"A1/M_A1_Stone")
clay=u.load_asset(base+"Reference/M_Ref_MatteClay")
wood=u.load_asset(base+"Reference/M_Ref_DoorWood")
leafmat=u.load_asset(base+"Reference/M_Ref_Leaf1")
meshbase="/Game/DreamFarm/Environment/Meshes/"
cls=u.load_class(None,"/Script/DreamFarm.FarmSceneryInstances")
def tr(x,y,z,a=1,b=1,c=1,yaw=0):
    return u.Transform(location=u.Vector(x,y,z),rotation=u.Rotator(yaw=yaw),scale=u.Vector(a,b,c))
def group(label,mesh,mat,items):
    if not mesh or not mat: raise RuntimeError("Missing "+label)
    a=s.spawn_actor_from_class(cls,u.Vector())
    a.set_actor_label(label); a.set_folder_path("Environment/Guide")
    a.set_editor_property("mesh",mesh); a.set_editor_property("material",mat)
    a.set_editor_property("instances",items); a.rebuild_instances()
def garden(n): return u.load_asset(meshbase+"Garden/SM_Garden_"+n)
def detail(n): return u.load_asset(meshbase+"Details/SM_A1_"+n)
# Patch edges stay off the planting area and entrance.
centers=[(-1100,320),(-700,-330),(-300,600),(200,-1000),(2100,1200),(-2650,1300)]
for j in range(3):
    patches=[]
    for x,y in centers:
        for i in range(3):
            patches.append(tr(x+r.uniform(-85,85),y+r.uniform(-50,50),1.1+j*.18,
                r.uniform(.55,1.2),r.uniform(.55,1.1),1,r.uniform(0,360)))
    group("GUIDE_SoilPatches" if j==0 else "GUIDE_SoilPatches"+str(j),garden("SoilPatch"+str(j)),earth if j!=1 else sand,patches)
for j in range(3):
    pebbles=[]
    for x,y in centers:
        for i in range(12):
            scale=r.uniform(.025,.085)
            pebbles.append(tr(x+r.uniform(-130,130),y+r.uniform(-80,80),2,scale,scale*r.uniform(.7,1.3),scale*.65,r.uniform(0,360)))
    group("GUIDE_Pebbles"+str(j),detail("Rock"+str(j)),stone,pebbles)
# Small pots and soil sacks near the house, away from the entrance.
pots=[tr(-1640,y,0,1,1,1,r.uniform(0,360)) for y in (-330,330)]
pots += [tr(-2440,y,0,.85,.85,.85,r.uniform(0,360)) for y in (-470,470)]
group("GUIDE_Pots",garden("ClayPot"),clay,pots)
group("GUIDE_PotPlants",u.load_asset(meshbase+"Architecture/SM_Farm_LeafCluster"),leafmat,
    [tr(-1640,y,47,.38,.38,.65,r.uniform(0,360)) for y in (-330,330)])
group("GUIDE_SoilSacks",garden("SoilSack"),earth,
    [tr(-2350+i*48,-735,0,1,1,1,r.uniform(0,360)) for i in range(3)])
for n,mat in (("CartTray",clay),("CartFrame",wood),("CartWheel",stone)):
    group("GUIDE_"+n,garden(n),mat,[tr(-2120,775,0,1,1,1,180)])
# Cart collision is a simple solid volume, outside the path and planting area.
a=s.spawn_actor_from_class(u.StaticMeshActor,u.Vector(-2120,775,33))
a.set_actor_label("GUIDE_CartCollision"); a.set_folder_path("Environment/Guide")
c=a.get_component_by_class(u.StaticMeshComponent)
c.set_static_mesh(u.load_asset("/Engine/BasicShapes/Cube"))
c.set_visibility(False); c.set_hidden_in_game(True)
c.set_collision_profile_name("BlockAll")
a.set_actor_scale3d(u.Vector(.9,.65,.65))
if not u.EditorLoadingAndSavingUtils.save_map(w,path): raise RuntimeError("Save failed")
u.log("GUIDE_GARDEN_SAVED")
