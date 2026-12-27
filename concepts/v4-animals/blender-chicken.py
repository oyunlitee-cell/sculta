# Tavuk - Blender 5.3 bpy scripti v2 (GERCEKCI: damla govde, kivrimli kuyruk, katmanli kanat, parmakli ayak)
# Calistirma: Betik sekmesi > metnin tamamini sil (Ctrl+A) > yapistir > Betik Calistir (play)
# Sonuc: chicken-blender.glb Masaustu/Desktop'a cikar (2 animasyon: IdlePeck, WalkCycle)
import bpy, math, os
from mathutils import Vector, Euler

print("=== TAVUK v2 (gercekci) basladi ===")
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

def make_mat(name, rgb, roughness=0.7, bump=0.0, bump_scale=6.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs["Base Color"].default_value = (*srgb(rgb), 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = 0.0
    m.diffuse_color = (*srgb(rgb), 1.0)
    if bump > 0:  # tuy pürüzü (Blender'da gorunur, GLB'ye yumru olarak gecmez)
        tc = nt.nodes.new('ShaderNodeTexCoord')
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = bump_scale
        nz.inputs['Detail'].default_value = 3.0
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump
        bp.inputs['Distance'].default_value = 0.02
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], bsdf.inputs['Normal'])
    return m

WHITE  = make_mat("ChickenWhite",  (0.95, 0.93, 0.86), 0.75, bump=0.35, bump_scale=9.0)
CREAM  = make_mat("ChickenCream",  (0.86, 0.77, 0.61), 0.8,  bump=0.35, bump_scale=9.0)
BROWN  = make_mat("ChickenBrown",  (0.38, 0.28, 0.16), 0.7,  bump=0.3,  bump_scale=7.0)
RED    = make_mat("ChickenRed",    (0.88, 0.15, 0.11), 0.45)
ORANGE = make_mat("ChickenOrange", (0.92, 0.50, 0.14), 0.45)
DARKOR = make_mat("ChickenDarkOr", (0.80, 0.42, 0.10), 0.5)
AMBER  = make_mat("ChickenEye",    (0.82, 0.44, 0.09), 0.25)
BLACK  = make_mat("ChickenPupil",  (0.05, 0.04, 0.04), 0.2)
SCALY  = make_mat("ChickenLeg",    (0.76, 0.60, 0.34), 0.9,  bump=0.5,  bump_scale=14.0)

# ---------- yardimcilar ----------
def parent_to(child, par):
    bpy.context.view_layer.update()
    child.parent = par
    child.matrix_parent_inverse = par.matrix_world.inverted()

def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.location = loc
    if parent: parent_to(o, parent)
    return o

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

def catmull(points, samples):
    pts = [Vector(p) for p in points]
    ext = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(len(ext) - 3):
        p0, p1, p2, p3 = ext[i:i+4]
        for s in range(samples):
            t = s / samples; t2 = t * t; t3 = t2 * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(pts[-1])
    return out

