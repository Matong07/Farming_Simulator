import unreal as u
w=u.EditorLoadingAndSavingUtils.load_map("/Game/DreamFarm/Maps/Farm_Blockout_A1")
s=u.get_editor_subsystem(u.EditorActorSubsystem)
for a in s.get_all_level_actors():
    if a.get_actor_label() in ("REF_HipRoof","B_DETAIL_InteractiveDoor"):
        for c in a.get_components_by_class(u.StaticMeshComponent):
            u.log("REF_INSPECT "+a.get_actor_label()+" "+c.get_name()+" mesh="+str(c.get_editor_property("static_mesh"))+" mats="+str([c.get_material(i) for i in range(c.get_num_materials())]))
for n in ("SM_Farm_TerracottaHipRoof","SM_Farm_LeafCluster"):
    m=u.load_asset("/Game/DreamFarm/Environment/Meshes/Architecture/"+n)
    u.log("REF_BOUNDS "+n+" "+str(m.get_bounding_box())+" slots "+str(m.get_editor_property("static_materials")))
