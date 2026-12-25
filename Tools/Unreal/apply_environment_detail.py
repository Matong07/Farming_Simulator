"""Upgrade the existing A1 map in place. Run after importing detail meshes and building C++."""
import unreal
import random
import math

PATH = "/Game/DreamFarm/Maps/Farm_Blockout_A1"
world = unreal.EditorLoadingAndSavingUtils.load_map(PATH)
if not world:
    raise RuntimeError("Map unavailable")
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
existing = sub.get_all_level_actors()
if any(a.get_actor_label().startswith("B_DETAIL_") for a in existing):
    raise RuntimeError("Detail pass already present; refusing duplicate edits")
by_label = {a.get_actor_label(): a for a in existing}
for label in ("House_Walls", "Front_Door", "Ground", "Roof_-1", "Roof_1"):
    if label not in by_label:
        raise RuntimeError("Missing expected actor " + label)
door_class = unreal.load_class(None, "/Script/DreamFarm.FarmDoor")
scatter_class = unreal.load_class(None, "/Script/DreamFarm.FarmSceneryInstances")
base = "/Game/DreamFarm/Environment/Meshes/Details/"
meshes = {n: unreal.load_asset(base + "SM_A1_" + n) for n in
          ("ChamferBlock", "Rock0", "Rock1", "Rock2", "GrassShort", "GrassTall")}
matbase = "/Game/DreamFarm/Environment/Materials/A1/M_A1_"
mats = {n: unreal.load_asset(matbase + n) for n in
        ("Grass", "Earth", "Wood", "Roof", "Plaster", "Stone", "Leaf", "Door")}
if not door_class or not scatter_class or not all(meshes.values()) or not all(mats.values()):
    raise RuntimeError("Missing required classes or assets")
for n, mesh in meshes.items():
    unreal.log("B_DETAIL_BOUNDS " + n + " " + str(mesh.get_bounding_box()))

def ground_material(name, a, b, scale):
    directory = "/Game/DreamFarm/Environment/Materials/Detail"
    path = directory + "/M_B_" + name
    mat = unreal.load_asset(path)
    if mat:
        return mat
    mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_B_" + name, directory, unreal.Material, unreal.MaterialFactoryNew())
    noise = unreal.MaterialEditingLibrary.create_material_expression(mat, unreal.MaterialExpressionNoise, -600, 0)
    noise.set_editor_property("scale", scale)
    noise.set_editor_property("levels", 3)
    ca = unreal.MaterialEditingLibrary.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -600, 200)
    cb = unreal.MaterialEditingLibrary.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -600, 350)
    ca.set_editor_property("constant", unreal.LinearColor(*a, 1))
    cb.set_editor_property("constant", unreal.LinearColor(*b, 1))
    mix = unreal.MaterialEditingLibrary.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, -250, 0)
    unreal.MaterialEditingLibrary.connect_material_expressions(ca, "", mix, "A")
    unreal.MaterialEditingLibrary.connect_material_expressions(cb, "", mix, "B")
    unreal.MaterialEditingLibrary.connect_material_expressions(noise, "", mix, "Alpha")
    unreal.MaterialEditingLibrary.connect_material_property(mix, "", unreal.MaterialProperty.MP_BASE_COLOR)
    rough = unreal.MaterialEditingLibrary.create_material_expression(mat, unreal.MaterialExpressionConstant, -250, 200)
    rough.set_editor_property("r", .9)
    unreal.MaterialEditingLibrary.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    unreal.MaterialEditingLibrary.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    return mat

grass = ground_material("Meadow", (.12,.29,.055), (.27,.46,.12), .008)
earth = ground_material("Earth", (.20,.085,.03), (.39,.21,.085), .018)
sand = ground_material("Sand", (.43,.29,.13), (.64,.46,.24), .025)
by_label["Ground"].get_component_by_class(unreal.StaticMeshComponent).set_material(0, grass)
for label in ("Main_Path", "Cross_Path"):
    by_label[label].get_component_by_class(unreal.StaticMeshComponent).set_material(0, earth)

def spawn(cls, loc, label, rot=None):
    a = sub.spawn_actor_from_class(cls, unreal.Vector(*loc), rot or unreal.Rotator())
    if not a: raise RuntimeError("Spawn failed: " + label)
    a.set_actor_label("B_DETAIL_" + label)
    a.set_folder_path("Environment/Detail")
    return a

def wall(loc, size, material, label):
    a = spawn(unreal.StaticMeshActor, loc, label)
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    c.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube"))
    c.set_material(0, material)
    a.set_actor_scale3d(unreal.Vector(*[s/100 for s in size]))
    return a

# Reuse the original wall as the back wall and open the front doorway.
back = by_label["House_Walls"]
back.set_actor_location(unreal.Vector(-2480, 0, 185), False, False)
back.set_actor_scale3d(unreal.Vector(.4, 7, 3.2))
for y in (-217.5, 217.5):
    wall((-1720,y,185), (40,265,320), mats["Plaster"], "FrontWall")
