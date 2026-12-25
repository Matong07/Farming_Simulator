import unreal as u
path="/Game/DreamFarm/Maps/Farm_Blockout_A1"
w=u.EditorLoadingAndSavingUtils.load_map(path)
directory="/Game/DreamFarm/Environment/Materials/Reference"
lib=u.MaterialEditingLibrary
m=u.load_asset(directory+"/M_Ref_MatteClay")
if not m:
    m=u.AssetToolsHelpers.get_asset_tools().create_asset("M_Ref_MatteClay",directory,u.Material,u.MaterialFactoryNew())
    m.set_editor_property("used_with_nanite",True)
    for i,(value,prop) in enumerate(((u.LinearColor(.34,.065,.022,1),u.MaterialProperty.MP_BASE_COLOR),
            (.95,u.MaterialProperty.MP_ROUGHNESS),(0.,u.MaterialProperty.MP_SPECULAR))):
        node=lib.create_material_expression(m,u.MaterialExpressionConstant3Vector if i==0 else u.MaterialExpressionConstant,-400,i*160)
        node.set_editor_property("constant",value) if i==0 else node.set_editor_property("r",value)
        lib.connect_material_property(node,"",prop)
    lib.recompile_material(m)
    u.EditorAssetLibrary.save_loaded_asset(m)
s=u.get_editor_subsystem(u.EditorActorSubsystem)
for a in s.get_all_level_actors():
    if a.get_actor_label()=="REF_HipRoof":
        a.get_component_by_class(u.StaticMeshComponent).set_material(0,m)
if not u.EditorLoadingAndSavingUtils.save_map(w,path): raise RuntimeError("Save failed")
u.log("REF_MATTE_CLAY_SAVED")
