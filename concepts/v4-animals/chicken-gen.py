#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
v4 tavuk v2 — DETAYLI Sculta ureteci (Z-up, metre, on +X).
Tarz: dik duruslu beyaz Leghorn tipi tavuk (internet anatomisi referansli):
tek ibik (5 uclu), iki loblu gerdan, beyaz kulak memesi, kehribar goz +
bebek, iki parcali gaga + burun delikleri, uzun dik boyun + boyun tuyleri,
pullu tuy desenli gogus/sirt/kanat, katmanli kanat (3 sira), dik yelpaze
kuyruk (5 govde tuyu + ortu), tuylu bud + pullu bilezikli bacaks + 3 on
1 arka parmak + tirnaklar. Tavuk (disisi): orak kuyruk yok, mahmuz yok denecek
kucuk tomurcuk, ibik tek bicak.
Boy ~1.65 m (oyun icin karikatu polite iri, araziye uygun).
Calistirma: python3 chicken-gen.py  -> chicken-v4.sculta
Sonra: npx -y sculta-3d eval --strict --scene --out game-v4/models/chicken-v4.glb \
       --render preview-chicken-iso.png --view iso chicken-v4.sculta
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))

def n(v): return '%g' % v

def mat(name, color, roughness=0.7):
    return f'mat("{name}", color={color}, metallic=0, roughness={roughness})'

WHITE  = mat("chicken_white_v4",  (0.97, 0.95, 0.90), 0.8)
CREAM  = mat("chicken_cream_v4",  (0.95, 0.91, 0.82), 0.85)
SHADE  = mat("chicken_shade_v4",  (0.92, 0.87, 0.75), 0.9)
RED    = mat("chicken_red_v4",    (0.92, 0.14, 0.10), 0.45)
RED_DK = mat("chicken_reddk_v4",  (0.84, 0.09, 0.13), 0.5)
SKIN   = mat("chicken_skin_v4",   (0.92, 0.45, 0.30), 0.6)
EARL   = mat("chicken_ear_v4",    (0.98, 0.92, 0.86), 0.6)
BEAK   = mat("chicken_beak_v4",   (0.97, 0.66, 0.16), 0.45)
BEAK_DK= mat("chicken_beakdk_v4", (0.82, 0.48, 0.14), 0.55)
LEG    = mat("chicken_leg_v4",    (0.93, 0.73, 0.36), 0.7)
LEG_DK = mat("chicken_legdk_v4",  (0.85, 0.66, 0.32), 0.8)
AMBER  = mat("chicken_eye_v4",    (0.90, 0.45, 0.08), 0.3)
BLACK  = mat("chicken_pupil_v4",  (0.06, 0.05, 0.05), 0.25)
HORN   = mat("chicken_claw_v4",   (0.35, 0.28, 0.20), 0.6)

L = ["# v4 tavuk v2: detayli dik beyaz tavuk, boy ~1.65 m.\n"]
cnt = [0]
def part(name, expr, m):
    L.append(f"{name} = {expr} | {m}")
    cnt[0] += 1

def sph(name, r, scale, mv, m, rot=None, segs=10, rings=8, smooth=True):
    e = f"sphere({n(r)}, segs={segs}, rings={rings}) | scale({n(scale[0])}, {n(scale[1])}, {n(scale[2])})"
    if rot: e += f" | rot({n(rot[0])}, {n(rot[1])}, {n(rot[2])})"
    e += f" | move({n(mv[0])}, {n(mv[1])}, {n(mv[2])})"
    if smooth: e += " | smooth(35)"
    part(name, e, m)

def cone(name, r1, r2, h, pre_rot, mv, m, segs=8, pre_move_z=0.0):
    e = f"cone({n(r1)}, {n(r2)}, {n(h)}, segs={segs})"
    if pre_move_z: e += f" | move(0, 0, {n(pre_move_z)})"
    e += f" | rot({n(pre_rot[0])}, {n(pre_rot[1])}, {n(pre_rot[2])}) | move({n(mv[0])}, {n(mv[1])}, {n(mv[2])})"
    part(name, e, m)

