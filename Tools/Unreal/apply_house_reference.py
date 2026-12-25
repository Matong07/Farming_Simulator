import unreal as u
import random

path = "/Game/DreamFarm/Maps/Farm_Blockout_A1"
world = u.EditorLoadingAndSavingUtils.load_map(path)
sub = u.get_editor_subsystem(u.EditorActorSubsystem)
actors = sub.get_all_level_actors()
if any(a.get_actor_label().startswith("REF_") for a in actors):
    raise RuntimeError("Reference pass already applied")
cube = u.load_asset("/Engine/BasicShapes/Cube")
meshbase = "/Game/DreamFarm/Environment/Meshes/Architecture/"
roof, leaf, flower = [u.load_asset(meshbase + n) for n in
    ("SM_Farm_TerracottaHipRoof", "SM_Farm_LeafCluster", "SM_Farm_Flowers")]
scatter = u.load_class(None, "/Script/DreamFarm.FarmSceneryInstances")
doorclass = u.load_class(None, "/Script/DreamFarm.FarmDoor")
glass = u.load_asset("/Game/DreamFarm/Environment/Materials/Detail/M_B_TransparentGlass")
wood = u.load_asset("/Game/DreamFarm/Environment/Materials/A1/M_A1_Door")
if not all((cube,roof,leaf,flower,scatter,doorclass,glass,wood)):
    raise RuntimeError("Missing reference assets")
lib = u.MaterialEditingLibrary
def material(name, rgb, rough=.8):
    directory = "/Game/DreamFarm/Environment/Materials/Reference"
    m = u.load_asset(directory + "/M_Ref_" + name)
    if m:
        m.set_editor_property("used_with_nanite",True)
        m.set_editor_property("used_with_instanced_static_meshes",True)
        lib.recompile_material(m)
        u.EditorAssetLibrary.save_loaded_asset(m)
        return m
    m = u.AssetToolsHelpers.get_asset_tools().create_asset("M_Ref_"+name,directory,u.Material,u.MaterialFactoryNew())
    m.set_editor_property("used_with_nanite",True)
    m.set_editor_property("used_with_instanced_static_meshes",True)
    for i,(value,prop) in enumerate(((u.LinearColor(*rgb,1),u.MaterialProperty.MP_BASE_COLOR),(rough,u.MaterialProperty.MP_ROUGHNESS))):
        cls = u.MaterialExpressionConstant3Vector if i == 0 else u.MaterialExpressionConstant
        node = lib.create_material_expression(m,cls,-300,i*160)
        node.set_editor_property("constant",value) if i == 0 else node.set_editor_property("r",value)
        lib.connect_material_property(node,"",prop)
    lib.recompile_material(m)
    u.EditorAssetLibrary.save_loaded_asset(m)
    return m
plaster=material("Plaster",(.78,.75,.68))
trim=material("Limestone",(.86,.82,.72))
clay=material("Terracotta",(.42,.115,.048))
doorwood=material("DoorWood",(.32,.095,.025),.55)
tile=material("StepTile",(.47,.17,.065))
stone=material("Foundation",(.32,.29,.24))
frame=material("Charcoal",(.028,.037,.035),.38)
pathmat=material("Path",(.48,.40,.30))
greens=[material("Leaf"+str(i),c) for i,c in enumerate(((.075,.20,.035),(.13,.27,.05),(.045,.15,.035)))]
petal=material("Flowers",(.65,.30,.38))

def spawn(cls,loc,label,rot=None):
    a=sub.spawn_actor_from_class(cls,u.Vector(*loc),rot or u.Rotator())
    if not a: raise RuntimeError(label)
    a.set_actor_label("REF_"+label)
    a.set_folder_path("Environment/Reference")
    return a
def box(loc,size,mat,label,collision=True):
    a=spawn(u.StaticMeshActor,loc,label)
    c=a.get_component_by_class(u.StaticMeshComponent)
    c.set_static_mesh(cube); c.set_material(0,mat)
    a.set_actor_scale3d(u.Vector(*(s/100 for s in size)))
    if not collision: c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    return a

