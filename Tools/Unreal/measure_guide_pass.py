import unreal as u
import time, math, traceback
u.EditorLoadingAndSavingUtils.load_map("/Game/DreamFarm/Maps/Farm_Blockout_A1")
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
phase=0
due=0
deadline=time.monotonic()+100
samples=[]
start=0
groups=[]
def finish():
    level.editor_request_end_play()
    u.unregister_slate_post_tick_callback(handle)
    u.SystemLibrary.execute_console_command(editor.get_editor_world(),"QUIT_EDITOR")
def tick(dt):
    global phase,due,start,groups,samples
    try:
        now=time.monotonic()
        if now>deadline: raise RuntimeError("Timeout")
        if phase in (3,5): samples.append(dt)
        if now<due: return
        if phase==0:
            level.editor_request_begin_play(); phase=1; due=now+3; return
        world=editor.get_game_world()
        if not world: return
        pawn=u.GameplayStatics.get_player_pawn(world,0)
        pc=u.GameplayStatics.get_player_controller(world,0)
        if not pawn or not pc: return
        if phase==1:
            pawn.set_actor_location(u.Vector(-1100,-700,130),False,False)
            pc.set_control_rotation(u.Rotator(pitch=-5,yaw=145))
            groups=[a for a in u.GameplayStatics.get_all_actors_of_class(world,u.load_class(None,"/Script/DreamFarm.FarmSceneryInstances")) if a.get_actor_label().startswith("GUIDE_")]
            count=sum(a.get_component_by_class(u.HierarchicalInstancedStaticMeshComponent).get_instance_count() for a in groups)
            u.log("GUIDE_METRICS added_groups={} instances={}".format(len(groups),count))
            for a in groups: a.set_actor_hidden_in_game(True)
            phase=2; due=now+2
        elif phase==2:
            samples=[]; phase=3; due=now+5
        elif phase==3:
            u.log("GUIDE_METRICS hidden_added mean_fps={:.1f} frames={}".format(len(samples)/sum(samples),len(samples)))
            for a in groups: a.set_actor_hidden_in_game(False)
            phase=4; due=now+2
        elif phase==4:
            samples=[]; phase=5; due=now+5
        elif phase==5:
            u.log("GUIDE_METRICS visible_added mean_fps={:.1f} frames={}".format(len(samples)/sum(samples),len(samples)))
            u.SystemLibrary.execute_console_command(world,"HighResShot 1")
            for x,y in [(700,300),(-1100,320),(-700,-330),(-300,600),(2100,1200)]:
                hit=u.SystemLibrary.line_trace_single(world,u.Vector(x,y,400),u.Vector(x,y,-100),u.TraceTypeQuery.TRACE_TYPE_QUERY1,False,[],u.DrawDebugTrace.NONE,True)
                if not hit or not hit.to_tuple()[0]: raise RuntimeError("Trace failed at "+str((x,y)))
                u.log("GUIDE_METRICS trace {} {} z={}".format(x,y,hit.to_tuple()[4].z))
            phase=6; due=now+3
        elif phase==6:
            u.log("GUIDE_METRICS_COMPLETE"); finish()
    except Exception:
        u.log_error("GUIDE_METRICS_FAILED "+traceback.format_exc()); finish()
handle=u.register_slate_post_tick_callback(tick)
