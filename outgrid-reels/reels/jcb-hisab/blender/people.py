"""Rocketbox avatars (MIT) with Rocketbox motion clips retargeted 1:1 (same Bip01 skeleton)."""
from lib import *
P = os.path.join(AS, 'people'); ACT = {}
def _mats(o, who, rough=.62):
    for sl in o.material_slots:
        n0 = (sl.material.name if sl.material else '').lower()
        part = next((p for p in ('head', 'helmet', 'opacity', 'hair', 'body') if p in n0), 'body')
        def f(part=part):
            n = N(who+part); v = n.coord('UV'); fn = f'{P}/{who}/{part}_color'
            if part == 'opacity' or not os.path.exists(fn+'.jpg'):
                t = n.tex(fn+'.png', v); n.p(Base_Color=t.outputs[0], Alpha=t.outputs[1], Roughness=.7); return n.m
            t = n.tex(fn+'.jpg', v); n.p(Base_Color=t.outputs[0], Roughness=.48 if part == 'head' else (.3 if part == 'helmet' else rough), Specular_IOR_Level=.35)
            if os.path.exists(f'{P}/{who}/{part}_normal.jpg'): n.p(Normal=n.nmap(n.tex(f'{P}/{who}/{part}_normal.jpg', v, False).outputs[0], .9))
            if part == 'head': n.p(Subsurface_Weight=0.0)
            return n.m
        sl.material = mat(('ppl', who, part), f)
def imp(path, **kw):
    before = set(D().objects); acts = set(D().actions); bpy.ops.import_scene.fbx(filepath=path, **kw)
    return [o for o in D().objects if o not in before], [a for a in D().actions if a not in acts]
def person(who, clip, loc=(0,0,0), rot=0, start=1, offset=0, scale=1.0, speed=1.0):
    objs, acts = imp(f'{P}/{who}/{who}.fbx', use_anim=False)
    arm = next(o for o in objs if o.type == 'ARMATURE')
    for o in objs:
        if o.type == 'MESH':
            _mats(o, who); o.data.polygons.foreach_set('use_smooth', [True]*len(o.data.polygons))
            if 'opacity' in o.name.lower() and not os.path.exists(f'{P}/{who}/opacity_color.png'): o.hide_render = True
    e = empty('P_'+who, loc, None, (0,0,rot)); e.scale = (scale,)*3
    for o in objs:
        if o.parent is None or o.parent not in objs: o.parent = e
    if clip:
        # clip files have their own rest pose, so copy world-space bone rotations from a driver skeleton instead of sharing the action
        o2, a2 = imp(f'{P}/anim/{clip}.fbx'); drv = next(o for o in o2 if o.type == 'ARMATURE')
        a = next(a for a in a2 if a.name.startswith('Bip01') and 'Footsteps' not in a.name)
        for o in o2:
            if o != drv: D().objects.remove(o, do_unlink=True)
        drv.parent = e; drv.hide_render = True; ad = drv.animation_data; slot = ad.action_slot; ad.action = None
        for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
        st = ad.nla_tracks.new().strips.new('c', int(start), a)
        try: st.action_slot = slot
        except Exception: pass
        L = a.frame_range[1]-a.frame_range[0]; st.action_frame_start = a.frame_range[0]+offset; st.action_frame_end = a.frame_range[1]; st.scale = 1/speed; st.repeat = 3; st.frame_start = start; st.extrapolation = 'HOLD'
        c = arm.constraints.new('COPY_TRANSFORMS'); c.target = drv
        for b in arm.pose.bones:
            if b.name in drv.pose.bones:
                c = b.constraints.new('COPY_ROTATION'); c.target = drv; c.subtarget = b.name
        arm['drv'] = drv.name
    C.view_layer.update()
    return e, arm, objs