old = {"House_Walls","House_Foundation","Roof_-1","Roof_1","Window_Inset",
       "B_DETAIL_FrontWall","B_DETAIL_SideWall","B_DETAIL_Lintel","BUGFIX_WindowWall",
       "B_DETAIL_WindowBars","B_DETAIL_Sills","B_DETAIL_DoorFrame","B_DETAIL_Joinery",
       "B_DETAIL_Timbers","B_DETAIL_RoofTiles","B_DETAIL_Eaves","B_DETAIL_Ridge","B_DETAIL_Steps",
       "B_POLISH_Canopies"}
canopies=[]
for a in actors:
    name=a.get_actor_label()
    if name.startswith("Canopy_"):
        p=a.get_actor_location(); canopies.append((p.x,p.y,p.z))
        sub.destroy_actor(a)
    elif name in old:
        sub.destroy_actor(a)

# Divide each wall around its window and door openings.
def wall(axis,fixed,lo,hi,openings):
    hs=sorted(set([lo,hi]+[v for h0,h1,z0,z1 in openings for v in (h0,h1)]))
    zs=sorted(set([30,345]+[v for h0,h1,z0,z1 in openings for v in (z0,z1)]))
    for h0,h1 in zip(hs,hs[1:]):
        for z0,z1 in zip(zs,zs[1:]):
            h,z=(h0+h1)/2,(z0+z1)/2
            if any(a<h<b and c<z<d for a,b,c,d in openings): continue
            loc=(fixed,h,z) if axis=="X" else (h,fixed,z)
            size=(40,h1-h0,z1-z0) if axis=="X" else (h1-h0,40,z1-z0)
            box(loc,size,plaster,"Wall")
def facebox(axis,fixed,h,z,depth,width,height,mat,label,collision=False):
    loc=(fixed,h,z) if axis=="X" else (h,fixed,z)
    size=(depth,width,height) if axis=="X" else (width,depth,height)
    return box(loc,size,mat,label,collision)
def window(axis,fixed,sign,h0,h1,z0,z1):
    h,z=(h0+h1)/2,(z0+z1)/2
    facebox(axis,fixed,h,z,2,h1-h0-5,z1-z0-5,glass,"Glass")
    edge=fixed+sign*20
    for hh in (h0+3,h1-3):
        facebox(axis,edge,hh,z,7,6,z1-z0,frame,"WindowFrame")
    for zz in (z0+3,z1-3,z1-(z1-z0)*.23):
        facebox(axis,edge,h,zz,7,h1-h0,6,frame,"WindowFrame")
    facebox(axis,edge,h,(z0+z1-(z1-z0)*.23)/2,7,4,(z1-z0)*.77,frame,"Mullion")
    facebox(axis,edge+sign*3,h,z0-4,20,h1-h0+18,8,trim,"Sill")
    facebox(axis,edge,h,z1+5,12,h1-h0+16,8,trim,"Lintel")
front=[(-265,-155,125,255),(-70,70,30,280),(155,310,55,270)]
back=[(-300,-150,115,265),(-70,70,30,280),(155,270,115,265)]
wall("X",-1720,-350,350,front)
wall("X",-2480,-350,350,back)
for opening in (front[0],front[2]): window("X",-1720,1,*opening)
for opening in (back[0],back[2]): window("X",-2480,-1,*opening)
for y,sign in ((-330,-1),(330,1)):
    openings=[(-2350,-2220,115,265),(-2020,-1880,115,265)]
    wall("Y",y,-2460,-1740,openings)
    for opening in openings: window("Y",y,sign,*opening)
box((-2100,0,15),(800,700,30),stone,"Foundation")
for x,sign in ((-1696,1),(-2504,-1)):
    for y in (-75,75):
        box((x,y,155),(10,10,250),trim,"DoorJamb",False)
    box((x,0,284),(10,160,10),trim,"DoorLintel",False)
