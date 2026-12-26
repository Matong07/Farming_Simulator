"""Run through -ExecCmds='py D:/Projects/DreamFarm/Tools/Unreal/playtest_environment.py'."""
import unreal
import time
import traceback

level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
unreal.EditorLoadingAndSavingUtils.load_map("/Game/DreamFarm/Maps/Farm_Blockout_A1")
phase = 0
deadline = time.monotonic() + 90
next_time = 0
door = None
handle = None
frames = []

def doorway_blocked(world):
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(-1450,0,150), unreal.Vector(-2000,0,150),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    return hit is not None and hit.to_tuple()[0]

def finish():
    level.editor_request_end_play()
    unreal.unregister_slate_post_tick_callback(handle)
    unreal.SystemLibrary.execute_console_command(editor.get_editor_world(), "QUIT_EDITOR")

def tick(delta):
    global phase, next_time, door
    try:
        now = time.monotonic()
        if now > deadline:
            unreal.log_error("B_PLAYTEST_TIMEOUT phase=" + str(phase))
            finish(); return
        if now < next_time: return
        if phase == 0:
            level.editor_request_begin_play()
            phase = 1; next_time = now + 2
            return
        world = editor.get_game_world()
        if not world: return
        if phase in (2,3):
            frames.append(unreal.GameplayStatics.get_world_delta_seconds(world))
        if phase == 1:
            pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
            controller = unreal.GameplayStatics.get_player_controller(world, 0)
            if not pawn or not controller: return
            doors = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.load_class(None,"/Script/DreamFarm.FarmDoor"))
            door = next(d for d in doors if d.get_actor_location().x > -2000)
            for x, y, expected in [(-1448,0,12),(-1550,0,30),(-2220,-560,86)]:
                hit = unreal.SystemLibrary.line_trace_single_for_objects(world, unreal.Vector(x,y,200), unreal.Vector(x,y,-50),
                    [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1], False, [], unreal.DrawDebugTrace.NONE, True)
                if not hit or abs(hit.to_tuple()[4].z - expected) > 3:
                    raise RuntimeError("Missing surface collision at {} {}: {}".format(x,y,str(hit.to_tuple() if hit else None)))
            pawn.set_actor_location(unreal.Vector(-1370,-150,120), False, False)
            controller.set_control_rotation(unreal.Rotator(pitch=-8,yaw=180))
            phase = 2; next_time = now + 3
        elif phase == 2:
            if not doorway_blocked(world): raise RuntimeError("Closed door did not block doorway trace")
            unreal.SystemLibrary.execute_console_command(world, "HighResShot 1")
            unreal.log("B_PLAYTEST_CLOSED " + str(door.get_door_state()))
            phase = 3; next_time = now + 3
        elif phase == 3:
            if not door.interact(): raise RuntimeError("Door did not accept opening")
            if door.interact(): raise RuntimeError("Door accepted spam")
            phase = 4; next_time = now + 2
        elif phase == 4:
            if "OPEN" not in str(door.get_door_state()).upper(): raise RuntimeError("Door failed to open " + str(door.get_door_state()))
            if doorway_blocked(world): raise RuntimeError("Open doorway still blocked")
            unreal.SystemLibrary.execute_console_command(world, "HighResShot 1")
            phase = 5; next_time = now + 3
        elif phase == 5:
            if not door.interact(): raise RuntimeError("Door did not accept closing")
            phase = 6; next_time = now + 2
        elif phase == 6:
            if "CLOSED" not in str(door.get_door_state()).upper(): raise RuntimeError("Door failed to close " + str(door.get_door_state()))
            pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
            controller = unreal.GameplayStatics.get_player_controller(world, 0)
            pawn.set_actor_location(unreal.Vector(700,300,120), False, False)
            controller.set_control_rotation(unreal.Rotator(pitch=-35,yaw=0))
            phase = 7; next_time = now + 3
        elif phase == 7:
            pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
            placement = pawn.get_component_by_class(unreal.load_class(None,"/Script/DreamFarm.FarmPlacementComponent"))
            tools = pawn.get_component_by_class(unreal.load_class(None,"/Script/DreamFarm.FarmToolComponent"))
            if not placement or not tools: raise RuntimeError("Missing farming components")
            if "VALID" not in str(placement.get_placement_result()).upper():
                raise RuntimeError("Farm placement not valid: " + str(placement.get_placement_result()))
            if not tools.use_tool(): raise RuntimeError("Hoe failed")
            tools.select_tool(unreal.FarmTool.WATERING_CAN)
            if not tools.use_tool(): raise RuntimeError("Water failed")
            soils = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.load_class(None,"/Script/DreamFarm.FarmSoil"))
            if not soils: raise RuntimeError("No soil created")
            phase = 8; next_time = now + 2
        elif phase == 8:
            unreal.SystemLibrary.execute_console_command(world, "HighResShot 1")
            phase = 9; next_time = now + 3
        elif phase == 9:
            pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
            pawn.set_actor_location(unreal.Vector(-1550,0,250),False,False)
            phase = 10; next_time = now + 3
        elif phase == 10:
            pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
            z = pawn.get_actor_location().z
            if abs(z - 126) > 5: raise RuntimeError("Character did not stand on step, Z=" + str(z))
            unreal.log("B_PLAYTEST_PASSED steps/prop collision, door open/close, farming placement/hoe/water")
            finish()
    except Exception:
        unreal.log_error("B_PLAYTEST_FAILED " + traceback.format_exc())
        finish()

handle = unreal.register_slate_post_tick_callback(tick)