# ---------------- govde cekirdegi ----------------
sph("body", 0.5, (1.08, 0.88, 0.78), (-0.05, 0, 0.74), WHITE, segs=14, rings=12)
# gogus (breast): on-alt dolgun
sph("breast", 0.33, (0.95, 0.90, 1.20), (0.33, 0, 0.76), WHITE, segs=12, rings=10)
# sirt / eyer (saddle): ust-arka
sph("saddle", 0.34, (1.25, 0.82, 0.68), (-0.20, 0, 0.96), WHITE, segs=12, rings=10)
# kursak/boyun basi (crop)
sph("crop", 0.24, (1.0, 0.82, 1.25), (0.38, 0, 0.98), WHITE)

# ---------------- dik boyun ----------------
sph("neck1", 0.19, (1.0, 0.82, 1.2), (0.42, 0, 1.08), WHITE)
sph("neck2", 0.165, (1.0, 0.82, 1.2), (0.46, 0, 1.20), WHITE)
sph("neck3", 0.145, (1.0, 0.85, 1.15), (0.49, 0, 1.31), WHITE)

# ---------------- kafa ----------------
sph("head", 0.18, (1.08, 0.90, 1.02), (0.52, 0, 1.40), WHITE, segs=12, rings=10)
for tag, sy in (("L", 0.115), ("R", -0.115)):
    sph(f"cheek{tag}", 0.09, (1.0, 0.6, 1.0), (0.47, sy, 1.33), WHITE, segs=8, rings=6)

# ibik: dip seridi + 5 uc (tek bicak, yassiltilmis)
sph("comb_base", 0.09, (1.7, 0.35, 0.7), (0.50, 0, 1.555), RED, segs=10, rings=8)
for i, (cx, cz, r) in enumerate([(0.66, 1.585, 0.050), (0.58, 1.625, 0.068), (0.50, 1.645, 0.075),
                                  (0.42, 1.630, 0.066), (0.35, 1.595, 0.052)]):
    sph(f"comb{i+1}", r, (0.9, 0.38, 1.15), (cx, 0, cz), RED, segs=8, rings=6)

# gaga: ust + alt parca, burun delikleri
cone("beak_up", 0.062, 0.008, 0.24, (0, 102, 0), (0.66, 0, 1.36), BEAK, pre_move_z=0.10)
cone("beak_lo", 0.045, 0.008, 0.13, (0, 105, 0), (0.645, 0, 1.315), BEAK_DK, pre_move_z=0.055)
for tag, sy in (("L", 0.045), ("R", -0.045)):
    sph(f"nostril{tag}", 0.016, (1.0, 0.7, 0.7), (0.71, sy, 1.385), HORN, segs=6, rings=5, smooth=False)

# gerdan: iki lob + kucuk on lob
for tag, sy in (("L", 0.07), ("R", -0.07)):
    sph(f"wattle{tag}", 0.075, (0.85, 0.45, 1.25), (0.63, sy, 1.23), RED_DK, segs=8, rings=6)
    sph(f"wattle_lo{tag}", 0.046, (0.85, 0.5, 0.9), (0.66, sy * 0.85, 1.16), RED_DK, segs=8, rings=6)

# goz: kirmizi goz halkasi derisi + kehribar iris + siyah bebek
for tag, sgn in (("L", 1), ("R", -1)):
    sph(f"eyering{tag}", 0.042, (1.0, 0.45, 1.0), (0.60, sgn * 0.132, 1.43), SKIN, segs=8, rings=6, smooth=False)
    sph(f"eye{tag}", 0.034, (1.0, 0.55, 1.0), (0.62, sgn * 0.142, 1.435), AMBER, segs=8, rings=6, smooth=False)
    sph(f"pupil{tag}", 0.019, (1.0, 0.6, 1.0), (0.640, sgn * 0.152, 1.44), BLACK, segs=6, rings=5, smooth=False)
    # kulak memesi: beyaz-leghorn yamasi (goz arkasinda-altinda)
    sph(f"earlobe{tag}", 0.055, (1.0, 0.35, 1.25), (0.44, sgn * 0.148, 1.36), EARL, segs=8, rings=6, smooth=False)

