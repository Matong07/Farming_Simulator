import unreal

path = "/Game/DreamFarm/Maps/Farm_Blockout_A1"
if not unreal.EditorLoadingAndSavingUtils.load_map(path):
    raise RuntimeError("Could not load current farm map")
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
for actor in sorted(actors, key=lambda a: a.get_actor_label()):
    mesh = actor.get_component_by_class(unreal.StaticMeshComponent)
    asset = mesh.get_editor_property("static_mesh") if mesh else None
    material = mesh.get_material(0) if mesh else None
    collision = str(mesh.get_collision_enabled()) if mesh else "n/a"
    unreal.log("B0_ACTOR | {} | {} | {} | {} | collision={} | location={}".format(
        actor.get_actor_label(), actor.get_class().get_name(),
        asset.get_path_name() if asset else "-", material.get_path_name() if material else "-",
        collision, actor.get_actor_location()))
unreal.log("B0_AUDIT_COMPLETE count=" + str(len(actors)))
