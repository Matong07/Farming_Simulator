import unreal
for cls in (unreal.LevelEditorSubsystem, unreal.UnrealEditorSubsystem, unreal.SystemLibrary, unreal.AutomationLibrary):
    unreal.log("PLAY_API " + cls.__name__ + " " + str([n for n in dir(cls) if any(k in n.lower() for k in ("play", "world", "screenshot", "console"))]))
