"""Correct the two roof slopes in the existing A1 map."""
import unreal

path = "/Game/DreamFarm/Maps/Farm_Blockout_A1"
world = unreal.EditorLoadingAndSavingUtils.load_map(path)
if not world:
    raise RuntimeError("Could not load A1 map")
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
roof = {a.get_actor_label(): a for a in actors if a.get_actor_label() in ("Roof_-1", "Roof_1")}
if len(roof) != 2:
    raise RuntimeError("Expected both roof pieces; map unchanged")
for side in (-1, 1):
    roof["Roof_" + str(side)].set_actor_rotation(unreal.Rotator(pitch=-side * 25), False)
if not unreal.EditorLoadingAndSavingUtils.save_map(world, path):
    raise RuntimeError("Could not save corrected map")
unreal.log("DREAMFARM_ROOF_FIXED")
