# -*- coding: utf-8 -*-
"""
Blender elma ağacı uretici (bpy scripti) — Blender 5.x ile uyumlu.
KULLANIM: Blender'da ustten "Scripting" sekmesine tıkla -> "Open" (Ac) ile bu dosyayi sec
-> "Run Script" (calistir) butonuna bas. Agac sahneye kurulur, GLB masaustune cikar.
Calistirmadan sonra "apple-tree-blender.glb" dosyasini sohbete surukleyip at;
oyuna ben koyarim. Boyu degistirmek icin alttaki S degerini degistir (1 = ~3.9 m, 2 = ~7.8 m).
Tasarim: metaball bulut tac cekirdegi + yuzeyde tomurcuk puflar + gomulu elmalar + kalin govde.
"""
import bpy
import math
import os
import random
from mathutils import Vector

S = 2.0  # boy carpani (1 = ~3.9 m, 2 = ~7.8 m)
R = random.Random(42)
TREE = []


def srgb(c):
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


def make_mat(name, rgb, roughness=0.7):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*srgb(rgb), 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = 0.0
    return m


BARK = None
GREENS = []
APPLE_MATS = []


def setup_materials():
    global BARK, GREENS, APPLE_MATS
    BARK = make_mat("Bark", (0.45, 0.30, 0.18), 0.9)
    GREENS = [make_mat("LeafDeep", (0.22, 0.52, 0.20), 0.7),
              make_mat("LeafMid", (0.34, 0.66, 0.24), 0.65),
              make_mat("LeafLight", (0.50, 0.77, 0.28), 0.6),
              make_mat("LeafSun", (0.64, 0.86, 0.36), 0.55)]
    APPLE_MATS = [make_mat("AppleRed", (0.95, 0.16, 0.12), 0.25),
                  make_mat("AppleRed2", (0.97, 0.26, 0.15), 0.25)]


def green_by_height(z, jit=0):
    if z > 3.25: b = 3
    elif z > 2.75: b = 2
    elif z > 2.15: b = 1
    else: b = 0
    return GREENS[max(0, min(3, b + jit))]


def finish(ob, mat=None, smooth=True):
    if mat:
        ob.data.materials.append(mat)
    if smooth:
        bpy.context.view_layer.objects.active = ob
        try:
            bpy.ops.object.shade_smooth()
        except Exception:
            pass
    TREE.append(ob)
    return ob


def cone_between(a, b, r1, r2, verts=8, mat=None):
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=d.length,
                                    location=(a + b) / 2)
    ob = bpy.context.active_object
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = d.normalized().to_track_quat('Z', 'Y')
    return finish(ob, mat, smooth=False)


def build_trunk():
    cone_between((0, 0, -0.05), (0, 0, 0.35), 0.34, 0.24, 9, BARK)          # kok genislemesi
    cone_between((0, 0, 0.30), (0.05, 0, 1.55), 0.24, 0.09, 9, BARK)          # govde
    for azd in (30, 120, 210, 300):                                            # kok cikintilari
        azr = math.radians(azd)
        cone_between((0.30 * math.cos(azr), 0.30 * math.sin(azr), 0.02),
                     (0.05 * math.cos(azr), 0.05 * math.sin(azr), 0.30), 0.05, 0.10, 6, BARK)
    S0 = Vector((0.04, 0, 1.35))                                               # gorunur dallar
    for azd, tilt, ln in [(25, 38, 1.15), (140, 44, 1.05), (255, 36, 1.10)]:
        azr, tir = math.radians(azd), math.radians(tilt)
        d = Vector((math.sin(tir) * math.cos(azr), math.sin(tir) * math.sin(azr), math.cos(tir)))
        cone_between(S0, S0 + d * ln, 0.075, 0.032, 7, BARK)


CORES = [((0.00, 0.00, 2.75), 1.00), ((-0.85, 0.20, 2.45), 0.74), ((0.90, -0.15, 2.50), 0.78),
         ((0.10, 0.85, 2.35), 0.70), ((-0.10, -0.85, 2.45), 0.72), ((0.55, 0.45, 3.15), 0.66),
         ((-0.50, -0.40, 3.10), 0.62)]


