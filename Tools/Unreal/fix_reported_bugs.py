import unreal

path = "/Game/DreamFarm/Maps/Farm_Blockout_A1"
world = unreal.EditorLoadingAndSavingUtils.load_map(path)
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = sub.get_all_level_actors()
if any(a.get_actor_label().startswith("BUGFIX_") for a in actors):
    raise RuntimeError("Bug fixes already applied")

def label(name):
    return [a for a in actors if a and a.get_actor_label() == name]

def transform(loc, size):
    return unreal.Transform(location=unreal.Vector(*loc), rotation=unreal.Rotator(), scale=unreal.Vector(*[v/100 for v in size]))

cube = unreal.load_asset("/Engine/BasicShapes/Cube")
plaster = unreal.load_asset("/Game/DreamFarm/Environment/Materials/A1/M_A1_Plaster")
def wall(loc, size):
    a = sub.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*loc))
    a.set_actor_label("BUGFIX_WindowWall")
    a.set_folder_path("Environment/House")
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    c.set_static_mesh(cube); c.set_material(0, plaster)
    a.set_actor_scale3d(unreal.Vector(*[v/100 for v in size]))

# Replace the solid front panels with wall sections around real window openings.
fronts = label("B_DETAIL_FrontWall")
if len(fronts) != 2: raise RuntimeError("Expected two front wall panels")
for a in fronts:
    y = a.get_actor_location().y
    center = -230 if y < 0 else 230
    low, high = (-350,-85) if y < 0 else (85,350)
    a.set_actor_location(unreal.Vector(-1720,(low+high)/2,95),False,False)
    a.set_actor_scale3d(unreal.Vector(.4,(high-low)/100,1.4))
    wall((-1720,(low+high)/2,300),(40,high-low,90))
    for lo,hi in ((low,center-50),(center+50,high)):
        wall((-1720,(lo+hi)/2,210),(40,hi-lo,90))

for a in label("Window_Frame"): sub.destroy_actor(a)

glass_path = "/Game/DreamFarm/Environment/Materials/Detail/M_B_TransparentGlass"
glass = unreal.load_asset(glass_path)
if not glass:
    glass = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_B_TransparentGlass", "/Game/DreamFarm/Environment/Materials/Detail", unreal.Material, unreal.MaterialFactoryNew())
    glass.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    glass.set_editor_property("two_sided", True)
    lib = unreal.MaterialEditingLibrary
    for i,(value,prop) in enumerate(((unreal.LinearColor(.12,.27,.30,1),unreal.MaterialProperty.MP_BASE_COLOR),
        (.22,unreal.MaterialProperty.MP_OPACITY),(.16,unreal.MaterialProperty.MP_ROUGHNESS))):
        cls = unreal.MaterialExpressionConstant3Vector if i == 0 else unreal.MaterialExpressionConstant
        node = lib.create_material_expression(glass,cls,-300,i*150)
        node.set_editor_property("constant",value) if i == 0 else node.set_editor_property("r",value)
        lib.connect_material_property(node,"",prop)
    lib.recompile_material(glass)
    unreal.EditorAssetLibrary.save_loaded_asset(glass)
for a in label("Window_Inset"):
    y = -230 if a.get_actor_location().y < 0 else 230
    a.set_actor_location(unreal.Vector(-1698,y,210),False,False)
    a.set_actor_scale3d(unreal.Vector(.02,1,.9))
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    c.set_material(0,glass)
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)

def replace_instances(name, values):
    matches = label(name)
    if len(matches) != 1: raise RuntimeError("Missing group " + name)
    matches[0].set_editor_property("instances",values)
    matches[0].rebuild_instances()

frames, sills, doorframe = [], [], []
for y in (-230,230):
    for dy in (-52,52): frames.append(transform((-1695,y+dy,210),(7,4,98)))
    for z in (163,257): frames.append(transform((-1695,y,z),(7,108,4)))
    frames.append(transform((-1694,y,210),(5,3,90)))
    frames.append(transform((-1694,y,210),(5,100,3)))
    sills.append(transform((-1692,y,160),(16,114,5)))
for y in (-77,77): doorframe.append(transform((-1696,y,154),(8,8,250)))
doorframe.append(transform((-1696,0,280),(8,162,8)))
replace_instances("B_DETAIL_WindowBars",frames)
replace_instances("B_DETAIL_Sills",sills)
replace_instances("B_DETAIL_DoorFrame",doorframe)
lintel = label("B_DETAIL_Lintel")[0]
lintel.set_actor_location(unreal.Vector(-1720,0,312.5),False,False)
lintel.set_actor_scale3d(unreal.Vector(.4,1.7,.65))
door = label("B_DETAIL_InteractiveDoor")[0]
door.set_actor_location(unreal.Vector(-1695,-70,30),False,False)
door.set_editor_property("width",140.0)
door.set_editor_property("thickness",8.0)

# Simple hidden box collision follows the visible instances.
for a in actors:
    if not a: continue
    n = a.get_actor_label()
    if n in ("B_DETAIL_Steps","B_DETAIL_Joinery","B_DETAIL_Timbers","B_FINISH_Props_Wood","B_FINISH_Props_Stone","B_DETAIL_Rocks"):
        a.set_editor_property("block_players",True)
        a.rebuild_instances()
if not unreal.EditorLoadingAndSavingUtils.save_map(world,path): raise RuntimeError("Save failed")
unreal.log("BUGFIX_MAP_SAVED")
