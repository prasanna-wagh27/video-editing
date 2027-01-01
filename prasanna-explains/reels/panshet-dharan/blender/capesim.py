"""real cloth simulation of a rain cape on a moving avatar: capesim.py <who> <clip> <offset> <seed> <frames> -> cached npz (frames, verts, 3) in the avatar's space.
The avatar looks towards -y with its feet at z = 0. Cut of the cape: an oval of oilcloth with a hole for the neck and a slit in front."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from troops import *
CV = 5; NR, NA = 54, 150
def path(who, clip, off, seed, n, carry=0): return f'{CACHE}/cape{CV}_{who}_{clip}_{off}_{seed}_{n}_{int(carry)}.npz'
def rest(seed):
    """points (rings x around), ring 0 = neck. the slit in front lies between column 0 and column NA-1"""
    r = np.random.default_rng(seed); u = np.linspace(0, 1, NR)[:, None]; a = np.linspace(.004, .996, NA)[None]*2*PI; L = .095+u*(1.24+.05*r.uniform(-1, 1)); x = np.sin(a)*L*(1.0-.07*u); y = -np.cos(a)*L*(1.0+.02*u); z = -.34*(L-.095)+.012*u*np.sin(a*9+seed); return np.stack([x, y+0*x, z+0*x], -1)
def faces(): return [(i*NA+j, i*NA+j+1, (i+1)*NA+j+1, (i+1)*NA+j) for i in range(NR-1) for j in range(NA-1)]
def sim(who, clip, off, seed, n, carry=0, warm=45):
    reset(); s = C.scene; s.frame_start, s.frame_end = 1, warm+n; s.render.fps = 30
    e, arm, objs = drive(who, clip, off, carry); body = [o for o in objs if o.type == 'MESH' and not o.hide_render]
    for o in body:
        m = o.modifiers.new('col', 'COLLISION'); o.collision.thickness_outer = .012; o.collision.cloth_friction = 9; o.collision.damping = .5
    s.frame_set(1); nk = next(b for b in arm.pose.bones if b.name.endswith('Neck')); p0 = (arm.matrix_world@nk.head).copy(); P = rest(seed); V = (P+np.array([p0.x, p0.y+.015, p0.z+.045])).reshape(-1, 3); o = mesh('cape', V, faces(), None, None, True)
    vg = o.vertex_groups.new(name='pin'); ring = np.repeat(np.arange(NR), NA)
    for k, w in ((0, 1.0), (1, 1.0), (2, .7), (3, .3)): vg.add([int(i) for i in np.where(ring == k)[0]], w, 'REPLACE')
    h = empty('hk', p0); cc = h.constraints.new('COPY_LOCATION'); cc.target = arm; cc.subtarget = nk.name; C.view_layer.update(); hk = o.modifiers.new('hk', 'HOOK'); hk.object = h; hk.vertex_group = 'pin'; hk.matrix_inverse = h.matrix_world.inverted()@o.matrix_world
    cl = o.modifiers.new('cl', 'CLOTH'); q = cl.settings; q.quality = 7; q.mass = .32; q.air_damping = 1.2; q.tension_stiffness = q.compression_stiffness = 22; q.shear_stiffness = 12; q.bending_stiffness = .55; q.tension_damping = q.compression_damping = 8; q.bending_damping = .6; q.vertex_group_mass = 'pin'; q.pin_stiffness = 2; c = cl.collision_settings; c.use_collision = True; c.collision_quality = 3; c.distance_min = .010; c.use_self_collision = True; c.self_distance_min = .006; cl.point_cache.frame_start = 1; cl.point_cache.frame_end = warm+n
    bpy.ops.object.effector_add(type='WIND', location=(0,0,1), rotation=(PI/2,0,.9)); w = C.object; w.field.strength = 120; w.field.noise = 3.0; w.field.seed = seed+1; q.effector_weights.gravity = 1
    R = []
    for f in range(1, warm+n+1):
        s.frame_set(f)
        if f > warm: dg = C.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); me = ev.to_mesh(); v = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', v); R.append(v.reshape(-1, 3).astype(np.float16).copy()); ev.to_mesh_clear()
    R = np.array(R); p = path(who, clip, off, seed, n, carry); np.savez(p+'.tmp.npz', v=R, warm=warm); os.replace(p+'.tmp.npz', p); return R
if __name__ == '__main__': w, c, o_, sd, n, ca = sys.argv[1:7]; import time; t = time.time(); R = sim(w, c, int(o_), int(sd), int(n), int(ca)); print('cape', R.shape, R.min((0, 1)), R.max((0, 1)), '%.0fs' % (time.time()-t))
