"""CC0 downloads (Poly Haven) -> small ready-made maps in assets/: the heavy mixing is done here once, so a render ray needs one or two image lookups.
usage: python3 prep_assets.py maps|plants <download dir>   (maps already in assets/ are committed; run again only to change them)"""
import sys, os, numpy as np, cv2
H = os.path.dirname(os.path.abspath(__file__)); A = H+'/assets/pbr'; os.makedirs(A, exist_ok=True)
def rd(p): return cv2.imread(p).astype(np.float32)/255
def wr(n, x, q=90): cv2.imwrite(f'{A}/{n}.jpg', np.clip(x*255, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, q])
def wexr(p, x):
    import OpenImageIO as oi; s = oi.ImageSpec(x.shape[1], x.shape[0], 3, 'half'); s.attribute('compression', 'dwaa:45'); o = oi.ImageOutput.create(p); o.open(p, s); o.write_image(np.ascontiguousarray(x, np.float32)); o.close()
def tnoise(n, f, seed, octs=4):
    """tileable value noise 0..1"""
    r = np.random.default_rng(seed); o = np.zeros((n, n), np.float32); w = 0
    for k in range(octs):
        m = f*2**k; g = r.random((m, m)).astype(np.float32); g = np.pad(g, 2, mode='wrap'); s = n//m; b = cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)[2*s:2*s+n, 2*s:2*s+n]; b = cv2.resize(b, (n, n)); o += b*.5**k; w += .5**k
    o /= w; return np.clip((o-.5)*2.2+.5, 0, 1)
def tone(x, target, keep=1.0, sat=1.0):
    """shift a photo texture to a mean colour (sRGB hex), keep its detail"""
    t = np.array([int(target[i:i+2], 16)/255 for i in (5, 3, 1)], np.float32); m = x.mean((0, 1)); y = (x/m-1)*keep; l = y.mean(-1, keepdims=True); return np.clip(t*(1+l+(y-l)*sat), 0, 1)
