"""Tiny headless 3D renderer for the Klino 'car format' reels.

moderngl on EGL (Mesa llvmpipe, no GPU and no browser needed). Low-poly meshes from trimesh,
hemisphere ambient + one sun with a soft PCF shadow map, a little gloss and fresnel, 4x MSAA.
Output is an RGBA numpy frame (alpha 0 where nothing was drawn) to composite over a 2D background.
"""
import math
import numpy as np
import moderngl
import trimesh
from PIL import Image

VS = '''
#version 330
uniform mat4 M; uniform mat4 VP; uniform mat4 LVP;
in vec3 in_pos; in vec3 in_nrm; in vec3 in_col; in vec2 in_uv;
out vec3 v_n; out vec3 v_col; out vec2 v_uv; out vec4 v_ls; out vec3 v_w;
void main(){
  vec4 w = M*vec4(in_pos,1.0); v_w = w.xyz;
  v_n = transpose(inverse(mat3(M)))*in_nrm; v_col = in_col; v_uv = in_uv;
  v_ls = LVP*w; gl_Position = VP*w;
}'''
FS = '''
#version 330
uniform sampler2DShadow shadow; uniform sampler2D tex; uniform int use_tex;
uniform vec3 tint; uniform float gloss; uniform vec3 emis; uniform vec3 L; uniform vec3 eye;
uniform vec3 sky; uniform vec3 gnd; uniform vec3 sun; uniform vec3 fogc; uniform float fog0; uniform float fog1;
uniform float alpha; uniform float toon; uniform vec3 rimc; uniform vec3 fill; uniform vec3 Lf;
in vec3 v_n; in vec3 v_col; in vec2 v_uv; in vec4 v_ls; in vec3 v_w;
out vec4 f;
void main(){
  vec3 base = v_col*tint; float a = alpha;
  if(use_tex==1){ vec4 t = texture(tex, v_uv); base *= t.rgb; a *= t.a; if(a<0.02) discard; }
  vec3 n = normalize(v_n); if(!gl_FrontFacing) n = -n;
  vec3 p = v_ls.xyz/v_ls.w*0.5+0.5; float sh = 0.0; vec2 ts = 1.0/vec2(textureSize(shadow,0));
  for(int x=-2;x<=2;x++) for(int y=-2;y<=2;y++) sh += texture(shadow, vec3(p.xy+vec2(x,y)*ts*1.2, p.z-0.0012));
  sh /= 25.0; if(p.x<0.0||p.x>1.0||p.y<0.0||p.y>1.0||p.z>1.0) sh = 1.0;
  float d = max(dot(n,L),0.0);
  vec3 amb = mix(gnd, sky, n.y*0.5+0.5);
  vec3 V = normalize(eye-v_w); vec3 Hh = normalize(L+V);
  float sp = pow(max(dot(n,Hh),0.0), 70.0)*gloss*sh;
  float fr = pow(1.0-max(dot(n,V),0.0), 3.0)*gloss*0.4;
  float lit = d*mix(0.22,1.0,sh);
  if(toon > 0.5){
    lit = smoothstep(0.12,0.17,d*sh)*0.55 + smoothstep(0.5,0.55,d*sh)*0.45;
    sp = smoothstep(0.45,0.5,sp)*0.5*gloss; fr = 0.0;
  }
  float df = max(dot(n,normalize(Lf)),0.0);
  float rim = pow(1.0-max(dot(n,V),0.0), 2.2)*smoothstep(-0.2,0.4,dot(n,-normalize(vec3(L.x,0.0,L.z))));
  if(toon > 0.5) rim = smoothstep(0.5,0.55,rim);
  vec3 c = base*(amb + sun*lit + fill*df) + vec3(sp) + fr*sky + rim*rimc + emis;
  float dist = length(eye-v_w); c = mix(c, fogc, clamp((dist-fog0)/(fog1-fog0),0.0,1.0)*0.75);
  f = vec4(c*a, a);
}'''
NVS = '''
#version 330
uniform mat4 M; uniform mat4 V; uniform mat4 P;
in vec3 in_pos; in vec3 in_nrm;
out vec3 v_n; out float v_d;
void main(){ vec4 w = V*M*vec4(in_pos,1.0); v_d = -w.z; v_n = mat3(V)*transpose(inverse(mat3(M)))*in_nrm; gl_Position = P*w; }'''
NFS = '''
#version 330
uniform int oid;
in vec3 v_n; in float v_d; out vec4 f;
void main(){ vec3 n = normalize(v_n); if(!gl_FrontFacing) n = -n; f = vec4(n, v_d + float(oid)*0.0); }'''
SVS = '''
#version 330
uniform mat4 M; uniform mat4 LVP; in vec3 in_pos;
void main(){ gl_Position = LVP*M*vec4(in_pos,1.0); }'''
SFS = '''
#version 330
void main(){}'''