def finish_mesh(name, verts, faces, mat, parent):
    mesh = bpy.data.meshes.new(name + "Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    for p in mesh.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(o)
    if mat: mesh.materials.append(mat)
    if parent: parent_to(o, parent)
    return o

def tube(name, pts, radii, mat, parent, sides=10, flat=1.0):
    verts = []; faces = []
    n = len(pts)
    for idx, (p, r) in enumerate(zip(pts, radii)):
        if idx == 0: tan = (pts[1] - pts[0]).normalized()
        elif idx == n - 1: tan = (pts[-1] - pts[-2]).normalized()
        else: tan = (pts[idx + 1] - pts[idx - 1]).normalized()
        ref = Vector((0, 0, 1)) if abs(tan.z) < 0.9 else Vector((1, 0, 0))
        u = tan.cross(ref).normalized()
        v = tan.cross(u).normalized()
        for i in range(sides):
            a = 2 * math.pi * i / sides
            d = u * math.cos(a) + v * (math.sin(a) * flat)
            verts.append(tuple(p + d * r))
    for j in range(n - 1):
        for i in range(sides):
            i2 = (i + 1) % sides
            a = j * sides + i; b = j * sides + i2; c = (j + 1) * sides + i2; dd = (j + 1) * sides + i
            faces.append((a, b, c)); faces.append((a, c, dd))
    return finish_mesh(name, verts, faces, mat, parent)

def radii_lerp(n, r0, r1, power=1.0):
    return [r0 + (r1 - r0) * ((i / (n - 1)) ** power) for i in range(n)]

def revolve_x(name, profile, mat, parent, sides=20):
    verts = []; faces = []
    for (x, r, zc) in profile:
        for i in range(sides):
            a = 2 * math.pi * i / sides
            verts.append((x, math.cos(a) * r * 0.92, zc + math.sin(a) * r))
    for j in range(len(profile) - 1):
        for i in range(sides):
            i2 = (i + 1) % sides
            a = j * sides + i; b = j * sides + i2; c = (j + 1) * sides + i2; dd = (j + 1) * sides + i
            faces.append((a, b, c)); faces.append((a, c, dd))
    # uç kapakları
    p0 = profile[0]; p1 = profile[-1]
    va = len(verts); verts.append((p0[0] - 0.03, 0, p0[2]))
    vb = len(verts); verts.append((p1[0] + 0.03, 0, p1[2]))
    last = (len(profile) - 1) * sides
    for i in range(sides):
        i2 = (i + 1) % sides
        faces.append((va, i2, i))
        faces.append((vb, last + i, last + i2))
    return finish_mesh(name, verts, faces, mat, parent)

# ---------- iskelet (eklemler) ----------
chicken = empty("Chicken", (0, 0, 0))
head_p  = empty("HeadPivot", (0.38, 0, 0.82), chicken)
wingL_p = empty("WingLPivot", (-0.02, 0.40, 0.72), chicken)
wingR_p = empty("WingRPivot", (-0.02, -0.40, 0.72), chicken)
tail_p  = empty("TailPivot", (-0.40, 0, 0.88), chicken)
legL_p  = empty("LegLPivot", (0.10, 0.16, 0.38), chicken)
legR_p  = empty("LegRPivot", (0.10, -0.16, 0.38), chicken)
footL_p = empty("FootLPivot", (0.08, 0.16, 0.10), legL_p)
footR_p = empty("FootRPivot", (0.08, -0.16, 0.10), legR_p)

# ---------- govde: damla profil donerek ----------
profile = [(-0.56, 0.03, 0.82), (-0.50, 0.18, 0.80), (-0.36, 0.34, 0.76), (-0.16, 0.45, 0.71),
           (0.04, 0.50, 0.68), (0.22, 0.49, 0.66), (0.38, 0.43, 0.64), (0.50, 0.32, 0.62),
           (0.57, 0.18, 0.61), (0.60, 0.04, 0.62)]
revolve_x("Body", profile, WHITE, chicken)

# boyun: S kivrimli boru (kafa eklemine bagli, gaga ile birlikte egilir)
neck_pts = catmull([(0.40, 0, 0.66), (0.52, 0, 0.92), (0.50, 0, 1.10), (0.55, 0, 1.22)], 4)
tube("Neck", neck_pts, radii_lerp(len(neck_pts), 0.17, 0.115), WHITE, head_p, sides=12)

# kafa ve yuz
sphere("Head", 0.24, (0.56, 0, 1.26), WHITE, head_p, scale=(1.08, 0.92, 1.0))
sphere("CheekL", 0.105, (0.50, 0.16, 1.18), WHITE, head_p)
sphere("CheekR", 0.105, (0.50, -0.16, 1.18), WHITE, head_p)
for nm, ln, base, tilt, mt in (("BeakUp", 0.24, Vector((0.74, 0, 1.24)), 96, ORANGE),
                               ("BeakLo", 0.16, Vector((0.72, 0, 1.17)), 102, DARKOR)):
    q = Euler((0, math.radians(tilt), 0), 'XYZ').to_quaternion()
    d = q @ Vector((0, 0, 1))
    cone(nm, 0.070 if nm == "BeakUp" else 0.050, 0.010, ln, tuple(base + d * (ln / 2)), mt, head_p,
         rot_quat=q, verts=8)
for i, (cx, cz, r) in enumerate([(0.66, 1.47, 0.055), (0.58, 1.52, 0.075), (0.50, 1.52, 0.070), (0.43, 1.48, 0.055)]):
    sphere(f"Comb{i+1}", r, (cx, 0, cz), RED, head_p, scale=(1, 0.45, 1))
for i, sy in enumerate([0.055, -0.055]):
    sphere(f"Wattle{i+1}", 0.060, (0.68, sy, 1.02), RED, head_p, scale=(0.9, 0.55, 1.3))
for i, sy in enumerate([0.165, -0.165]):
    sphere(f"Eye{i+1}", 0.048, (0.70, sy, 1.30), AMBER, head_p)
    sphere(f"Pupil{i+1}", 0.024, (0.725, sy * 1.18, 1.305), BLACK, head_p)

# kanatlar: 3 katmanli tuy dizisi
for piv, sgn in ((wingL_p, 1), (wingR_p, -1)):
    sphere(f"Wing{sgn}Main", 0.28, (-0.02, sgn * 0.42, 0.74), WHITE, piv, scale=(1.3, 0.32, 0.6))
    sphere(f"Wing{sgn}Mid",  0.26, (-0.14, sgn * 0.45, 0.64), CREAM, piv, scale=(1.25, 0.30, 0.55))
    sphere(f"Wing{sgn}Tip",  0.24, (-0.26, sgn * 0.44, 0.55), CREAM, piv, scale=(1.2, 0.28, 0.5))

# kuyruk: yassiltilmis kavisli orak tuyler + dip ortusu
sphere("TailCoverts", 0.22, (-0.42, 0, 0.88), CREAM, tail_p, scale=(1.2, 0.9, 0.7))
for k, fy in enumerate([-0.30, -0.15, 0.0, 0.15, 0.30]):
    grow = 1.0 + 0.16 * (1 - abs(fy) / 0.30)
    ctrl = [(-0.46, fy * 0.10, 0.92), (-0.68, fy * 0.45, 1.12), (-0.92, fy * 0.80, 1.20 * grow), (-1.10, fy * 1.05, 1.04 * grow)]
    pts = catmull(ctrl, 4)
    tube(f"TailFeather{k+1}", pts, radii_lerp(len(pts), 0.040, 0.006, 0.8),
         BROWN if k in (1, 2, 3) else CREAM, tail_p, sides=8, flat=0.45)

# bacaklar: baldir + ayak eklemi + 3 on 1 arka parmak
for piv, fpiv, sy, tag in ((legL_p, footL_p, 0.16, "L"), (legR_p, footR_p, -0.16, "R")):
    cone(f"Shin{tag}", 0.026, 0.038, 0.30, (0.09, sy, 0.24), SCALY, piv, verts=8)
    sphere(f"FootPad{tag}", 0.045, (0.08, sy, 0.045), SCALY, fpiv, scale=(1.3, 1.0, 0.6))
    for ti, yaw in enumerate([-26, 0, 26]):
        yr = math.radians(yaw)
        dx, dy = math.cos(yr), math.sin(yr)
        pts = catmull([(0.09, sy, 0.045), (0.09 + dx * 0.09, sy + dy * 0.09 * (1 if sy > 0 else -1) * 0.0 + dy * 0.09, 0.030),
                       (0.09 + dx * 0.17, sy + dy * 0.17, 0.014)], 3)
        tube(f"Toe{tag}{ti+1}", pts, radii_lerp(len(pts), 0.017, 0.007), SCALY, fpiv, sides=6)
    pts = catmull([(0.07, sy, 0.045), (0.0, sy, 0.030), (-0.06, sy, 0.016)], 3)
    tube(f"Toe{tag}Back", pts, radii_lerp(len(pts), 0.016, 0.007), SCALY, fpiv, sides=6)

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

def sampled_rot(obj, fn, frames):
    for f in frames:
        obj.rotation_euler = fn(f)
        obj.keyframe_insert("rotation_euler", frame=f)

def sampled_loc(obj, fn, frames):
    for f in frames:
        obj.location = fn(f)
        obj.keyframe_insert("location", frame=f)

WALK_F = list(range(0, 49, 4))
S2 = math.tau
# ----- WalkCycle (48k): sin orneklemeli akici yuruyus + kafa fırlatmasi -----
a = new_action(legL_p, "LegL_Walk"); sampled_rot(legL_p, lambda f: (0, 0.50 * math.sin(S2 * f / 48), 0), WALK_F); to_nla(legL_p, a, "WalkCycle", 48)
a = new_action(legR_p, "LegR_Walk"); sampled_rot(legR_p, lambda f: (0, -0.50 * math.sin(S2 * f / 48), 0), WALK_F); to_nla(legR_p, a, "WalkCycle", 48)
a = new_action(footL_p, "FootL_Walk"); sampled_rot(footL_p, lambda f: (0, -0.38 * math.sin(S2 * f / 48 - 0.7), 0), WALK_F); to_nla(footL_p, a, "WalkCycle", 48)
a = new_action(footR_p, "FootR_Walk"); sampled_rot(footR_p, lambda f: (0, 0.38 * math.sin(S2 * f / 48 - 0.7), 0), WALK_F); to_nla(footR_p, a, "WalkCycle", 48)
a = new_action(chicken, "Body_Walk")
sampled_loc(chicken, lambda f: (0, 0, 0.015 + 0.015 * math.sin(2 * S2 * f / 48)), WALK_F)
sampled_rot(chicken, lambda f: (0, 0.025 * math.sin(2 * S2 * f / 48), 0.04 * math.sin(S2 * f / 48)), WALK_F)
to_nla(chicken, a, "WalkCycle", 48)
a = new_action(head_p, "Head_Walk")
sampled_rot(head_p, lambda f: (0, 0.16 + 0.13 * math.sin(2 * S2 * f / 48 + 0.9), 0.05 * math.sin(S2 * f / 48)), WALK_F)
sampled_loc(head_p, lambda f: (0.38 + 0.035 * math.sin(2 * S2 * f / 48 + 0.9), 0, 0.82), WALK_F)
to_nla(head_p, a, "WalkCycle", 48)
a = new_action(wingL_p, "WingL_Walk"); sampled_rot(wingL_p, lambda f: (0.05 + 0.05 * math.sin(2 * S2 * f / 48), 0, 0), WALK_F); to_nla(wingL_p, a, "WalkCycle", 48)
a = new_action(wingR_p, "WingR_Walk"); sampled_rot(wingR_p, lambda f: (-0.05 - 0.05 * math.sin(2 * S2 * f / 48), 0, 0), WALK_F); to_nla(wingR_p, a, "WalkCycle", 48)
a = new_action(tail_p, "Tail_Walk"); sampled_rot(tail_p, lambda f: (0, 0.10 * math.sin(S2 * f / 48), 0.07 * math.sin(S2 * f / 48 + 1.2)), WALK_F); to_nla(tail_p, a, "WalkCycle", 48)

# ----- IdlePeck (96k): keskin gagalamalar + ileri fırlatma + etrafa bakinma -----
HEAD_BASE = (0.38, 0, 0.82)
a = new_action(head_p, "Head_Idle")
anim_rot(head_p, [(0,(0,0.05,0.07)),(18,(0,0.05,0.02)),(24,(0,0.62,0)),(30,(0,0.05,-0.03)),
                  (48,(0,0.05,-0.07)),(52,(0,0.05,-0.02)),(58,(0,0.62,0)),(64,(0,0.05,0.03)),
                  (80,(0,0.08,0.05)),(96,(0,0.05,0.07))])
anim_loc(head_p, [(0,HEAD_BASE),(18,HEAD_BASE),(24,(0.46,0,0.82)),(30,HEAD_BASE),
                  (52,HEAD_BASE),(58,(0.46,0,0.82)),(64,HEAD_BASE),(96,HEAD_BASE)])
to_nla(head_p, a, "IdlePeck", 96)
IDLE_F = list(range(0, 97, 4))
a = new_action(chicken, "Body_Idle"); sampled_rot(chicken, lambda f: (0, 0.02 * math.sin(S2 * f / 48), 0), IDLE_F); to_nla(chicken, a, "IdlePeck", 96)
a = new_action(tail_p, "Tail_Idle"); sampled_rot(tail_p, lambda f: (0, 0.05 + 0.04 * math.sin(S2 * f / 48), 0.13 * math.sin(2 * S2 * f / 96 + 0.5)), IDLE_F); to_nla(tail_p, a, "IdlePeck", 96)
a = new_action(wingL_p, "WingL_Idle"); sampled_rot(wingL_p, lambda f: (0.03 * math.sin(S2 * f / 48), 0, 0), IDLE_F); to_nla(wingL_p, a, "IdlePeck", 96)
a = new_action(wingR_p, "WingR_Idle"); sampled_rot(wingR_p, lambda f: (-0.03 * math.sin(S2 * f / 48), 0, 0), IDLE_F); to_nla(wingR_p, a, "IdlePeck", 96)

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
