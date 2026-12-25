import unreal
paths = unreal.EditorAssetLibrary.list_assets("/Game/DreamFarm/Environment/Materials", recursive=True, include_folder=False)
for path in paths:
    mat = unreal.load_asset(path)
    if not isinstance(mat, unreal.Material): continue
    mat.set_editor_property("used_with_instanced_static_meshes", True)
    mat.set_editor_property("used_with_nanite", True)
    unreal.MaterialEditingLibrary.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
unreal.log("BUGFIX_MATERIAL_USAGE_SAVED")