# ---------- matrices (row-major numpy, transposed on upload) ----------
def T(x=0, y=0, z=0):
    m = np.eye(4); m[:3, 3] = (x, y, z); return m
def S(x, y=None, z=None):
    y = x if y is None else y; z = x if z is None else z
    return np.diag([x, y, z, 1.0])
def Rx(a):
    c, s = math.cos(a), math.sin(a); m = np.eye(4); m[1, 1] = c; m[1, 2] = -s; m[2, 1] = s; m[2, 2] = c; return m
def Ry(a):
    c, s = math.cos(a), math.sin(a); m = np.eye(4); m[0, 0] = c; m[0, 2] = s; m[2, 0] = -s; m[2, 2] = c; return m
def Rz(a):
    c, s = math.cos(a), math.sin(a); m = np.eye(4); m[0, 0] = c; m[0, 1] = -s; m[1, 0] = s; m[1, 1] = c; return m
def chain(*ms):
    r = np.eye(4)
    for m in ms: r = r @ m
    return r
def look_at(eye, tgt, up=(0, 1, 0)):
    eye = np.array(eye, float); tgt = np.array(tgt, float); up = np.array(up, float)
    f = tgt-eye; f /= np.linalg.norm(f); s = np.cross(f, up); s /= np.linalg.norm(s); u = np.cross(s, f)
    m = np.eye(4); m[0, :3] = s; m[1, :3] = u; m[2, :3] = -f; m[:3, 3] = (-s @ eye, -u @ eye, f @ eye); return m
def persp(fovy, asp, n, fa):
    t = 1/math.tan(math.radians(fovy)/2); m = np.zeros((4, 4))
    m[0, 0] = t/asp; m[1, 1] = t; m[2, 2] = (fa+n)/(n-fa); m[2, 3] = 2*fa*n/(n-fa); m[3, 2] = -1; return m
def ortho(r, n, fa):
    m = np.eye(4); m[0, 0] = 1/r; m[1, 1] = 1/r; m[2, 2] = -2/(fa-n); m[2, 3] = -(fa+n)/(fa-n); return m
def gl(m): return np.ascontiguousarray(m.T, dtype='f4').tobytes()

def col(c): return np.array(c[:3], float)/255.0

# ---------- mesh building ----------
class Builder:
    """Collects trimesh parts (each with colour, transform, flat/smooth) into one vertex array."""
    def __init__(s): s.parts = []
    def add(s, tm, color, M=None, flat=True, uv=None):
        tm = tm.copy()
        if M is not None: tm.apply_transform(M)
        v = tm.vertices[tm.faces].reshape(-1, 3)
        n = (np.repeat(tm.face_normals, 3, axis=0) if flat else tm.vertex_normals[tm.faces].reshape(-1, 3))
        c = np.tile(col(color), (len(v), 1))
        u = uv if uv is not None else np.zeros((len(v), 2))
        s.parts.append(np.hstack([v, n, c, u])); return s
    def array(s): return np.vstack(s.parts).astype('f4')

def box(w, h, d): return trimesh.creation.box(extents=(w, h, d))
def cyl(r, h, sec=32): return trimesh.creation.cylinder(radius=r, height=h, sections=sec)  # axis z
def cyly(r, h, sec=32): return cyl(r, h, sec).apply_transform(Rx(-math.pi/2))  # axis y, centred
def sphere(r, sub=2): return trimesh.creation.icosphere(subdivisions=sub, radius=r)
def capsule(r, h, sec=16): return trimesh.creation.capsule(height=h, radius=r, count=[sec, sec]).apply_transform(Rx(-math.pi/2))
def cone(r, h, sec=32): return trimesh.creation.cone(radius=r, height=h, sections=sec).apply_transform(Rx(-math.pi/2))
def torus(R, r, a=48, b=16): return trimesh.creation.torus(major_radius=R, minor_radius=r, major_sections=a, minor_sections=b)
def rbox(w, h, d, r, sec=6):
    """Box with rounded vertical edges (union of a cross of boxes and 4 cylinders), good enough for low poly."""
    parts = [box(w-2*r, h, d), box(w, h, d-2*r)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts.append(cyly(r, h, sec*4).apply_transform(T(sx*(w/2-r), 0, sz*(d/2-r))))
    return trimesh.util.concatenate(parts)

def quad_arr(w, h, color=(255, 255, 255), uvrep=(1, 1)):
    """Quad in the XY plane facing +z, centred, with UVs."""
    x, y = w/2, h/2; ur, vr = uvrep
    P = [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, -y, 0), (x, y, 0), (-x, y, 0)]
    U = [(0, 0), (ur, 0), (ur, vr), (0, 0), (ur, vr), (0, vr)]
    c = col(color)
    return np.array([list(p)+[0, 0, 1]+list(c)+list(u) for p, u in zip(P, U)], 'f4')