# ---------------- govde tuy pullari (scallop) ----------------
# gogus pullari: elipsoit yuzeyine gomulu yarim kubbe sira
BC = (0.33, 0.0, 0.76); BR = (0.3135, 0.297, 0.396)
for ri, rz in enumerate([0.52, 0.64, 0.76, 0.88, 1.00]):
    yoff = 0.05 if ri % 2 else 0.0
    for ci, cy in enumerate([-0.20, -0.10, 0.0, 0.10, 0.20]):
        yy = cy + yoff
        q = 1 - (yy / BR[1]) ** 2 - ((rz - BC[2]) / BR[2]) ** 2
        if q <= 0.02: continue
        xx = BC[0] + BR[0] * math.sqrt(q) - 0.045
        m = SHADE if (ri + ci) % 3 == 0 else WHITE
        sph(f"breastfeather{ri}_{ci}", 0.064, (0.38, 1.0, 0.95), (xx, yy, rz), m, segs=8, rings=6, smooth=False)

# sirt pullari: ustte 2 sira
for ri, (zz, yy2) in enumerate([(1.07, 0.0), (1.035, 0.15), (1.035, -0.15)]):
    for ci, xx in enumerate([-0.42, -0.28, -0.14, 0.0, 0.12]):
        m = SHADE if (ri + ci) % 3 == 1 else WHITE
        sph(f"backfeather{ri}_{ci}", 0.065, (1.1, 1.0, 0.38), (xx + (0.06 if ri else 0), yy2, zz), m, segs=8, rings=6, smooth=False)

# govde yan pullari: kanatin ustu ve alti seritler
for tag, sgn in (("L", 1), ("R", -1)):
    for ci, xx in enumerate([-0.44, -0.30, -0.16, -0.02, 0.12]):
        sph(f"sidefeatherT{tag}{ci}", 0.060, (1.1, 0.40, 0.85), (xx, sgn * 0.26, 0.985), WHITE if ci % 2 else CREAM, segs=8, rings=6, smooth=False)
        sph(f"sidefeatherB{tag}{ci}", 0.062, (1.1, 0.42, 0.85), (xx + 0.04, sgn * 0.315, 0.535), CREAM if ci % 2 else SHADE, segs=8, rings=6, smooth=False)

# boyun hackle pullari: onde ve arkada asagi sarkan sira
for ri, (zz, xx) in enumerate([(1.04, 0.525), (1.14, 0.55), (1.24, 0.565), (1.33, 0.575)]):
    for ci, yy in enumerate([-0.11, 0.0, 0.11]):
        sph(f"hackle{ri}_{ci}", 0.052, (0.4, 0.9, 1.25), (xx, yy, zz), WHITE if (ri + ci) % 2 else CREAM, segs=8, rings=6, smooth=False)
for ri, (zz, xx) in enumerate([(1.02, 0.265), (1.13, 0.295), (1.24, 0.325), (1.34, 0.36)]):
    for ci, yy in enumerate([-0.09, 0.0, 0.09]):
        sph(f"cape{ri}_{ci}", 0.050, (0.45, 0.9, 1.3), (xx, yy, zz), CREAM if (ri + ci) % 2 else WHITE, segs=8, rings=6, smooth=False)

# ---------------- kanatlar: govde + 3 sira ortu + birincil tuyler ----------------
for tag, sgn in (("L", 1), ("R", -1)):
    sph(f"wing{tag}", 0.30, (1.45, 0.32, 0.80), (-0.10, sgn * 0.40, 0.78), WHITE,
        rot=(0, -12, 0), segs=12, rings=10)
    for ri, zz in enumerate([0.94, 0.84, 0.73]):
        for ci, xx in enumerate([0.16, 0.02, -0.12, -0.26]):
            yy = sgn * (0.450 + 0.010 * ri)
            m = CREAM if ri == 2 else WHITE
            sph(f"wingfeather{tag}{ri}_{ci}", 0.075, (1.15, 0.30, 0.85),
                (xx + 0.05 * ri, yy, zz - 0.03 * ci), m, rot=(0, -12, 0), segs=8, rings=6, smooth=False)
    for fi, zz in enumerate([0.80, 0.74, 0.68]):
        sph(f"wing_tip{tag}{fi}", 0.08, (1.6, 0.32, 0.6), (-0.37, sgn * 0.415, zz), CREAM,
            rot=(0, -18, 0), segs=8, rings=6, smooth=False)