def maps(D):
    d = lambda n, k='diff': rd(f'{D}/{n}/{k}.jpg'); N_ = lambda src, out: cv2.imwrite(f'{A}/{out}_n.jpg', cv2.imread(f'{D}/{src}/nor.jpg'), [cv2.IMWRITE_JPEG_QUALITY, 88])
    # lawn: 2x2 tiles of the photo grass, greener and drier patches, worn spots of soil, clover-dark spots
    n = 2048; g = np.tile(d('leafy_grass'), (2, 2, 1)); sp = np.tile(d('sparse_grass'), (2, 2, 1)); wi = np.tile(d('withered_grass'), (2, 2, 1)); a, b, c = tnoise(n, 4, 1)[..., None], tnoise(n, 8, 2)[..., None], tnoise(n, 4, 3, 5)[..., None]
    G1, G2, DR = tone(g, '#648a34', 1.1, .5), tone(sp, '#4a7027', .8, .45), tone(wi, '#9c9458', 1.1, .7); L = G1*(1-.55*a)+G2*.55*a; k = np.clip((b-.64)*2.4, 0, 1)*.42; L = L*(1-k)+DR*k; k = np.clip((c-.84)*5, 0, 1)*.35; L = L*(1-k)+tone(sp, '#5f5434', 1, .5)*k; wr('lawn', L, 88); N_('leafy_grass', 'lawn')
    wr('field_dry', tone(wi, '#a58f5a', 1.1)[:1024, :1024]); wr('field_soil', tone(d('farm_soil'), '#7a5238', 1.1)); wr('field_green', tone(g, '#6f8a3c', 1.2, .6)[:1024, :1024])
    wr('hill', cv2.resize(tone(d('aerial_grass_rock'), '#566838', .5, .45), (1024, 1024))); wr('soil', tone(d('red_laterite_soil_stones'), '#96583a', 1.2)); N_('red_laterite_soil_stones', 'soil')
    pl = d('white_plaster_02'); s = tnoise(1024, 4, 7)[..., None]; wr('plaster', tone(pl, '#ece6da', .42, .5)*(1-.07*s)); N_('white_plaster_02', 'plaster')
    t = d('stone_tile_wall'); wr('deck', tone(t, '#cdbfa6', 1.05, .8)*(1-.12*tnoise(1024, 4, 9)[..., None])); N_('stone_tile_wall', 'deck')
    st = d('stacked_stone_wall'); wr('stack', tone(st, '#a08468', .85, .7)); N_('stacked_stone_wall', 'stack')
    w = d('wood_floor_deck'); wr('soffit', tone(w, '#9a6338', .75, .7)); N_('wood_floor_deck', 'soffit'); w = d('teak_veneer'); wr('teak', tone(w, '#9c673c', 1.35, .9)*(1-.12*tnoise(1024, 4, 11)[..., None])); wr('walnut', tone(w, '#6e4529', 1.2, .9))
    wr('road', tone(d('aerial_asphalt_01'), '#6b6a68', .75, .6)); wr('pavers', tone(d('concrete_pavers'), '#978b7c', .95, .8)); N_('concrete_pavers', 'pavers'); wr('bark', tone(d('palm_tree_bark'), '#9a8d7a', 1.0)); N_('palm_tree_bark', 'bark')
    # caustic web: distance to the edge of tileable, warped Voronoi cells
    m = 512; r = np.random.default_rng(5); P = r.random((46, 2)); y, x = np.mgrid[0:m, 0:m]/m; wx, wy = (tnoise(m, 4, 21, 3)-.5)*.10, (tnoise(m, 4, 22, 3)-.5)*.10; dd = []
    for p in P: dx = (x+wx-p[0]+.5) % 1-.5; dy = (y+wy-p[1]+.5) % 1-.5; dd.append(np.sqrt(dx*dx+dy*dy))
    dd = np.sort(np.stack(dd), 0)[:2]; e = (dd[1]-dd[0]); ca = np.exp(-e/.012)*.75+np.exp(-e/.045)*.35; cv2.imwrite(f'{A}/caustic.png', np.clip(ca*230, 0, 255).astype(np.uint8))
    # skies: the sun disc is clipped (a lamp does its work, no fireflies) and turned to where our lamp stands
    for out, src, az, sat, gain in (('day', 'qwantani_late_afternoon_puresky', 222, 1.75, 1.75), ('dusk', 'belfast_sunset_puresky', 318, 1.9, .33), ('hot', 'kloofendal_43d_clear_puresky', 208, .95, 2.4)):
        im = cv2.imread(f'{D}/{src}/{src}_2k.hdr', -1); h, wd = im.shape[:2]; k = np.unravel_index(im.sum(-1).argmax(), (h, wd))[1]/wd; ang = np.arctan2(np.cos(np.radians(az)), np.sin(np.radians(az))); u = (-ang/(2*np.pi)+.5) % 1; im = np.roll(im, int(round((u-k)*wd)), 1); l = im.mean(-1, keepdims=True); im = np.clip(l+(im-l)*sat, 0, None)*gain; im = np.minimum(im, 7.0); im[h//2+6:] = im[h//2-8:h//2-6].mean(0)*.55; wexr(f'{A}/sky_{out}.exr', im[..., ::-1])
    frond()
def frond():
    """coconut frond, top view, RGBA: folded leaflets with their own tone, a few split or browned"""
    from PIL import Image, ImageDraw, ImageFilter
    W, L = 768, 2048; S_ = 2; im = Image.new('RGBA', (W*S_, L*S_), (92,118,48,0)); dr = ImageDraw.Draw(im); r = np.random.default_rng(3); cx = W*S_/2
    for side in (-1, 1):
        for i in range(96):
            u = (i+.5)/96; y = L*S_*(1-u*.95-.015); ln = W*S_*.49*np.sin(np.pi*min(1, u*.86+.13))**.55*r.uniform(.86, 1.0); a = np.radians(28+34*u+r.uniform(-4, 4)); w = L*S_/96*.40*r.uniform(.8, 1.1); b = np.array([88, 118, 46])*r.uniform(.72, 1.22)+np.array([r.uniform(0, 34), r.uniform(0, 12), 0]); 
            if r.random() < .07: b = np.array([150, 128, 70])
            n = 14; p = [(cx+side*ln*t*np.cos(a), y-ln*t*np.sin(a)+ln*.20*t*t) for t in np.linspace(0, 1, n)]; up = [(q[0], q[1]-w*(1-t**2.2)) for q, t in zip(p, np.linspace(0, 1, n))]; dn = [(q[0], q[1]+w*(1-t**2.2)) for q, t in zip(p, np.linspace(0, 1, n))]
            dr.polygon(up+p[::-1], fill=tuple(int(v) for v in np.clip(b*1.12, 0, 255))+(255,)); dr.polygon(p+dn[::-1], fill=tuple(int(v) for v in np.clip(b*.84, 0, 255))+(255,)); dr.line(p, fill=tuple(int(v) for v in np.clip(b*1.45, 0, 255))+(255,), width=3)
    dr.polygon([(cx-15*S_, L*S_), (cx+15*S_, L*S_), (cx+2, 40), (cx-2, 40)], fill=(150, 148, 82, 255)); im = im.resize((W//2*1, L//2), Image.LANCZOS); x = np.asarray(im).copy(); al = x[..., 3:4]/255.; bg = np.array([92, 114, 48]); x[..., :3] = np.where(al > .02, x[..., :3], bg); Image.fromarray(x).save(A+'/frond.png')
def thin(o, tris):
    """fewer leaves, not broken ones: keep every k-th leaf card and enlarge it; wood is decimated"""
    import bpy, bmesh
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    lf = [i for i, m in enumerate(o.data.materials) if 'lea' in m.name]; wood = o.copy(); wood.data = o.data.copy(); bpy.context.collection.objects.link(wood); out = []
    for src, leaves in ((o, True), (wood, False)):
        bm = bmesh.new(); bm.from_mesh(src.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.material_index in lf) != leaves], context='FACES'); bm.to_mesh(src.data); bm.free()
    me = o.data; nv = len(me.vertices); E = np.empty(len(me.edges)*2, np.int32); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); k, lab = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (nv, nv)), directed=False); goal = tris*.72; q = min(1, goal/len(me.polygons)); keep = np.random.default_rng(1).random(k) < q; g = min(3.3, (1/q)**.5*.92)
    co = np.empty(nv*3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); cnt = np.bincount(lab, minlength=k)[:, None]; cen = np.stack([np.bincount(lab, co[:, i], k) for i in range(3)], 1)/cnt; co = cen[lab]+(co-cen[lab])*g; me.vertices.foreach_set('co', co.ravel()); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep[lab[v.index]]], context='VERTS'); bm.to_mesh(me); bm.free()
    nw = len(wood.data.polygons); md = wood.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, tris*.28/max(1, nw)); w = bpy.data.meshes.new_from_object(wood.evaluated_get(bpy.context.evaluated_depsgraph_get())); wood.modifiers.clear(); wood.data = w; bpy.context.view_layer.objects.active = o; o.select_set(True); wood.select_set(True)
    with bpy.context.temp_override(active_object=o, selected_editable_objects=[o, wood], object=o): bpy.ops.object.join()
    print('   leaves kept', round(q, 3), 'grown', round(g, 2), flush=True); return o.data
