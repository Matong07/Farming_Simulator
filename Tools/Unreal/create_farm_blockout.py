"""Run inside Unreal Editor with PythonScriptPlugin and EditorScriptingUtilities.
Creates new A1 assets only. Existing assets are never overwritten.
"""
import unreal

ROOT = "/Game/DreamFarm"
MAP = ROOT + "/Maps/Farm_Blockout_A1"
MATERIAL_DIR = ROOT + "/Environment/Materials/A1"
assets = unreal.EditorAssetLibrary
for path in [MAP] + [MATERIAL_DIR + "/M_A1_" + name for name in
                     ("Grass", "Earth", "Wood", "Roof", "Plaster", "Stone", "Leaf", "Door")]:
    if assets.does_asset_exist(path):
        raise RuntimeError("Refusing to overwrite existing asset: " + path)

tools = unreal.AssetToolsHelpers.get_asset_tools()
colors = {
    "Grass": (0.19, 0.42, 0.10), "Earth": (0.32, 0.16, 0.065),
    "Wood": (0.48, 0.25, 0.10), "Roof": (0.26, 0.095, 0.045),
    "Plaster": (0.76, 0.56, 0.30), "Stone": (0.30, 0.32, 0.29),
    "Leaf": (0.12, 0.34, 0.07), "Door": (0.23, 0.105, 0.045),
}
materials = {}
for name, rgb in colors.items():
    mat = tools.create_asset("M_A1_" + name, MATERIAL_DIR, unreal.Material, unreal.MaterialFactoryNew())
    if not mat:
        raise RuntimeError("Could not create material " + name)
    color = unreal.MaterialEditingLibrary.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -300, 0)
    color.set_editor_property("constant", unreal.LinearColor(*rgb, 1.0))
    unreal.MaterialEditingLibrary.connect_material_property(color, "", unreal.MaterialProperty.MP_BASE_COLOR)
    rough = unreal.MaterialEditingLibrary.create_material_expression(mat, unreal.MaterialExpressionConstant, -300, 180)
    rough.set_editor_property("r", 0.85)
    unreal.MaterialEditingLibrary.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    unreal.MaterialEditingLibrary.recompile_material(mat)
    assets.save_loaded_asset(mat)
    materials[name] = mat

world = unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
if not world:
    raise RuntimeError("Could not create blank map")
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
shapes = {name: unreal.load_asset("/Engine/BasicShapes/" + name) for name in ("Cube", "Cylinder", "Sphere")}
if not all(shapes.values()):
    raise RuntimeError("Missing engine basic shapes")

def spawn(cls, xyz, rot=None, label=None, folder=None):
    actor = actors.spawn_actor_from_class(cls, unreal.Vector(*xyz), rot or unreal.Rotator())
    if not actor:
        raise RuntimeError("Failed to spawn " + str(cls))
    if label:
        actor.set_actor_label(label)
    if folder:
        actor.set_folder_path(folder)
    return actor

def shape(kind, xyz, scale, material, label, folder, rotation=None):
    actor = spawn(unreal.StaticMeshActor, xyz, rotation, label, folder)
    mesh = actor.static_mesh_component
    mesh.set_static_mesh(shapes[kind])
    mesh.set_material(0, materials[material])
    actor.set_actor_scale3d(unreal.Vector(*scale))
    return actor

# Unreal basic cube is 100 cm per side. Ground top is at Z=0.
shape("Cube", (0, 0, -20), (60, 50, 0.4), "Grass", "Ground", "A1/Terrain")
shape("Cube", (-1000, 0, 1), (18, 2.8, 0.02), "Earth", "Main_Path", "A1/Paths")
shape("Cube", (0, 0, 1), (2.8, 15, 0.02), "Earth", "Cross_Path", "A1/Paths")

# House west of the path, with two pitched roof pieces.
shape("Cube", (-2100, 0, 15), (9, 8, 0.3), "Stone", "House_Foundation", "A1/House")
shape("Cube", (-2100, 0, 185), (8, 7, 3.2), "Plaster", "House_Walls", "A1/House")
for side in (-1, 1):
    shape("Cube", (-2100 + side * 225, 0, 420), (5.5, 8.4, 0.22), "Roof", "Roof_" + str(side), "A1/House", unreal.Rotator(pitch=-side * 25))
shape("Cube", (-1690, 0, 125), (0.15, 1.5, 2.5), "Door", "Front_Door", "A1/House")
for y in (-230, 230):
    shape("Cube", (-1690, y, 210), (0.16, 1.35, 1.2), "Wood", "Window_Frame", "A1/House")
    shape("Cube", (-1680, y, 210), (0.17, 1.1, 0.95), "Stone", "Window_Inset", "A1/House")

# Farmable area is placed directly on the clear ground east of the path.
area_class = unreal.load_class(None, "/Script/DreamFarm.FarmableArea")
if not area_class:
    raise RuntimeError("DreamFarm C++ module is not loaded")
area = spawn(area_class, (1150, 300, 0), label="Farmable_A1", folder="A1/Farming")
area.set_actor_scale3d(unreal.Vector(1.8, 2.0, 0.7))

# Fence runs along the far edge, leaving the approach open.
for x in range(200, 2301, 300):
    shape("Cube", (x, 1500, 65), (0.23, 0.23, 1.3), "Wood", "Fence_Post", "A1/Fence")
for z in (45, 95):
    shape("Cube", (1250, 1500, z), (21.2, 0.15, 0.18), "Wood", "Fence_Rail", "A1/Fence")

# Simple tree silhouettes, kept outside the farming volume.
for i, (x, y) in enumerate([(-2650, 950), (-2550, -1000), (-1300, 1400),
                             (-1100, -1450), (400, 2050), (1300, 2100), (2350, 1950),
                             (2650, -900), (2700, 300)]):
    shape("Cylinder", (x, y, 115), (0.45, 0.45, 2.3), "Wood", "Trunk_" + str(i), "A1/Trees")
    shape("Sphere", (x, y, 300), (2.7, 2.7, 3.2), "Leaf", "Canopy_" + str(i), "A1/Trees")

sun = spawn(unreal.DirectionalLight, (0, 0, 1800), unreal.Rotator(pitch=-48, yaw=-35), "Sun", "A1/Lighting")
sun.light_component.set_editor_property("intensity", 6.0)
sun.light_component.set_editor_property("light_color", unreal.Color(255, 231, 190))
sun.light_component.set_editor_property("atmosphere_sun_light", True)
spawn(unreal.SkyAtmosphere, (0, 0, 0), label="Sky_Atmosphere", folder="A1/Lighting")
sky = spawn(unreal.SkyLight, (0, 0, 1200), label="Sky_Light", folder="A1/Lighting")
sky.light_component.set_editor_property("real_time_capture", True)
spawn(unreal.PlayerStart, (-1200, -300, 120), unreal.Rotator(yaw=0), "Player_Start", "A1/Gameplay")

if not unreal.EditorLoadingAndSavingUtils.save_map(world, MAP):
    raise RuntimeError("Map save failed")
unreal.log("DREAMFARM_A1_COMPLETE " + MAP)