rear=spawn(doorclass,(-2505,70,30),"RearDoor",u.Rotator(yaw=180))
rear.set_editor_property("width",140.0)
rear.set_editor_property("thickness",8.0)
for c in rear.get_components_by_class(u.StaticMeshComponent):
    c.set_material(0,doorwood if "Handle" not in c.get_name() else u.load_asset("/Game/DreamFarm/Environment/Materials/Detail/M_B_Iron"))
for a in sub.get_all_level_actors():
    if a.get_actor_label()=="B_DETAIL_InteractiveDoor":
        for c in a.get_components_by_class(u.StaticMeshComponent):
            if "Handle" not in c.get_name(): c.set_material(0,doorwood)
# Front and rear tiled landings.
for sign,edge in ((1,-1700),(-1,-2500)):
    box((edge+sign*95,0,15),(190,280,30),tile,"Landing")
    box((edge+sign*220,0,6),(100,300,12),tile,"Step")
    for y in (-125,125):
        x=edge+sign*130
        box((x,y,180),(20,20,300),trim,"Column")
        box((x,y,42),(30,30,24),trim,"ColumnBase")
        box((x,y,322),(32,32,20),trim,"ColumnCap")
    box((edge+sign*130,0,338),(32,290,20),trim,"PorchBeam")
    box((edge+sign*60,0,347),(160,305,14),trim,"PorchCornice")
roofactor=spawn(u.StaticMeshActor,(-2100,0,0),"HipRoof")
rc=roofactor.get_component_by_class(u.StaticMeshComponent)
rc.set_static_mesh(roof); rc.set_material(0,clay)
rc.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
box((-2100,0,342),(960,920,12),trim,"Soffit",False)
for y in (-455,455):
    box((-2100,y,343),(960,14,20),wood,"Eaves",False)
for x in (-2575,-1625):
    box((x,0,343),(14,910,20),wood,"Eaves",False)

# Courtyard paths and boundary walls leave the farm entrance open.
for y in (-610,610):
    box((-2110,y,1),(1460,110,2),pathmat,"SidePath",False)
box((-2730,0,1),(130,1250,2),pathmat,"RearPath",False)
box((-1460,0,1),(250,1250,2),pathmat,"Forecourt",False)
for y in (-960,960):
    box((-2120,y,85),(1590,22,170),plaster,"Boundary")
    box((-2120,y,173),(1600,30,10),trim,"WallCap",False)
    for x in range(-2880,-1300,300):
        box((x,y,90),(36,36,180),trim,"WallPost")
box((-2900,0,85),(22,1940,170),plaster,"Boundary")
box((-2900,0,173),(30,1940,10),trim,"WallCap",False)

rng=random.Random(71)
groups=[[] for _ in greens]
flowers=[]
def transform(loc,scale):
    return u.Transform(location=u.Vector(*loc),rotation=u.Rotator(yaw=rng.uniform(0,360)),scale=u.Vector(*scale))
for x,y,z in canopies:
    groups[rng.randrange(3)].append(transform((x,y,z),(3.5,3.5,3)))
for y in (-415,415):
    for x in range(-2450,-1730,55):
        groups[rng.randrange(3)].append(transform((x,y+rng.uniform(-8,8),28),(.65,.65,.75)))
        if rng.random()<.55: flowers.append(transform((x,y,15),(1,1,1)))
for y in (-315,-250,250,315):
    groups[rng.randrange(3)].append(transform((-1620,y,27),(.7,.7,.8)))
for y in (-875,875):
    for x in range(-2800,-1300,80):
        groups[rng.randrange(3)].append(transform((x,y,38),(1.1,1.1,1.2)))
def instances(mesh,mat,items,label):
    if not items: return
    a=spawn(scatter,(0,0,0),label)
    a.set_editor_property("mesh",mesh)
    a.set_editor_property("material",mat)
    a.set_editor_property("instances",items)
    a.rebuild_instances()
for i,items in enumerate(groups): instances(leaf,greens[i],items,"Foliage")
instances(flower,petal,flowers,"Flowers")
if not u.EditorLoadingAndSavingUtils.save_map(world,path): raise RuntimeError("Save failed")
u.log("HOUSE_REFERENCE_SAVED canopies="+str(len(canopies)))
