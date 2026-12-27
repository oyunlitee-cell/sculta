# Tavuk - Blender 5.3 bpy scripti (HAREKETLI: gagalama + yurume animasyonlariyla)
# Calistirma: Betik sekmesi > metnin tamamini sil (Ctrl+A) > yapistir > Betik Calistir (play)
# Sonuc: chicken-blender.glb Masaustu/Desktop'a cikar (2 animasyon: IdlePeck, WalkCycle)
import bpy, math, os
from mathutils import Vector, Euler

print("=== TAVUK v1 (animasyonlu) basladi ===")
bpy.context.scene.render.fps = 24

# ---------- sahneyi temizle ----------
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for coll in (bpy.data.materials, bpy.data.meshes, bpy.data.actions):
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

WHITE  = make_mat("ChickenWhite",  (0.96, 0.94, 0.88), 0.8)
CREAM  = make_mat("ChickenCream",  (0.88, 0.80, 0.66), 0.85)
RED    = make_mat("ChickenRed",    (0.90, 0.16, 0.12), 0.5)
ORANGE = make_mat("ChickenOrange", (0.95, 0.55, 0.16), 0.6)
BLACK  = make_mat("ChickenEye",    (0.07, 0.06, 0.06), 0.35)

# ---------- objeler ----------
def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.location = loc
    if parent: parent_to(o, parent)
    return o

def parent_to(child, par):
    bpy.context.view_layer.update()
    child.parent = par
    child.matrix_parent_inverse = par.matrix_world.inverted()

def sphere(name, r, loc, mat, parent=None, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, radius=r, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    if mat: o.data.materials.append(mat)
    if parent: parent_to(o, parent)
    return o

def cone(name, r1, r2, depth, loc, mat, parent=None, rot_euler=None, rot_quat=None, verts=10):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=loc)
    o = bpy.context.active_object
    o.name = name
    if rot_quat is not None:
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = rot_quat
    elif rot_euler is not None:
        o.rotation_euler = rot_euler
    if mat: o.data.materials.append(mat)
    if parent: parent_to(o, parent)
    return o

chicken = empty("Chicken", (0, 0, 0))
head_p  = empty("HeadPivot", (0.40, 0, 0.98), chicken)
wingL_p = empty("WingLPivot", (-0.02, 0.40, 0.72), chicken)
wingR_p = empty("WingRPivot", (-0.02, -0.40, 0.72), chicken)
tail_p  = empty("TailPivot", (-0.34, 0, 0.92), chicken)
legL_p  = empty("LegLPivot", (0.06, 0.17, 0.42), chicken)
legR_p  = empty("LegRPivot", (0.06, -0.17, 0.42), chicken)

sphere("Body", 0.5, (0, 0, 0.68), WHITE, chicken, scale=(1.12, 0.96, 1.02))
sphere("Neck", 0.3, (0.34, 0, 0.98), WHITE, chicken, scale=(1.0, 0.85, 1.15))
sphere("Head", 0.27, (0.50, 0, 1.18), WHITE, head_p, scale=(1.02, 0.95, 1.0))
cone("Beak", 0.085, 0.012, 0.30, (0.83, 0, 1.14), ORANGE, head_p,
     rot_euler=(0, math.radians(90), 0), verts=8)
for i, (cx, cz, r) in enumerate([(0.62, 1.42, 0.075), (0.52, 1.47, 0.095), (0.42, 1.42, 0.075)]):
    sphere(f"Comb{i+1}", r, (cx, 0, cz), RED, head_p)
sphere("Wattle", 0.075, (0.66, 0, 0.92), RED, head_p, scale=(1, 0.8, 1.25))
sphere("EyeL", 0.042, (0.68, 0.20, 1.22), BLACK, head_p)
sphere("EyeR", 0.042, (0.68, -0.20, 1.22), BLACK, head_p)

sphere("WingL", 0.30, (-0.02, 0.40, 0.66), CREAM, wingL_p, scale=(1.2, 0.38, 0.8))
sphere("WingR", 0.30, (-0.02, -0.40, 0.66), CREAM, wingR_p, scale=(1.2, 0.38, 0.8))

base = Vector((-0.34, 0, 0.92))
for i, az in enumerate([-28, 0, 28]):
    q = Euler((0, math.radians(-58), math.radians(az)), 'XYZ').to_quaternion()
    cen = base + (q @ Vector((0, 0, 1))) * 0.24
    cone(f"Tail{i+1}", 0.085, 0.012, 0.48, cen, WHITE if az == 0 else CREAM, tail_p,
         rot_quat=q, verts=7)

for piv, sy, tag in ((legL_p, 0.17, "L"), (legR_p, -0.17, "R")):
    cone(f"Leg{tag}", 0.030, 0.042, 0.40, (0.06, sy, 0.20), ORANGE, piv, verts=6)
    sphere(f"Foot{tag}", 0.085, (0.10, sy, 0.03), ORANGE, piv, scale=(1.5, 1.15, 0.4))

# ---------- animasyon yardimcilari ----------
def new_action(obj, name):
    act = bpy.data.actions.new(name)
    obj.animation_data_create()
    obj.animation_data.action = act
    return act

def to_nla(obj, act, track_name, end_frame):
    obj.animation_data.action = None
    tr = obj.animation_data.nla_tracks.new()
    tr.name = track_name
    st = tr.strips.new(act.name, 0, act)
    st.frame_start = 0
    st.frame_end = end_frame
    if hasattr(st, "action_slot") and getattr(act, "slots", None):
        try: st.action_slot = act.slots[0]
        except Exception: pass