def build_canopy():
    # metaball cekirdek: toplar tek kaynasik bulut yuzeyine donusur
    mb = bpy.data.metaballs.new("CanopyMeta")
    mb.resolution = 0.09
    mb.render_resolution = 0.06
    ob = bpy.data.objects.new("CanopyCore", mb)
    bpy.context.scene.collection.objects.link(ob)
    for i, (C, r) in enumerate(CORES):
        el = mb.elements.new()  # Blender 5.3: yeni metaball 0 elemanli gelir
        el.co = C
        el.radius = r * 0.98
        el.stiffness = 1.6
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.convert(target='MESH')
    ob = bpy.context.active_object
    ob.name = "CanopyCore"
    finish(ob, GREENS[0], smooth=True)
    # hafif yaprak dokusu: clouds noise ile displacement (varsa)
    try:
        tex = bpy.data.textures.new("LeafNoise", type='CLOUDS')
        tex.noise_scale = 0.45
        mod = ob.modifiers.new("LeafBumps", 'DISPLACE')
        mod.texture = tex
        mod.strength = 0.05
        mod.mid_level = 0.5
    except Exception as e:
        print("Noise atlandi:", e)
    # tomurcuk puflar (brokoli kumesi)
    CC = Vector((0, 0, 2.65))
    puffs = []
    for ci, (C, r) in enumerate(CORES):
        cnt = 9 if r > 0.8 else 7
        for i in range(cnt):
            yy = 1.0 - (i + 0.5) / cnt * 1.7
            rad = math.sqrt(max(0.0, 1 - yy * yy))
            th = i * 2.399963 + ci * 1.3
            d = Vector((rad * math.cos(th), rad * math.sin(th), yy))
            pr = r * R.uniform(0.30, 0.43)
            pc = Vector(C) + d * (r * 0.78)
            puffs.append((pc, pr))
    for pc, pr in puffs:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=pr, location=pc)
        pob = bpy.context.active_object
        pob.scale = (R.uniform(0.92, 1.1), R.uniform(0.92, 1.1), R.uniform(0.8, 0.95))
        pob.rotation_euler = (R.uniform(0, 3), R.uniform(0, 3), R.uniform(0, 3))
        jit = R.choice([-1, 0, 0, 1])
        finish(pob, green_by_height(pc.z + pr, jit), smooth=True)
    # elmalar: tomurcuklarin dis yuzeyine gomulu
    ai = 0
    for pi, (pc, pr) in enumerate(puffs):
        if pi % 2 == 1:
            continue
        v = pc - CC
        vl = v.length or 1.0
        ap = pc + v.normalized() * (pr * 0.78)
        if ap.z < 1.55:
            continue
        ar = R.uniform(0.078, 0.098)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=ar, location=ap)
        aob = bpy.context.active_object
        aob.scale = (1, 1, 1.06)
        ai += 1
        finish(aob, APPLE_MATS[ai % 2], smooth=True)
    for gx, gy in [(0.62, 0.5), (-0.58, 0.62), (0.22, -0.8)]:   # yere dusmus elmalar
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.068, location=(gx, gy, 0.062))
        finish(bpy.context.active_object, APPLE_MATS[0], smooth=True)


def out_path(filename):
    home = os.path.expanduser("~")
    for cand in [os.path.join(home, "Desktop"), os.path.join(home, "Masaüstü"),
                 os.path.join(home, "Documents"), os.path.join(home, "Belgeler"), home]:
        if os.path.isdir(cand):
            return os.path.join(cand, filename)
    return os.path.join(home, filename)


def main():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    setup_materials()
    build_trunk()
    build_canopy()
    if S != 1.0:  # boy carpani
        for ob in TREE:
            ob.location = ob.location * S
            ob.scale = (ob.scale.x * S, ob.scale.y * S, ob.scale.z * S)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in TREE:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = TREE[0]
    glb = out_path("apple-tree-blender.glb")
    try:
        bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', export_apply=True,
                                  export_selected_objects=True, export_yup=True)
    except TypeError:
        bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB')
    blend = out_path("apple-tree-blender.blend")
    try:
        bpy.ops.wm.save_as_mainfile(filepath=blend)
    except Exception as e:
        print("Blend kaydedilemedi:", e)
    print(">>> TAMAM! GLB:", glb)


main()
