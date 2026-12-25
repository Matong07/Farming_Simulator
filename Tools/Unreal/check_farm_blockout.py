"""Read-only checks for the saved A1 map in Unreal Editor."""
import unreal

path = "/Game/DreamFarm/Maps/Farm_Blockout_A1"
if not unreal.EditorLoadingAndSavingUtils.load_map(path):
    raise RuntimeError("Could not load " + path)
subsystem = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = subsystem.get_all_level_actors()
labels = [actor.get_actor_label() for actor in actors]
for required in ("Ground", "House_Foundation", "House_Walls", "Main_Path", "Farmable_A1", "Sun", "Sky_Atmosphere", "Sky_Light", "Player_Start"):
    if required not in labels:
        raise RuntimeError("Missing actor " + required)
unreal.log("DREAMFARM_A1_CHECK_PASSED actors=" + str(len(actors)))
