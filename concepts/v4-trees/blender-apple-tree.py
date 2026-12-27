# Elma agaci - Blender 5.3 bpy scripti v8 (1+2+10 karmasi: kubbe tac, puf yuzey, iri elmalar, sarkan elmalar)
# Elmalar raycastSIZ, tac aginin gercek yuzeyinden bulunur (her surumde calisir)
# Calistirma: Betik sekmesi > New > bu kodun tamami yapistir > Betik Calistir (play)
# Sonuc: apple-tree-blender.glb Masaustu/Desktop klasorune cikar
import bpy, math, os, random
from mathutils import Vector

random.seed(7)
S = 2.0  # olcek: agac yaklasik 6.7 m olur
print("=== ELMA AGACI v8 basladi ===")

# ---------- sahneyi temizle ----------
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for coll in (bpy.data.materials, bpy.data.meshes, bpy.data.metaballs, bpy.data.textures):
    for item in list(coll):
        if item.users == 0:
            coll.remove(item)

# ---------- malzemeler ----------
def srgb(c):
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)

def make_mat(name, rgb, roughness=0.7):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs["Base Color"].default_value = (*srgb(rgb), 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = 0.0
    m.diffuse_color = (*srgb(rgb), 1.0)
    return m

BARK = make_mat("Bark", (0.45, 0.30, 0.18), 0.9)
GREENS = [make_mat("LeafDeep", (0.34, 0.62, 0.24), 0.70),
          make_mat("LeafMid", (0.42, 0.70, 0.28), 0.65),
          make_mat("LeafLight", (0.52, 0.77, 0.32), 0.60),
          make_mat("LeafSun", (0.62, 0.85, 0.38), 0.55)]
APPLE_MATS = [make_mat("AppleRed", (0.95, 0.16, 0.12), 0.25),
              make_mat("AppleRed2", (0.97, 0.26, 0.15), 0.25)]

# ---------- yardimci: silindir/koni ----------
def cone(name, r1, r2, depth, loc, direction=None, verts=10):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2,
                                    depth=depth, location=loc)
    o = bpy.context.active_object
    o.name = name
    if direction is not None:
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(
            Vector(direction).normalized())
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(BARK)
    return o

# ---------- tac: metaball kubbe + puf yumrular ----------
CENTER = Vector((0, 0, 2.15))
RADII = Vector((1.45, 1.40, 1.15))

mb = bpy.data.metaballs.new("CanopyMB")
mb.resolution = 0.07
mb.render_resolution = 0.07
el = mb.elements.new()  # Blender 5.3'te yeni metaball 0 elemanli gelir
el.type = 'ELLIPSOID'
el.co = CENTER
el.size_x, el.size_y, el.size_z = RADII.x, RADII.y, RADII.z
el.stiffness = 1.6

bumps = []
N = 58
golden = math.pi * (3 - math.sqrt(5))
for i in range(N):
    y = 1 - (i / float(N - 1)) * 2
    r = math.sqrt(max(0.0, 1 - y * y))
    th = golden * i
    d = Vector((math.cos(th) * r, math.sin(th) * r, y))
    if d.z < -0.55:
        continue
    pos = CENTER + Vector((d.x * RADII.x, d.y * RADII.y, d.z * RADII.z)) * 0.96
    br = random.uniform(0.36, 0.58)
    e = mb.elements.new()
    e.type = 'BALL'
    e.co = pos
    e.radius = br
    e.stiffness = 1.1
    bumps.append((pos, br, d))

canopy_obj = bpy.data.objects.new("Canopy", mb)
bpy.context.collection.objects.link(canopy_obj)
bpy.ops.object.select_all(action='DESELECT')
canopy_obj.select_set(True)
bpy.context.view_layer.objects.active = canopy_obj
bpy.ops.object.convert(target='MESH')
canopy = bpy.context.active_object
canopy.name = "Canopy"

# hafif yuzey puruzu
tex = bpy.data.textures.new("BumpTex", type='CLOUDS')
tex.noise_scale = 0.30
tex.noise_depth = 2
mod = canopy.modifiers.new("Yumru", 'DISPLACE')
mod.texture = tex
mod.strength = 0.04
mod.mid_level = 0.5
bpy.ops.object.modifier_apply(modifier=mod.name)

# yukseklige gore 4 yesil bant (kenarlar hafif daginik)
for gm in GREENS:
    canopy.data.materials.append(gm)
for p in canopy.data.polygons:
    p.use_smooth = True
    t = (p.center.z - 1.05) / (3.30 - 1.05)
    t = max(0.0, min(1.0, t + random.uniform(-0.015, 0.015)))
    p.material_index = min(3, int(t * 4))

