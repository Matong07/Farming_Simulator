import unreal
import random

path = "/Game/DreamFarm/Maps/Farm_Blockout_A1"
world = unreal.EditorLoadingAndSavingUtils.load_map(path)
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = sub.get_all_level_actors()
if any(a.get_actor_label().startswith("B_FINISH_") for a in actors):
    raise RuntimeError("Finish pass already applied")

def material(name, lo, hi, roughness, metallic=0, scale=.03):
    folder = "/Game/DreamFarm/Environment/Materials/Detail"
    mat = unreal.load_asset(folder + "/M_B_" + name)
    if mat: return mat
    mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_B_"+name, folder, unreal.Material, unreal.MaterialFactoryNew())
    lib = unreal.MaterialEditingLibrary
    noise = lib.create_material_expression(mat, unreal.MaterialExpressionNoise, -600, 0)
    noise.set_editor_property("scale", scale)
    colors = []
    for i, rgb in enumerate((lo,hi)):
        c = lib.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -600, 200+i*150)
        c.set_editor_property("constant", unreal.LinearColor(*rgb,1))
        colors.append(c)
    mix = lib.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, -250, 0)
    lib.connect_material_expressions(colors[0], "", mix, "A")
    lib.connect_material_expressions(colors[1], "", mix, "B")
    lib.connect_material_expressions(noise, "", mix, "Alpha")
    lib.connect_material_property(mix, "", unreal.MaterialProperty.MP_BASE_COLOR)
    for i, (value, prop) in enumerate(((roughness, unreal.MaterialProperty.MP_ROUGHNESS), (metallic, unreal.MaterialProperty.MP_METALLIC))):
        c = lib.create_material_expression(mat, unreal.MaterialExpressionConstant, -250, 200+i*100)
        c.set_editor_property("r", value)
        lib.connect_material_property(c, "", prop)
    lib.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    return mat

wood = material("Timber", (.25,.105,.035), (.52,.28,.11), .72, scale=.045)
roof = material("ClayTile", (.19,.055,.025), (.42,.16,.065), .84, scale=.06)
glass = material("WindowGlass", (.055,.14,.17), (.12,.25,.27), .20, .25, .02)
metal = material("Iron", (.065,.07,.065), (.13,.14,.12), .42, .75, .08)
for a in actors:
    label = a.get_actor_label()
    if label in ("Window_Inset",):
        a.get_component_by_class(unreal.StaticMeshComponent).set_material(0, glass)
    if label.startswith("B_DETAIL_"):
        comp = a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
        if comp:
            if any(n in label for n in ("Joinery", "DoorFrame", "Sills", "WindowBars", "Timbers", "Eaves")):
                a.set_editor_property("material", wood); a.rebuild_instances()
            if any(n in label for n in ("RoofTiles", "Ridge")):
                a.set_editor_property("material", roof); a.rebuild_instances()
        if label == "B_DETAIL_InteractiveDoor":
            for c in a.get_components_by_class(unreal.StaticMeshComponent):
                c.set_material(0, metal if "Handle" in c.get_name() else wood)

groups = {"Wood": [], "Iron": [], "Stone": []}
def box(kind, loc, size, yaw=0):
    groups[kind].append(unreal.Transform(location=unreal.Vector(*loc), rotation=unreal.Rotator(yaw=yaw), scale=unreal.Vector(*[s/100 for s in size])))

# Crates beside the house, leaving the entrance and path clear.
for x,y in [(-2220,-560),(-2370,-565),(-2450,520)]:
    box("Wood", (x,y,43), (105,85,86))
    for z in (15,70):
        box("Wood", (x,y-45,z), (112,8,12))
        box("Wood", (x+55,y,z), (8,92,12))
    for dx in (-43,43):
        box("Iron", (x+dx,y-49,43), (5,4,7))
# Garden bench and signpost.
for y in (-720,-920):
    box("Wood", (-1800,y,24), (24,24,48))
for x in (-1830,-1800,-1770):
    box("Wood", (x,-820,52), (24,250,12))
box("Wood", (-1300,260,75), (18,18,150))
box("Wood", (-1290,260,140), (18,100,48))
box("Stone", (-1290,260,10), (46,46,20))
mesh = unreal.load_asset("/Game/DreamFarm/Environment/Meshes/Details/SM_A1_ChamferBlock")
stone = unreal.load_asset("/Game/DreamFarm/Environment/Materials/A1/M_A1_Stone")
for kind, mat in (("Wood",wood),("Iron",metal),("Stone",stone)):
    a = sub.spawn_actor_from_class(unreal.load_class(None,"/Script/DreamFarm.FarmSceneryInstances"), unreal.Vector())
    a.set_actor_label("B_FINISH_Props_"+kind)
    a.set_folder_path("Environment/Props")
    a.set_editor_property("mesh", mesh)
    a.set_editor_property("material", mat)
    a.set_editor_property("instances", groups[kind])
    a.rebuild_instances()

# Cluster additional grass along the edges, keeping the path and farm clear.
rng = random.Random(926)
grassmat = unreal.load_asset("/Game/DreamFarm/Environment/Materials/A1/M_A1_Leaf")
for kind in ("Short", "Tall"):
    transforms = []
    for _ in range(45):
        cx, cy = rng.uniform(-2800,2800), rng.uniform(-2200,2200)
        if kind == "Tall" and abs(cy) < 1400 and abs(cx) < 2300: continue
        for _ in range(rng.randint(4,9)):
            x,y = cx+rng.uniform(-110,110), cy+rng.uniform(-110,110)
            if abs(x)>2900 or abs(y)>2400 or abs(x)<200 or abs(y)<210: continue
            if -2700<x<-1400 and abs(y)<1050: continue
            if 150<x<2150 and -800<y<1400: continue
            s = rng.uniform(.65,1.2)
            transforms.append(unreal.Transform(location=unreal.Vector(x,y,0), rotation=unreal.Rotator(yaw=rng.uniform(0,360)), scale=unreal.Vector(s,s,s)))
    a = sub.spawn_actor_from_class(unreal.load_class(None,"/Script/DreamFarm.FarmSceneryInstances"), unreal.Vector())
    a.set_actor_label("B_FINISH_Grass"+kind)
    a.set_folder_path("Environment/Vegetation")
    a.set_editor_property("mesh", unreal.load_asset("/Game/DreamFarm/Environment/Meshes/Details/SM_A1_Grass"+kind))
    a.set_editor_property("material", grassmat)
    a.set_editor_property("instances", transforms)
    a.rebuild_instances()
if not unreal.EditorLoadingAndSavingUtils.save_map(world, path): raise RuntimeError("Save failed")
unreal.log("B_FINISH_SAVED")
