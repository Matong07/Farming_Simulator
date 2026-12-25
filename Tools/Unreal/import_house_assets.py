import unreal
from pathlib import Path

folder = Path(__file__).parent / "generated_house"
destination = "/Game/DreamFarm/Environment/Meshes/Architecture"
for source in sorted(folder.glob("*.obj")):
    path = destination + "/" + source.stem
    task = unreal.AssetImportTask()
    task.filename = str(source)
    task.destination_path = destination
    task.destination_name = source.stem
    task.automated = True
    task.replace_existing = True
    task.save = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    if not task.imported_object_paths:
        raise RuntimeError("Import failed: " + str(source))
    unreal.log("B_DETAIL_IMPORTED " + str(task.imported_object_paths))
unreal.log("B_DETAIL_IMPORT_COMPLETE")


