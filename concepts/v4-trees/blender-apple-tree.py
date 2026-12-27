# Elma agaci - Blender 5.3 bpy scripti v3.2 (referans: tek kubbe tac, yuzeyde elmalar, flare kok)
# Calistirma: Betik sekmesi > New > bu kodun tamami yapistir > Betik Calistir (play)
# Sonuc: apple-tree-blender.glb Masaustu/Desktop klasorune cikar
import bpy, math, os, random
from mathutils import Vector

random.seed(7)
S = 2.0  # olcek: agac yaklasik 6.7 m olur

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
GREENS = [make_mat("LeafDeep", (0.30, 0.59, 0.22), 0.70),
          make_mat("LeafMid", (0.38, 0.68, 0.26), 0.65),
          make_mat("LeafLight", (0.48, 0.75, 0.30), 0.60),
          make_mat("LeafSun", (0.58, 0.82, 0.34), 0.55)]
APPLE_MATS = [make_mat("AppleRed", (0.95, 0.16, 0.12), 0.25),
              make_mat("AppleRed2", (0.97, 0.26, 0.15), 0.25)]

# ---------- tac: metaball kubbe + yuzey yumrulari ----------
CENTER = Vector((0, 0, 2.02))
RADII = Vector((1.52, 1.46, 1.22))

mb = bpy.data.metaballs.new("CanopyMB")
mb.resolution = 0.07
mb.render_resolution = 0.07
el = mb.elements.new()  # Blender 5.3'te yeni metaball 0 elemanli gelir
el.type = 'ELLIPSOID'
el.co = CENTER
el.size_x, el.size_y, el.size_z = RADII.x, RADII.y, RADII.z
el.stiffness = 1.6

bumps = []
N = 46
golden = math.pi * (3 - math.sqrt(5))
for i in range(N):
    y = 1 - (i / float(N - 1)) * 2
    r = math.sqrt(max(0.0, 1 - y * y))
    th = golden * i
    d = Vector((math.cos(th) * r, math.sin(th) * r, y))
    if d.z < -0.30:
        continue
    pos = CENTER + Vector((d.x * RADII.x, d.y * RADII.y, d.z * RADII.z)) * 0.94
    br = random.uniform(0.34, 0.54)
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
mod.strength = 0.045
mod.mid_level = 0.5
bpy.ops.object.modifier_apply(modifier=mod.name)

# yukseklige gore 4 yesil bant (kenarlar hafif daginik)
for gm in GREENS:
    canopy.data.materials.append(gm)
for p in canopy.data.polygons:
    p.use_smooth = True
    t = (p.center.z - 0.95) / (3.25 - 0.95)
    t = max(0.0, min(1.0, t + random.uniform(-0.06, 0.06)))
    p.material_index = min(3, int(t * 4))

# ---------- elmalar: gercek yuzeye raycast ile oturtulur ----------
def add_apple(pos, r):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=pos)
    a = bpy.context.active_object
    a.name = "Apple"
    a.scale = (1.0, 1.0, random.uniform(0.90, 1.05))
    for p in a.data.polygons:
        p.use_smooth = True
    a.data.materials.append(random.choice(APPLE_MATS))
    return a

bpy.context.view_layer.update()
depsgraph = bpy.context.evaluated_depsgraph_get()
canopy_eval = canopy.evaluated_get(depsgraph)
apple_dirs = [d for _pos, _br, d in bumps]
random.shuffle(apple_dirs)
points = []
for d in apple_dirs:
    if len(points) >= 44:
        break
    origin = CENTER + d * 5.0
    loc = None
    normal = d
    try:
        hit, loc2, normal2, _idx = canopy_eval.ray_cast(origin, -d, distance=12.0)
        if hit:
            loc, normal = loc2, normal2
    except Exception:
        pass
    if loc is None:  # yedek: elipsoid yuzeyi
        loc = CENTER + Vector((d.x * RADII.x, d.y * RADII.y, d.z * RADII.z)) * 1.05
    if loc.z < 1.18:
        continue
    points.append((loc, normal))
for loc, normal in points:
    ar = random.uniform(0.085, 0.110)
    add_apple(loc - normal * (ar * 0.40), ar)

for _ in range(3):  # yere dusmus elmalar
    ang = random.uniform(0, math.tau)
    rr = random.uniform(0.45, 0.78)
    add_apple(Vector((math.cos(ang) * rr, math.sin(ang) * rr, 0.075)), 0.085)

# ---------- govde: flare kok + govde + dallar ----------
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

cone("Flare", 0.30, 0.17, 0.42, (0, 0, 0.21), verts=12)
cone("Trunk", 0.165, 0.105, 1.02, (0, 0, 0.62), verts=12)
for a in (0.4, 1.9, 3.4, 4.9):
    cone("Root", 0.10, 0.028, 0.44,
         (math.cos(a) * 0.16, math.sin(a) * 0.16, 0.05),
         (math.cos(a) * 0.92, math.sin(a) * 0.92, -0.39), verts=8)
for a in (0.5, 2.1, 3.7, 5.3):
    cone("Branch", 0.085, 0.040, 0.95,
         (math.cos(a) * 0.28, math.sin(a) * 0.28, 1.42),
         (math.cos(a) * 0.62, math.sin(a) * 0.62, 0.78), verts=8)

# ---------- olcegi uygula ----------
for o in list(bpy.data.objects):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    o.scale = (S, S, S)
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
