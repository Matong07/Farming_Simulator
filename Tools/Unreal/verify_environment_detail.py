import unreal

path = "/Game/DreamFarm/Maps/Farm_Blockout_A1"
world = unreal.EditorLoadingAndSavingUtils.load_map(path)
if not world:
    raise RuntimeError("Map load failed")
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
doors = [a for a in actors if a.get_class().get_name() == "FarmDoor"]
groups = [a for a in actors if a.get_class().get_name() == "FarmSceneryInstances"]
if len(doors) != 1 or not groups:
    raise RuntimeError("Missing door or scenery instances")
total = 0
for a in groups:
    component = a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    count = component.get_instance_count()
    total += count
    if "RoofTiles" in a.get_actor_label():
        unreal.log("B_QA_ROOF_MATERIAL " + str(component.get_material(0)))
    unreal.log("B_QA_GROUP {} count={} visibility={}".format(a.get_actor_label(), count, component.get_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY)))
for x, y in [(700,300),(1200,600),(1700,900),(-900,0),(-500,500)]:
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x,y,500), unreal.Vector(x,y,-100),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    result = hit.to_tuple()
    if not result[0]: raise RuntimeError("Ground trace missed")
    unreal.log("B_QA_TRACE {} {} blocking={} details={}".format(x,y,result[0],str(result[1:6])))
unreal.log("B_QA_MAP_LOADED doors={} groups={} instances={}".format(len(doors),len(groups),total))
