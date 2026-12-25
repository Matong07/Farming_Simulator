import unreal
import random
import math

path = "/Game/DreamFarm/Maps/Farm_Blockout_A1"
world = unreal.EditorLoadingAndSavingUtils.load_map(path)
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = sub.get_all_level_actors()
if any(a.get_actor_label() == "B_POLISH_Hills" for a in actors):
    raise RuntimeError("Polish already applied")

def soften(path, color, roughness, metallic=0, variation=.012, scale=.008):
    mat = unreal.load_asset(path)
    if not mat: raise RuntimeError("Missing material " + path)
    lib = unreal.MaterialEditingLibrary
    lib.delete_all_material_expressions(mat)
    noise = lib.create_material_expression(mat, unreal.MaterialExpressionNoise, -800, 0)
    noise.set_editor_property("scale", scale)
    noise.set_editor_property("levels", 2)
    amount = lib.create_material_expression(mat, unreal.MaterialExpressionConstant, -800, 180)
    amount.set_editor_property("r", variation)
    mult = lib.create_material_expression(mat, unreal.MaterialExpressionMultiply, -550, 0)
    lib.connect_material_expressions(noise, "", mult, "A")
    lib.connect_material_expressions(amount, "", mult, "B")
    base = lib.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -550, 200)
    base.set_editor_property("constant", unreal.LinearColor(*color,1))
    add = lib.create_material_expression(mat, unreal.MaterialExpressionAdd, -250, 0)
    lib.connect_material_expressions(base, "", add, "A")
    lib.connect_material_expressions(mult, "", add, "B")
    lib.connect_material_property(add, "", unreal.MaterialProperty.MP_BASE_COLOR)
    for i,(v,p) in enumerate(((roughness,unreal.MaterialProperty.MP_ROUGHNESS),(metallic,unreal.MaterialProperty.MP_METALLIC))):
        c = lib.create_material_expression(mat, unreal.MaterialExpressionConstant, -250, 200+i*100)
        c.set_editor_property("r", v)
        lib.connect_material_property(c, "", p)
    lib.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)

a = "/Game/DreamFarm/Environment/Materials/A1/M_A1_"
b = "/Game/DreamFarm/Environment/Materials/Detail/M_B_"
for name,color,rough in [("Grass",(.19,.32,.075),.9),("Earth",(.29,.15,.065),.92),
                        ("Leaf",(.13,.29,.065),.87),("Wood",(.34,.17,.065),.75),
                        ("Roof",(.29,.085,.036),.83),("Plaster",(.67,.48,.25),.9),
                        ("Stone",(.29,.28,.23),.88),("Door",(.24,.11,.045),.8)]:
    soften(a+name,color,rough)
for name,color,rough,metal in [("Meadow",(.19,.32,.075),.9,0),("Earth",(.29,.15,.065),.92,0),
    ("Sand",(.49,.34,.17),.92,0),("Timber",(.34,.17,.065),.75,0),
    ("ClayTile",(.30,.10,.045),.82,0),("WindowGlass",(.07,.17,.20),.2,.25),
    ("Iron",(.07,.075,.065),.42,.75)]:
    soften(b+name,color,rough,metal)

def scenery(label, mesh, mat, transforms):
    actor = sub.spawn_actor_from_class(unreal.load_class(None,"/Script/DreamFarm.FarmSceneryInstances"), unreal.Vector())
    actor.set_actor_label(label)
    actor.set_folder_path("Environment/Background")
    actor.set_editor_property("mesh",unreal.load_asset(mesh))
    actor.set_editor_property("material",unreal.load_asset(mat))
    actor.set_editor_property("instances",transforms)
    actor.rebuild_instances()

rng = random.Random(26)
lobes = []
for tree in (a for a in actors if a.get_actor_label().startswith("Canopy_")):
    loc = tree.get_actor_location()
    for i in range(3):
        ang = i*math.tau/3 + rng.uniform(-.3,.3)
        lobes.append(unreal.Transform(location=unreal.Vector(loc.x+math.cos(ang)*85,loc.y+math.sin(ang)*85,loc.z+rng.uniform(-45,35)),
            rotation=unreal.Rotator(yaw=rng.uniform(0,360)), scale=unreal.Vector(1.35,1.35,1.5)))
scenery("B_POLISH_Canopies", "/Engine/BasicShapes/Sphere", a+"Leaf", lobes)
hills = []
for i in range(24):
    ang = i*math.tau/24
    hills.append(unreal.Transform(location=unreal.Vector(math.cos(ang)*6200,math.sin(ang)*5500,-220),
        rotation=unreal.Rotator(yaw=rng.uniform(0,360)), scale=unreal.Vector(rng.uniform(35,60),rng.uniform(35,60),rng.uniform(12,26))))
scenery("B_POLISH_Hills", "/Engine/BasicShapes/Sphere", a+"Leaf", hills)
if not unreal.EditorLoadingAndSavingUtils.save_map(world,path): raise RuntimeError("Save failed")
unreal.log("B_POLISH_SAVED")