# ---------- elmalar: tac aginin gercek yuzeyinden bulunur ----------
def add_apple(pos, r, up, stem_len=0.55):
    up = up.normalized()
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=pos)
    a = bpy.context.active_object
    a.name = "Apple"
    a.rotation_mode = 'QUATERNION'
    a.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(up)
    a.scale = (1.0, 1.0, 0.88)
    for p in a.data.polygons:
        p.use_smooth = True
    a.data.materials.append(random.choice(APPLE_MATS))
    depth = r * stem_len
    cone("Stem", r * 0.09, r * 0.06, depth,
         pos + up * (r * 0.80 + depth * 0.5), (up.x, up.y, up.z), verts=6)
    return a

# tac vertex'leri DUNYA konumuyla oku (transform ne olursa olsun dogru)
bpy.context.view_layer.update()
_mw = canopy.matrix_world
CENTER_W = _mw @ CENTER
_rel = []
for v in canopy.data.vertices:
    cw = _mw @ v.co
    rel = cw - CENTER_W
    ln = rel.length
    _rel.append((cw, rel / ln if ln > 1e-6 else rel, ln))
print("VERTEX SAYISI:", len(_rel), "MERKEZ:", tuple(round(x, 2) for x in CENTER_W))

def ellipsoid_normal(pt):
    n = Vector(((pt.x - CENTER_W.x) / (RADII.x ** 2),
                (pt.y - CENTER_W.y) / (RADII.y ** 2),
                (pt.z - CENTER_W.z) / (RADII.z ** 2)))
    return n.normalized()

def surface_point(d):
    best = None
    best_len = -1.0
    for co, nd, ln in _rel:
        if nd.dot(d) > 0.965 and ln > best_len:
            best_len = ln
            best = co
    if best is None:  # yedek: elipsoid yuzeyi
        best = CENTER_W + Vector((d.x * RADII.x, d.y * RADII.y, d.z * RADII.z))
    return best, ellipsoid_normal(best)

print("UST ORNEK:", tuple(round(x, 2) for x in surface_point(Vector((0, 0, 1)))[0]))

dirs = [d for _pos, _br, d in bumps]
random.shuffle(dirs)

# yuzey elmalari: iri ve bol
count = 0
for d in dirs:
    if count >= 34:
        break
    loc, normal = surface_point(d)
    if loc.z < 1.25:
        continue
    ar = random.uniform(0.180, 0.225)
    add_apple(loc + normal * (ar * 0.45), ar, normal)
    count += 1

# alt kenardan sarkan elmalar (10 numaradaki gibi)
low_dirs = sorted([d for d in dirs if d.z < -0.05], key=lambda v: v.z)
hung = 0
for d in low_dirs:
    if hung >= 8:
        break
    loc, normal = surface_point(d)
    if loc.z < 1.05:
        continue
    ar = random.uniform(0.165, 0.205)
    hang = Vector((d.x * 0.4, d.y * 0.4, -1.0)).normalized()
    add_apple(loc + hang * (ar * 0.95), ar, -hang, stem_len=1.5)
    hung += 1

for _ in range(3):  # yere dusmus elmalar
    ang = random.uniform(0, math.tau)
    rr = random.uniform(0.50, 0.85)
    add_apple(Vector((math.cos(ang) * rr, math.sin(ang) * rr, 0.10)), 0.12,
              Vector((0, 0, 1)))
print("Elma sayisi -> yuzey:", count, "sarkan:", hung)

# ---------- govde: flare kok + govde + dallar ----------
cone("Flare", 0.32, 0.18, 0.44, (0, 0, 0.22), verts=12)
cone("Trunk", 0.185, 0.115, 1.12, (0, 0, 0.68), verts=12)
for a in (0.4, 1.9, 3.4, 4.9):
    cone("Root", 0.10, 0.028, 0.44,
         (math.cos(a) * 0.16, math.sin(a) * 0.16, 0.05),
         (math.cos(a) * 0.92, math.sin(a) * 0.92, -0.39), verts=8)
for a in (0.5, 2.1, 3.7, 5.3):
    cone("Branch", 0.085, 0.040, 0.95,
         (math.cos(a) * 0.28, math.sin(a) * 0.28, 1.52),
         (math.cos(a) * 0.62, math.sin(a) * 0.62, 0.78), verts=8)

# ---------- olcegi uygula ----------
for o in list(bpy.data.objects):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    o.scale = (o.scale[0] * S, o.scale[1] * S, o.scale[2] * S)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

# ---------- export ----------
def out_path(filename):
    home = os.path.expanduser("~")
    for folder in ("Desktop", "Masaüstü", "Documents", "Belgeler"):
        p = os.path.join(home, folder)
        if os.path.isdir(p):
            return os.path.join(p, filename)
    return os.path.join(home, filename)

glb_path = out_path("apple-tree-blender.glb")
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB',
                          use_selection=True, export_apply=True,
                          export_materials='EXPORT')
bpy.ops.wm.save_as_mainfile(filepath=out_path("apple-tree-blender.blend"))
print("✅ BİTTİ! Dosya:", glb_path)