def plants(D):
    """scanned plants -> plants.blend: one mesh per plant, base at the origin, two light materials with alpha leaves"""
    import bpy
    from mathutils import Matrix
    bpy.ops.wm.read_factory_settings(use_empty=True); keep = []
    for name, tris in (('jacaranda_tree', 270000), ('shrub_02', 30000), ('fern_02', 9000), ('potted_plant_02', 40000), ('searsia_lucida', 60000), ('periwinkle_plant', 20000)):
        b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{D}/{name}/{name}.gltf'); new = [o for o in bpy.data.objects if o not in b and o.type == 'MESH']; bpy.context.view_layer.update(); print(name, [(o.name, len(o.data.polygons), [m.name for m in o.data.materials]) for o in new][:6], flush=True)
        if name.startswith('potted'):
            with bpy.context.temp_override(active_object=new[0], selected_editable_objects=new, object=new[0]): bpy.ops.object.join()
            new = new[:1]; tris = 10**9
        for i, o in enumerate(sorted(new, key=lambda o: -len(o.data.polygons))[:3]):
            o.data.transform(o.matrix_world); o.matrix_world = Matrix(); n = len(o.data.polygons)
            if n > tris and any('lea' in m.name for m in o.data.materials): o.data = thin(o, tris)
            elif n > tris: md = o.modifiers.new('d', 'DECIMATE'); md.ratio = tris/n; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me
            me = o.data; co = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); z0 = co[:, 2].min(); low = co[co[:, 2] < z0+.08*(np.ptp(co[:, 2])+1e-6)]; c = low.mean(0); me.transform(Matrix.Translation((-c[0], -c[1], -z0))); me.name = f'pl_{name}_{i}'; me.use_fake_user = True; print('  ', me.name, len(me.polygons), 'h', round(float(np.ptp(co[:, 2])), 2)); keep.append(me)
        for m in {m for me in keep for m in me.materials if m and not m.get('ok')}:
            nt = m.node_tree; im = next((q.image for q in nt.nodes if q.type == 'TEX_IMAGE' and q.image and 'diff' in q.image.name.lower()), None) or next(q.image for q in nt.nodes if q.type == 'TEX_IMAGE'); leaf = m.surface_render_method != 'DITHERED' or any(l.to_socket.name == 'Alpha' for l in nt.links); al = next((l.from_node.image for l in nt.links if l.to_socket.name == 'Alpha' and l.from_node.type == 'TEX_IMAGE'), None)
            nt.nodes.clear(); t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; o_ = nt.nodes.new('ShaderNodeOutputMaterial'); p = nt.nodes.new('ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value = .6; p.inputs['Specular IOR Level'].default_value = .25; hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.name = 'HS'; nt.links.new(t.outputs[0], hs.inputs['Color']); nt.links.new(hs.outputs[0], p.inputs['Base Color']); s = p.outputs[0]
            if al:
                tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); nt.links.new(hs.outputs[0], tr.inputs[0]); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .30; nt.links.new(s, mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); ta = t
                if al != im: ta = nt.nodes.new('ShaderNodeTexImage'); ta.image = al
                gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = .5; nt.links.new(ta.outputs['Alpha'], gt.inputs[0]); tp = nt.nodes.new('ShaderNodeBsdfTransparent'); m2 = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(gt.outputs[0], m2.inputs[0]); nt.links.new(tp.outputs[0], m2.inputs[1]); nt.links.new(mx.outputs[0], m2.inputs[2]); s = m2.outputs[0]
            nt.links.new(s, o_.inputs[0]); m['ok'] = 1; m['leaf'] = bool(al); im.scale(min(1024, im.size[0]), min(1024, im.size[1])); im.pack()
            if al and al != im: al.pack()
    bpy.data.libraries.write(H+'/assets/plants.blend', set(keep), compress=True, fake_user=True); print(os.path.getsize(H+'/assets/plants.blend')/1e6, 'MB')
if __name__ == '__main__': dict(maps=maps, plants=plants)[sys.argv[1]](sys.argv[2])