# ---------- renderer ----------
class Renderer:
    def __init__(s, W=1080, H=1920, smsize=2048):
        s.W, s.H = W, H
        ctx = s.ctx = moderngl.create_standalone_context(backend='egl')
        s.prog = ctx.program(vertex_shader=VS, fragment_shader=FS)
        s.sprog = ctx.program(vertex_shader=SVS, fragment_shader=SFS)
        s.ms = ctx.framebuffer(color_attachments=[ctx.renderbuffer((W, H), 4, samples=4)],
                               depth_attachment=ctx.depth_renderbuffer((W, H), samples=4))
        s.out = ctx.framebuffer(color_attachments=[ctx.renderbuffer((W, H), 4)])
        s.smt = ctx.depth_texture((smsize, smsize)); s.smt.compare_func = '<='
        s.smt.filter = (moderngl.LINEAR, moderngl.LINEAR); s.smt.repeat_x = False; s.smt.repeat_y = False
        s.smf = ctx.framebuffer(depth_attachment=s.smt)
        s.white = s.texture(Image.new('RGBA', (2, 2), (255, 255, 255, 255)))
        s.prog['shadow'] = 0; s.prog['tex'] = 1
        s.nprog = ctx.program(vertex_shader=NVS, fragment_shader=NFS)
        s.ntex = ctx.texture((W, H), 4, dtype='f4'); s.nfb = ctx.framebuffer(color_attachments=[s.ntex], depth_attachment=ctx.depth_renderbuffer((W, H)))

    def mesh(s, arr):
        vbo = s.ctx.buffer(np.ascontiguousarray(arr, 'f4').tobytes())
        vao = s.ctx.vertex_array(s.prog, [(vbo, '3f 3f 3f 2f', 'in_pos', 'in_nrm', 'in_col', 'in_uv')])
        svao = s.ctx.vertex_array(s.sprog, [(vbo, '3f 32x', 'in_pos')])
        nvao = s.ctx.vertex_array(s.nprog, [(vbo, '3f 3f 20x', 'in_pos', 'in_nrm')])
        return (vao, svao, nvao)

    def texture(s, img, repeat=False, mip=True):
        img = img.convert('RGBA').transpose(Image.FLIP_TOP_BOTTOM)
        t = s.ctx.texture(img.size, 4, img.tobytes())
        if mip: t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.anisotropy = 8
        t.repeat_x = t.repeat_y = repeat
        return t

    def render(s, items, eye, tgt, fov=40, light=None, env=None, near=0.05, far=200):
        """items: list of dicts {m: mesh, M: 4x4, tint, gloss, emis, tex, alpha, shadow}"""
        env = env or {}
        L = np.array(light.get('dir', (-0.5, 0.9, 0.45)), float); L /= np.linalg.norm(L)
        c = np.array(light.get('center', tgt), float); R = light.get('radius', 8)
        LV = look_at(c+L*40, c, (0, 0, 1) if abs(L[1]) > 0.99 else (0, 1, 0)); LVP = ortho(R, 1, 90) @ LV
        V = look_at(eye, tgt); P = persp(fov, s.W/s.H, near, far); VP = P @ V
        # shadow pass
        s.smf.use(); s.smf.clear(depth=1.0); s.ctx.enable(moderngl.DEPTH_TEST); s.ctx.disable(moderngl.BLEND)
        s.sprog['LVP'].write(gl(LVP))
        for it in items:
            if not it.get('shadow', True) or it.get('alpha', 1) < 0.5: continue
            s.sprog['M'].write(gl(it['M'])); it['m'][1].render()
        # main pass
        s.ms.use(); s.ms.clear(0, 0, 0, 0)
        s.ctx.enable(moderngl.DEPTH_TEST | moderngl.BLEND); s.ctx.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA
        p = s.prog
        p['VP'].write(gl(VP)); p['LVP'].write(gl(LVP)); p['L'].value = tuple(L); p['eye'].value = tuple(map(float, eye))
        p['sky'].value = tuple(env.get('sky', (0.62, 0.64, 0.68))); p['gnd'].value = tuple(env.get('gnd', (0.36, 0.33, 0.30)))
        p['sun'].value = tuple(env.get('sun', (0.62, 0.58, 0.52)))
        p['toon'].value = float(env.get('toon', 0.0)); p['rimc'].value = tuple(env.get('rim', (0.0, 0.0, 0.0)))
        p['fill'].value = tuple(env.get('fill', (0.0, 0.0, 0.0))); p['Lf'].value = tuple(env.get('fill_dir', (0.6, 0.3, 0.7)))
        p['fogc'].value = tuple(env.get('fogc', (0.85, 0.87, 0.9))); p['fog0'].value = env.get('fog0', 60.0); p['fog1'].value = env.get('fog1', 140.0)
        s.smt.use(0)
        order = sorted(items, key=lambda it: it.get('alpha', 1) < 1)  # opaque first
        for it in order:
            p['M'].write(gl(it['M'])); p['tint'].value = tuple(it.get('tint', (1, 1, 1)))
            p['gloss'].value = float(it.get('gloss', 0.0)); p['emis'].value = tuple(it.get('emis', (0, 0, 0)))
            p['alpha'].value = float(it.get('alpha', 1.0))
            t = it.get('tex'); p['use_tex'].value = 1 if t is not None else 0
            (t or s.white).use(1)
            if it.get('alpha', 1) < 1: s.ctx.depth_mask = False
            it['m'][0].render()
            s.ctx.depth_mask = True
        s.ctx.copy_framebuffer(s.out, s.ms)
        a = np.frombuffer(s.out.read(components=4), 'u1').reshape(s.H, s.W, 4)[::-1]
        ow = env.get('outline', 0)
        if ow:
            s.nfb.use(); s.nfb.clear(0, 0, 0, 1000.0); s.ctx.disable(moderngl.BLEND)
            s.nprog['V'].write(gl(V)); s.nprog['P'].write(gl(P))
            for it in items:
                if it.get('alpha', 1) < 0.5 or it.get('no_outline'): continue
                s.nprog['M'].write(gl(it['M'])); it['m'][2].render()
            nd = np.frombuffer(s.ntex.read(), 'f4').reshape(s.H, s.W, 4)[::-1]
            a = outline(a, nd, ow, env.get('ink', (28, 22, 30)), env.get('ink_mix', 0.0))
        return a, VP