# ---------------- kuyruk: dik yelpaze ----------------
sph("tailcoverts", 0.20, (1.1, 0.9, 0.8), (-0.52, 0, 0.98), CREAM, segs=10, rings=8)
TB = (-0.50, 0.0, 1.08)
for k, (pitch, yaw) in enumerate([(46, -26), (54, -13), (62, 0), (54, 13), (46, 26)]):
    pr, yr = math.radians(pitch), math.radians(yaw)
    d = (-math.cos(pr) * math.cos(yr), -math.cos(pr) * math.sin(yr), math.sin(pr))
    cen = (TB[0] + d[0] * 0.19, TB[1] + d[1] * 0.19, TB[2] + d[2] * 0.19)
    m = WHITE if k == 2 else (WHITE if k in (1, 3) else CREAM)
    sph(f"tailfeather{k+1}", 0.10, (2.1, 0.38, 0.8), cen, m, rot=(0, pitch, yaw), segs=10, rings=8)
for ci, yy in enumerate([-0.14, -0.05, 0.05, 0.14]):
    sph(f"tailcovert{ci}", 0.07, (1.1, 0.9, 0.6), (-0.545, yy, 0.97 - abs(yy) * 0.3), SHADE if ci % 2 else CREAM, segs=8, rings=6, smooth=False)

# ---------------- bacaklar ve ayaklar ----------------
for tag, sgn in (("L", 1), ("R", -1)):
    sy = sgn * 0.17
    # tuylu bud (thigh)
    sph(f"thigh{tag}", 0.19, (1.15, 0.6, 1.3), (-0.02, sgn * 0.20, 0.42), WHITE, segs=10, rings=8)
    sph(f"thighfeather{tag}", 0.09, (1.0, 0.42, 1.1), (0.05, sgn * 0.225, 0.37), CREAM, segs=8, rings=6, smooth=False)
    # bilezik pullu bacaks (shank) + hock
    sph(f"hock{tag}", 0.055, (1.0, 1.0, 1.0), (0.03, sy, 0.33), LEG, segs=8, rings=6, smooth=False)
    cone(f"shank{tag}", 0.028, 0.036, 0.30, (0, 0, 0), (0.04, sy, 0.18), LEG, segs=8)
    for bi, bz in enumerate([0.12, 0.20, 0.28]):
        cone(f"shankring{tag}{bi}", 0.036, 0.036, 0.022, (0, 0, 0), (0.04, sy, bz), LEG_DK, segs=8)
    # tavukta mahmuz yok denecek kucuk tomurcuk (arka)
    cone(f"spur{tag}", 0.015, 0.004, 0.055, (0, -80, 0), (0.015, sy, 0.15), HORN, segs=6, pre_move_z=0.02)
    # ayak tabani
    sph(f"footpad{tag}", 0.050, (1.4, 1.1, 0.5), (0.07, sy, 0.035), LEG, segs=8, rings=6, smooth=False)
    # 3 on parmak + 1 arka parmak, bogum ve tirnak
    for ti, yawd in enumerate([-28, 0, 28]):
        yr = math.radians(yawd)
        dx, dy = math.cos(yr), math.sin(yr)
        sph(f"toe{tag}{ti+1}", 0.030, (2.8, 0.75, 0.55),
            (0.08 + dx * 0.075, sy + dy * 0.075, 0.032), LEG, rot=(0, 0, yawd), segs=8, rings=6, smooth=False)
        sph(f"toejoint{tag}{ti+1}", 0.032, (1.0, 0.8, 0.6),
            (0.08 + dx * 0.115, sy + dy * 0.115, 0.030), LEG_DK, rot=(0, 0, yawd), segs=6, rings=5, smooth=False)
        cone(f"claw{tag}{ti+1}", 0.018, 0.003, 0.07, (0, 96, 0),
             (0.08 + dx * 0.155, sy + dy * 0.155, 0.028), HORN, segs=6, pre_move_z=0.03)
    # arka parmak
    sph(f"toe{tag}Back", 0.028, (2.4, 0.75, 0.55), (0.015, sy, 0.032), LEG, rot=(0, 0, 180), segs=8, rings=6, smooth=False)
    cone(f"claw{tag}Back", 0.016, 0.003, 0.06, (0, -96, 0), (-0.045, sy, 0.028), HORN, segs=6, pre_move_z=0.025)

out = os.path.join(HERE, "chicken-v4.sculta")
with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(L) + "\n")
print("yazıldı:", out, "| parça sayısı:", cnt[0])