for y in (-330,330):
    wall((-2100,y,185), (720,40,320), mats["Plaster"], "SideWall")
wall((-1720,0,300), (40,170,90), mats["Plaster"], "Lintel")
# Replace only the old static door with the interactive leaf.
sub.destroy_actor(by_label["Front_Door"])
door = spawn(door_class, (-1685,-75,30), "InteractiveDoor")
for c in door.get_components_by_class(unreal.StaticMeshComponent):
    c.set_material(0, mats["Wood"] if "Handle" in c.get_name() else mats["Door"])

groups = {}
def instance(group, mesh, material, loc, size, rot=None):
    key = (group, mesh, material.get_path_name())
    if key not in groups: groups[key] = (mesh, material, [])
    r = rot or unreal.Rotator()
    groups[key][2].append(unreal.Transform(location=unreal.Vector(*loc), rotation=r, scale=unreal.Vector(*size)))

def block(group, loc, dims, material, rot=None):
    instance(group, "ChamferBlock", material, loc, tuple(d/100 for d in dims), rot)

# Joinery, window frames and sills, doorstep and eaves.
for y in (-330,330):
    block("Joinery", (-1692,y,190), (18,22,320), mats["Wood"])
for y in (-88,88):
    block("DoorFrame", (-1680,y,155), (24,20,265), mats["Wood"])
block("DoorFrame", (-1680,0,286), (24,196,22), mats["Wood"])
block("Steps", (-1570,0,15), (210,235,30), mats["Stone"])
block("Steps", (-1490,0,6), (110,255,12), mats["Stone"])
for y in (-230,230):
    block("Sills", (-1660,y,145), (55,155,18), mats["Wood"])
    block("WindowBars", (-1658,y,210), (12,9,96), mats["Wood"])
    block("WindowBars", (-1658,y,210), (12,110,9), mats["Wood"])
for x in (-2370,-2100,-1830):
    for y in (-350,350):
        block("Timbers", (x,y,190), (20,14,315), mats["Wood"])
for side in (-1,1):
    for row in range(7):
        xoff = 38 + row*72
        z = 420 + (225-xoff)*math.tan(math.radians(25)) + 13
        for col in range(9):
            y = -370 + col*92 + (12 if row%2 else 0)
            block("RoofTiles", (-2100+side*xoff,y,z), (80,88,8), mats["Roof"], unreal.Rotator(pitch=-side*25))
    block("Eaves", (-2100+side*474,0,315), (18,850,26), mats["Wood"])
block("Ridge", (-2100,0,533), (26,850,20), mats["Roof"])

rng = random.Random(20261225)
# Irregular clusters leave the farm volume and doorway clear.
for cx, cy in [(-950,175),(-450,-180),(500,180),(1800,-180),(-1300,700),(2500,1300)]:
    for _ in range(7):
        x,y = cx+rng.uniform(-100,100), cy+rng.uniform(-55,55)
        s = rng.uniform(.08,.27)
        instance("Gravel", "Rock"+str(rng.randrange(3)), mats["Stone"], (x,y,2), (s,s*rng.uniform(.7,1.3),s*.5), unreal.Rotator(yaw=rng.uniform(0,360)))
for x,y in [(-1050,350),(-750,-420),(-350,650),(2400,-650),(2500,900),(-2600,1400)]:
    instance("Rocks", "Rock"+str(rng.randrange(3)), mats["Stone"], (x,y,10), (1.1,.8,.65), unreal.Rotator(yaw=rng.uniform(0,360)))
    instance("SandPatches", "Rock1", sand, (x,y,-5), (3.1,2.1,.18), unreal.Rotator(yaw=rng.uniform(0,360)))
for _ in range(210):
    x,y = rng.uniform(-2850,2850), rng.uniform(-2350,2350)
    if (-2650<x<-1550 and abs(y)<550) or abs(y)<210 or abs(x)<210 or (200<x<2100 and -750<y<1350):
        continue
    tall = abs(y)>1450 or abs(x)>2450
    s = rng.uniform(.7,1.3)
    instance("MeadowGrass", "GrassTall" if tall else "GrassShort", mats["Leaf"], (x,y,0), (s,s,s), unreal.Rotator(yaw=rng.uniform(0,360)))

for (group, mesh, _), (meshname, material, transforms) in groups.items():
    a = spawn(scatter_class, (0,0,0), group)
    a.set_editor_property("mesh", meshes[meshname])
    a.set_editor_property("material", material)
    a.set_editor_property("instances", transforms)
    a.rebuild_instances()

if not unreal.EditorLoadingAndSavingUtils.save_map(world, PATH):
    raise RuntimeError("Map save failed")
unreal.log("B_DETAIL_MAP_SAVED groups=" + str(len(groups)))
