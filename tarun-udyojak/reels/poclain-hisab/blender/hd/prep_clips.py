"""Rocketbox motion clips (MIT) -> assets/clips.npz: world-space bone rotations per frame, relative to the avatar's rest pose."""
import bpy, numpy as np, os, sys
H = os.path.dirname(os.path.abspath(__file__)); P = H+'/../../../jcb-hisab/blender/assets/people'
CL = 'm_cell_phone_talk_01 m_cell_phone_textmessage m_cheer_01 m_cheer_03 m_claphands_01 m_gestic_listen_sad_01 m_gestic_listen_deny_01 m_gestic_presentation_left_01 m_gestic_presentation_right_01 m_gestic_talk_neutral_02 m_gestic_talk_relaxed_01 m_gestic_thoughtful_01 m_gestic_laugh_low m_gestic_shrug_01 m_idle_neutral_01 m_idle_neutral_03 m_sit_chair_idle_neutral_01 m_sit_chair_idle_relaxed_01 m_walk_neutral m_walk_neutral_01'.split()
B = ['Pelvis','Spine','Spine1','Spine2','Neck','Head']+[s+x for s in 'LR' for x in [' Clavicle',' UpperArm',' Forearm',' Hand']+[f' Finger{i}{j}' for i in range(5) for j in ('','1','2')]+[' Thigh',' Calf',' Foot',' Toe0']]; out = {'bones': np.array(B)}
def arm(path):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.fbx(filepath=path); return next(o for o in bpy.data.objects if o.type == 'ARMATURE')
a = arm(P+'/cust2/cust2.fbx'); M = a.matrix_world; out['rest'] = np.array([(M@a.data.bones['Bip01 '+b].matrix_local).to_quaternion()[:] for b in B]); out['joint'] = np.array([(M@a.data.bones['Bip01 '+b].head_local)[:] for b in B]); out['nub'] = np.array([(M@a.data.bones[f'Bip01 {s} Finger{i}2'].tail_local)[:] for s in 'LR' for i in range(5)]); print(out['joint'].round(2)[:12])
for c in CL:
    a = arm(f'{P}/anim/{c}.fbx'); act = next(x for x in bpy.data.actions if x.name.startswith('Bip01') and 'Footsteps' not in x.name); f0, f1 = map(int, act.frame_range); Q = []; L = []; pb = [a.pose.bones['Bip01 '+b] for b in B]
    for f in range(f0, f1+1): bpy.context.scene.frame_set(f); M = a.matrix_world; Q.append([(M@p.matrix).to_quaternion()[:] for p in pb]); L.append((M@pb[0].head)[:])
    out[c+'_q'] = np.array(Q, np.float32); out[c+'_p'] = np.array(L, np.float32); print(c, len(Q), np.ptp(out[c+'_p'], axis=0).round(2))
np.savez_compressed(H+'/assets/clips.npz', **out)