def anim_rot(obj, keys):
    for f, (x, y, z) in keys:
        obj.rotation_euler = (x, y, z)
        obj.keyframe_insert("rotation_euler", frame=f)

def anim_loc(obj, keys):
    for f, (x, y, z) in keys:
        obj.location = (x, y, z)
        obj.keyframe_insert("location", frame=f)

D = math.radians
# ----- WalkCycle (48 kare, dongu) -----
a = new_action(legL_p, "LegL_Walk"); anim_rot(legL_p, [(0,(0,0.45,0)),(12,(0,0,0)),(24,(0,-0.45,0)),(36,(0,0,0)),(48,(0,0.45,0))]); to_nla(legL_p, a, "WalkCycle", 48)
a = new_action(legR_p, "LegR_Walk"); anim_rot(legR_p, [(0,(0,-0.45,0)),(12,(0,0,0)),(24,(0,0.45,0)),(36,(0,0,0)),(48,(0,-0.45,0))]); to_nla(legR_p, a, "WalkCycle", 48)
a = new_action(chicken, "Body_Walk")
anim_loc(chicken, [(0,(0,0,0.03)),(12,(0,0,0.0)),(24,(0,0,0.03)),(36,(0,0,0.0)),(48,(0,0,0.03))])
anim_rot(chicken, [(0,(0,0.03,0.05)),(12,(0,0,0)),(24,(0,-0.03,-0.05)),(36,(0,0,0)),(48,(0,0.03,0.05))])
to_nla(chicken, a, "WalkCycle", 48)
a = new_action(head_p, "Head_Walk"); anim_rot(head_p, [(0,(0,0.18,0.05)),(12,(0,-0.05,0)),(24,(0,0.18,-0.05)),(36,(0,-0.05,0)),(48,(0,0.18,0.05))]); to_nla(head_p, a, "WalkCycle", 48)
a = new_action(wingL_p, "WingL_Walk"); anim_rot(wingL_p, [(0,(0.10,0,0)),(24,(-0.06,0,0)),(48,(0.10,0,0))]); to_nla(wingL_p, a, "WalkCycle", 48)
a = new_action(wingR_p, "WingR_Walk"); anim_rot(wingR_p, [(0,(-0.10,0,0)),(24,(0.06,0,0)),(48,(-0.10,0,0))]); to_nla(wingR_p, a, "WalkCycle", 48)
a = new_action(tail_p, "Tail_Walk"); anim_rot(tail_p, [(0,(0,0.12,-0.08)),(24,(0,-0.12,0.08)),(48,(0,0.12,-0.08))]); to_nla(tail_p, a, "WalkCycle", 48)

# ----- IdlePeck (96 kare: gagalar + kuyruk sallar) -----
a = new_action(head_p, "Head_Idle")
anim_rot(head_p, [(0,(0,0.05,0.06)),(18,(0,0.05,0.02)),(24,(0,0.62,0)),(30,(0,0.05,-0.02)),
                  (48,(0,0.05,-0.06)),(52,(0,0.05,-0.02)),(58,(0,0.62,0)),(64,(0,0.05,0.02)),
                  (96,(0,0.05,0.06))])
to_nla(head_p, a, "IdlePeck", 96)
a = new_action(chicken, "Body_Idle"); anim_rot(chicken, [(0,(0,0,0)),(48,(0,0.03,0)),(96,(0,0,0))]); to_nla(chicken, a, "IdlePeck", 96)
a = new_action(tail_p, "Tail_Idle"); anim_rot(tail_p, [(0,(0,0.08,0.14)),(24,(0,0.02,-0.14)),(48,(0,0.08,0.14)),(72,(0,0.02,-0.14)),(96,(0,0.08,0.14))]); to_nla(tail_p, a, "IdlePeck", 96)
a = new_action(wingL_p, "WingL_Idle"); anim_rot(wingL_p, [(0,(0.03,0,0)),(48,(-0.03,0,0)),(96,(0.03,0,0))]); to_nla(wingL_p, a, "IdlePeck", 96)
a = new_action(wingR_p, "WingR_Idle"); anim_rot(wingR_p, [(0,(-0.03,0,0)),(48,(0.03,0,0)),(96,(-0.03,0,0))]); to_nla(wingR_p, a, "IdlePeck", 96)

print("ANIMASYONLAR:", [x.name for x in bpy.data.actions])

# ---------- export ----------
def out_path(filename):
    home = os.path.expanduser("~")
    for folder in ("Desktop", "Masaüstü", "Documents", "Belgeler"):
        p = os.path.join(home, folder)
        if os.path.isdir(p):
            return os.path.join(p, filename)
    return os.path.join(home, filename)

glb_path = out_path("chicken-blender.glb")
bpy.ops.object.select_all(action='SELECT')
try:
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB', use_selection=True,
                              export_apply=True, export_materials='EXPORT',
                              export_animation_mode='NLA_TRACKS')
    print("export modu: NLA_TRACKS")
except TypeError:
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB', use_selection=True,
                              export_apply=True, export_materials='EXPORT')
    print("export modu: varsayilan")
bpy.ops.wm.save_as_mainfile(filepath=out_path("chicken-blender.blend"))
print("✅ BİTTİ! Dosya:", glb_path)
