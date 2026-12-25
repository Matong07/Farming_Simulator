import unreal as u
import time, math, traceback
u.EditorLoadingAndSavingUtils.load_map("/Game/DreamFarm/Maps/Farm_Blockout_A1")
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
phase=0
due=0
deadline=time.monotonic()+90
views=[(-1100,700),(-1100,-700),(-3150,-650)]
def finish():
    level.editor_request_end_play()
    u.unregister_slate_post_tick_callback(handle)
    u.SystemLibrary.execute_console_command(editor.get_editor_world(),"QUIT_EDITOR")
def tick(dt):
    global phase,due
    try:
        now=time.monotonic()
        if now>deadline: raise RuntimeError("Timeout")
        if now<due: return
        if phase==0:
            level.editor_request_begin_play(); phase=1; due=now+3; return
        world=editor.get_game_world()
        if not world: return
        pawn=u.GameplayStatics.get_player_pawn(world,0)
        pc=u.GameplayStatics.get_player_controller(world,0)
        if not pawn or not pc: return
        if phase>len(views)*2:
            u.log("REF_CAPTURE_COMPLETE"); finish(); return
        if phase%2==1:
            i=(phase-1)//2
            x,y=views[i]
            pawn.set_actor_location(u.Vector(x,y,130),False,False)
            yaw=math.degrees(math.atan2(-y,-2100-x))
            pc.set_control_rotation(u.Rotator(pitch=-5,yaw=yaw))
            phase+=1; due=now+3
        else:
            u.SystemLibrary.execute_console_command(world,"HighResShot 1")
            phase+=1; due=now+3
    except Exception:
        u.log_error(traceback.format_exc()); finish()
handle=u.register_slate_post_tick_callback(tick)