def outline(rgba, nd, width, ink, ink_mix):
    """Screen-space ink lines from depth and normal discontinuities."""
    n = nd[..., :3]; d = nd[..., 3]
    e = np.zeros(d.shape, 'f4')
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        d2 = np.roll(np.roll(d, -dy, 0), -dx, 1); n2 = np.roll(np.roll(n, -dy, 0), -dx, 1)
        rel = np.abs(d-d2)/np.maximum(np.minimum(d, d2), 1e-3)
        ed = np.clip((rel-0.035)*25, 0, 1)
        en = np.clip(((1-(n*n2).sum(-1))-0.35)*4, 0, 1)
        e = np.maximum(e, np.maximum(ed, en))
    w = int(round(width))
    if w > 1:
        e0 = e.copy()
        for k in range(1, w):
            for dy, dx in ((0, k), (k, 0), (0, -k), (-k, 0)): e = np.maximum(e, np.roll(np.roll(e0, dy, 0), dx, 1))
    e = (e + np.roll(e, 1, 0) + np.roll(e, -1, 0) + np.roll(e, 1, 1) + np.roll(e, -1, 1))/5 if width < 2.5 else e
    e = np.clip(e*1.4, 0, 1)[..., None]
    col = rgba[..., :3].astype('f4'); al = rgba[..., 3:4].astype('f4')/255.0
    inkc = np.array(ink, 'f4')[None, None, :]*al
    if ink_mix > 0: inkc = inkc*(1-ink_mix) + col*0.35*ink_mix
    out = rgba.astype('f4').copy(); out[..., :3] = col*(1-e)+inkc*e
    out[..., 3:4] = np.maximum(al, e*(al > 0.01))*255
    return out.clip(0, 255).astype('u1')

def grade(img, sat=1.0, con=1.0, lift=0.0):
    a = img.astype('f4'); g = a.mean(-1, keepdims=True)
    a = g+(a-g)*sat; a = (a-128)*con+128+lift
    return a.clip(0, 255).astype('u1')

def project(VP, p, W=1080, H=1920):
    v = VP @ np.array([p[0], p[1], p[2], 1.0])
    if v[3] <= 0: return None
    x, y = v[0]/v[3], v[1]/v[3]
    return ((x*0.5+0.5)*W, (1-(y*0.5+0.5))*H)

def composite(bg, rgba):
    """bg: HxWx3 uint8 numpy; rgba: premultiplied RGBA from render()."""
    a = rgba[..., 3:4].astype('f4')/255.0
    return (rgba[..., :3].astype('f4') + bg.astype('f4')*(1-a)).clip(0, 255).astype('u1')
