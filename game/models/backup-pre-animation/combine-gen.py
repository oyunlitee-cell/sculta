#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Biçerdöver (Case IH tarzı kırmızı) Sculta-Pipe üreteci -> combine.sculta
Komut: python3 combine-gen.py && npx -y sculta-3d eval --strict --scene \
         --out combine.glb --render preview-combine.png --view iso combine.sculta
Koordinatlar: Z-up, ön +X, metre. Oyuna uygun boyut: boy ~7.4 m (divider uçları dahil),
tabla genişliği 4.6 m, yükseklik ~3.6 m.
"""
import math

L = []
def out(s=""):
    L.append(s)

def n(v):
    return '%g' % v

def mat(name, color, metallic=0.3, roughness=0.5, emissive=None, es=2.0):
    e = f", emissive={emissive}, emissive_strength={es}" if emissive else ""
    return f'mat("{name}", color={color}, metallic={metallic}, roughness={roughness}{e})'

RED    = mat("combine_red", (0.72, 0.08, 0.07), 0.30, 0.42)
REDD   = mat("combine_red_dark", (0.56, 0.06, 0.06), 0.30, 0.48)
BLACK  = mat("black_trim", (0.09, 0.09, 0.10), 0.35, 0.60)
DARK   = mat("dark_metal", (0.16, 0.16, 0.17), 0.55, 0.55)
STEEL  = mat("steel", (0.58, 0.59, 0.61), 0.85, 0.32)
STEELD = mat("steel_dark", (0.34, 0.35, 0.37), 0.80, 0.40)
GOLD   = mat("gold_trim", (0.88, 0.64, 0.16), 0.55, 0.35)
GLASS  = mat("cab_glass", (0.10, 0.20, 0.28), 0.90, 0.12)
TIRE   = mat("tire", (0.055, 0.055, 0.055), 0.0, 0.95)
GREY   = mat("deck_grey", (0.30, 0.31, 0.33), 0.50, 0.60)
LIGHT  = mat("headlight", (1.0, 0.95, 0.75), 0.1, 0.3, (1.0, 0.93, 0.72), 2.4)
BEACON = mat("beacon", (1.0, 0.55, 0.10), 0.1, 0.4, (1.0, 0.50, 0.08), 2.6)
REARL  = mat("rear_light", (0.85, 0.10, 0.08), 0.1, 0.4, (0.9, 0.08, 0.06), 2.0)

def box(name, sx, sy, sz, x, y, z, m, pitch=0, bevel=None):
    b = f" | bevel(vertical, {bevel}, segs=2)" if bevel else ""
    if pitch:
        out(f"{name} = box({n(sx)}, {n(sy)}, {n(sz)}) | rot(0, {n(pitch)}, 0) | move({n(x)}, {n(y)}, {n(z)}){b} | {m}")
    else:
        out(f"{name} = box({n(sx)}, {n(sy)}, {n(sz)}, at=({n(x)}, {n(y)}, {n(z)})){b} | {m}")

def cyl(name, r, h, x, y, z, m, axis=None, segs=14, pitch=0):
    ax = f", axis={axis}" if axis else ""
    if pitch:
        out(f"{name} = cyl({n(r)}, {n(h)}, segs={segs}) | rot(0, {n(pitch)}, 0) | move({n(x)}, {n(y)}, {n(z)}) | {m}")
    else:
        out(f"{name} = cyl({n(r)}, {n(h)}, segs={segs}{ax}, at=({n(x)}, {n(y)}, {n(z)})) | {m}")

def loft(name, layers, m):
    profs = ", ".join(
        f"({n(z)}, [({n(xf)}, {n(-hw)}), ({n(xr)}, {n(-hw)}), ({n(xr)}, {n(hw)}), ({n(xf)}, {n(hw)})])"
        for (z, xf, xr, hw) in layers)
    out(f"{name} = loft([{profs}]) | {m}")

out("# Biçerdöver (Case IH tarzı) — Sculta-Pipe, Z-up, metre. Ön = +X, zemin z=0.")
out("# combine-gen.py ile üretilir. Çok parçalı sahne: --scene ile GLB'ye aktarılır.")
out()

# ---------------------------------------------------------------- gövde (loft)
loft("hull", [
    (0.80,  1.35, -3.05, 1.08),
    (1.45,  1.60, -3.18, 1.20),
    (1.95,  1.70, -3.22, 1.225),
    (2.18,  1.65, -3.15, 1.15)], RED)
box("hull_deck", 4.8, 2.2, 0.10, -0.75, 0, 2.16, REDD)
# altın şeritler (fotoğraftaki imzalı çizgi)
for sgn in (1, -1):
    box("stripe_a" if sgn > 0 else "stripe_b", 3.3, 0.03, 0.15, -0.75, sgn * 1.23, 1.62, GOLD)
    box("stripe_c" if sgn > 0 else "stripe_d", 3.3, 0.03, 0.05, -0.75, sgn * 1.225, 1.46, GOLD)

# dingiller
cyl("axle_f", 0.11, 2.2, 1.55, 0, 0.82, DARK, axis="y", segs=10)
box("axle_r", 0.18, 2.0, 0.18, -2.10, 0, 0.54, DARK)

# ------------------------------------------------------------- grain tankı + motor
loft("tank", [
    (2.18, 0.50, -2.65, 1.08),
    (2.62, 0.52, -2.68, 1.14),
    (2.95, 0.42, -2.60, 1.28),
    (3.22, 0.30, -2.50, 1.32)], RED)
box("tank_cap", 2.85, 2.5, 0.07, -1.10, 0, 3.24, REDD)
for i, sy in enumerate((-0.52, 0.52)):
    cyl(f"tank_ridge{i}", 0.055, 2.6, -1.10, sy, 3.31, REDD, axis="x", segs=10)
loft("hood", [
    (2.18, -2.15, -3.22, 0.98),
    (2.60, -2.25, -3.26, 1.02),
    (2.95, -2.35, -3.22, 0.95),
    (3.12, -2.45, -3.10, 0.85)], RED)
box("hood_cap", 0.85, 1.7, 0.08, -2.78, 0, 3.14, REDD)
for sgn in (1, -1):
    box("hood_vent_l" if sgn > 0 else "hood_vent_r", 0.9, 0.04, 0.5, -2.75, sgn * 1.0, 2.62, BLACK)
box("rear_grille", 0.06, 1.5, 0.8, -3.27, 0, 2.55, BLACK)
for i in range(5):
    box(f"grille_slat{i}", 0.04, 0.09, 0.72, -3.31, -0.56 + i * 0.28, 2.55, STEELD)
for sgn in (1, -1):
    box("rear_light_l" if sgn > 0 else "rear_light_r", 0.06, 0.3, 0.12, -3.30, sgn * 0.85, 1.98, REARL)
box("rear_plate", 0.04, 0.5, 0.22, -3.28, 0, 1.62, GREY)

# saman parçalayıcı + dağıtıcı diskler
box("chopper", 0.55, 1.8, 0.6, -3.05, 0, 1.0, BLACK, bevel=0.05)
for i, sy in enumerate((-0.55, 0.55)):
    cyl(f"spreader{i}", 0.26, 0.04, -3.28, sy, 0.66, STEELD, segs=16)
    box(f"spreader_arm{i}", 0.34, 0.10, 0.08, -3.18, sy, 0.80, DARK)
box("hitch", 0.5, 0.12, 0.10, -3.30, 0, 0.55, DARK)

# ------------------------------------------------------- boşaltma burgusu (katlı)
cyl("auger_riser", 0.12, 0.85, 0.45, 0.98, 3.00, REDD, segs=12)
cyl("auger_elbow", 0.145, 0.3, 0.45, 0.98, 3.40, REDD, axis="y", segs=12)
cyl("auger_tube", 0.125, 3.35, -1.22, 0.98, 3.40, REDD, axis="x", segs=14)
out(f"auger_spout = tube([(-2.85, 0.98, 3.40), (-3.30, 0.98, 2.90), (-3.42, 0.98, 2.62)], r=0.115) | {REDD}")
box("auger_cradle", 0.10, 0.10, 0.30, -2.45, 0.98, 3.28, DARK)
box("auger_flap", 0.24, 0.24, 0.03, -3.42, 0.98, 2.56, BLACK, pitch=18)

# egzoz + hava filtresi
cyl("exhaust", 0.055, 0.85, 0.95, 0.80, 2.95, BLACK, segs=10)
box("exhaust_cap", 0.16, 0.16, 0.03, 0.95, 0.80, 3.42, BLACK, pitch=18)
cyl("air_filter", 0.13, 0.50, 1.05, -0.80, 2.42, BLACK, segs=14)
out(f"air_intake = tube([(1.05, -0.80, 2.67), (1.05, -0.80, 2.86), (1.30, -0.80, 2.90)], r=0.055) | {BLACK}")

# --------------------------------------------------------------------- kabin
box("cab_skirt", 0.9, 1.7, 0.5, 2.15, 0, 1.75, RED)
box("cab", 1.35, 1.8, 1.5, 1.98, 0, 2.62, RED, bevel=0.04)
out(f"cab_glass_f = box(0.06, 1.52, 1.12) | rot(0, -12, 0) | move(2.66, 0, 2.68) | {GLASS}")
for sgn in (1, -1):
    box("cab_glass_l" if sgn > 0 else "cab_glass_r", 1.05, 0.06, 1.0, 2.05, sgn * 0.91, 2.72, GLASS)
box("cab_glass_b", 0.06, 1.2, 0.8, 1.29, 0, 2.70, GLASS)
box("cab_roof", 1.5, 1.92, 0.13, 1.98, 0, 3.40, BLACK, bevel=0.04)
box("light_bar", 0.10, 1.25, 0.13, 2.68, 0, 3.32, BLACK)
for i, sy in enumerate((-0.52, -0.18, 0.18, 0.52)):
    box(f"roof_light{i}", 0.05, 0.20, 0.09, 2.74, sy, 3.32, LIGHT)
box("cab_light_panel", 0.05, 1.35, 0.30, 2.64, 0, 2.06, BLACK)
for sgn in (1, -1):
    box("cab_light_l" if sgn > 0 else "cab_light_r", 0.06, 0.24, 0.13, 2.68, sgn * 0.42, 2.06, LIGHT)
cyl("beacon_base", 0.06, 0.03, 1.50, 0.75, 3.48, BLACK, segs=10)
cyl("beacon", 0.045, 0.11, 1.50, 0.75, 3.55, BEACON, segs=10)
for sgn in (1, -1):
    tag = "l" if sgn > 0 else "r"
    out(f"mirror_arm_{tag} = tube([(2.55, {sgn*0.88}, 3.15), (2.78, {sgn*1.22}, 3.12), (2.80, {sgn*1.24}, 2.85)], r=0.02) | {BLACK}")
    box(f"mirror_{tag}", 0.05, 0.16, 0.30, 2.80, sgn * 1.24, 2.74, BLACK)
    box(f"mirror_glass_{tag}", 0.02, 0.13, 0.26, 2.77, sgn * 1.24, 2.74, GLASS)

# kabin platformu + merdiven (sol yan, +Y)
box("cab_platform", 0.8, 0.34, 0.06, 2.10, 1.12, 2.02, DARK)
out(f"ladder_rail_a = tube([(2.38, 0.98, 2.05), (2.44, 1.02, 0.72)], r=0.025) | {STEELD}")
out(f"ladder_rail_b = tube([(1.96, 0.98, 2.05), (2.02, 1.02, 0.72)], r=0.025) | {STEELD}")
for i in range(5):
    zz = 0.88 + i * 0.27
    xx = 2.20 + (1.42 - zz) * 0.045
    box(f"ladder_rung{i}", 0.44, 0.05, 0.04, xx, 1.0, zz, STEELD)

# ----------------------------------------------------------------- besleyici
box("feeder", 1.7, 1.15, 0.6, 2.05, 0, 1.02, REDD, pitch=30)
for sgn in (1, -1):
    box("feeder_side_l" if sgn > 0 else "feeder_side_r", 1.7, 0.05, 0.5, 2.05, sgn * 0.60, 1.02, RED, pitch=30)
    cyl("feeder_pivot_l" if sgn > 0 else "feeder_pivot_r", 0.17, 0.08, 1.45, sgn * 0.62, 1.38, STEELD, axis="y", segs=14)
box("header_mount", 0.5, 1.3, 0.5, 2.72, 0, 0.72, REDD)

# ----------------------------------------------------------------- tabla
box("header_pan", 0.95, 4.6, 0.10, 3.14, 0, 0.36, DARK)
box("header_lip", 0.12, 4.6, 0.16, 3.58, 0, 0.30, STEEL)
box("cutter_beam", 0.20, 4.6, 0.13, 3.66, 0, 0.22, STEELD)
for i in range(24):
    box(f"cutter_guard{i}", 0.22, 0.15, 0.07, 3.76, -2.185 + i * 0.19, 0.16, STEELD)
for sgn in (1, -1):
    box("header_side_l" if sgn > 0 else "header_side_r", 0.92, 0.07, 0.52, 3.14, sgn * 2.27, 0.60, RED)
out(f"header_back = box(0.10, 4.6, 0.62) | rot(0, -14, 0) | move(2.70, 0, 0.68) | {RED}")
out(f"header_curtain = box(0.03, 4.5, 0.45) | rot(0, -20, 0) | move(2.58, 0, 1.12) | {BLACK}")
cyl("header_auger", 0.17, 4.5, 2.86, 0, 0.66, REDD, axis="y", segs=16)
cyl("header_drum", 0.23, 1.3, 2.86, 0, 0.66, BLACK, axis="y", segs=14)
for sgn in (1, -1):
    box("reel_arm_l" if sgn > 0 else "reel_arm_r", 0.88, 0.07, 0.13, 3.11, sgn * 2.16, 0.94, BLACK, pitch=16)

# sivri uçlar (divider) — 4 köşeli koni, ileriye dönük
for sgn in (1, -1):
    tag = "l" if sgn > 0 else "r"
    yaw = 16 if sgn > 0 else -16
    out(f"divider_{tag} = cone(0.27, 0.015, 1.15, segs=4) | scale(0.62, 0.9, 1) | rot(0, 90, 0) | rot(0, 0, {yaw}) | move(3.42, {sgn*2.30}, 0.40) | {RED}")

# makara (reel): mil + 3 örümcek halka/kol + 6 kangal + dişler
RCX, RCZ = 3.52, 0.82
cyl("reel_shaft", 0.045, 4.35, RCX, 0, RCZ, STEELD, axis="y", segs=10)
RING = "[(0.40,-0.035),(0.47,-0.035),(0.47,0.035),(0.40,0.035),(0.40,-0.035)]"
for si, sy in enumerate((-2.08, 0.0, 2.08)):
    out(f"reel_spider{si} = revolve({RING}, segs=24) | rot(90, 0, 0) | move({RCX}, {sy:g}, {RCZ}) | {BLACK}")
    for k in range(6):
        out(f"reel_spoke{si}_{k} = box(0.035, 0.035, 0.50) | move(0, 0, 0.24) | rot(0, {k*60}, 0) | move({RCX}, {sy:g}, {RCZ}) | {BLACK}")
for b in range(6):
    a = b * 60
    out(f"reel_bat{b} = box(0.035, 4.30, 0.10) | move(0, 0, 0.435) | rot(0, {a}, 0) | move({RCX}, 0, {RCZ}) | {BLACK}")
    for t in range(16):
        ty = -2.0 + t * (4.0 / 15)
        out(f"reel_tine{b}_{t} = cone(0.009, 0.001, 0.10, segs=4) | move(0, 0, 0.53) | rot(0, {a}, 0) | move({RCX}, {ty:.3f}, {RCZ}) | {STEELD}")

# ----------------------------------------------------------------- tekerlekler
def wheel(prefix, cx, cy, cz, R, W, side):
    w2 = W / 2
    prof = (f"[(0.30,{-w2:g}),({R*0.86:.3f},{-w2:g}),({R*0.98:.3f},{-W*0.30:.3f}),({R:g},0),"
            f"({R*0.98:.3f},{W*0.30:.3f}),({R*0.86:.3f},{w2:g}),(0.30,{w2:g}),(0.30,{-w2:g})]")
    out(f"{prefix}_tire = revolve({prof}, segs=28) | rot(90, 0, 0) | move({cx}, {cy}, {cz}) | {TIRE}")
    cyl(f"{prefix}_rim", R * 0.52, W + 0.04, cx, cy, cz, GOLD, axis="y", segs=20)
    cyl(f"{prefix}_hub", R * 0.20, W + 0.10, cx, cy, cz, DARK, axis="y", segs=12)
    nb = 16 if R > 0.7 else 14
    for i in range(nb):
        out(f"{prefix}_lug{i} = box(0.16, {W*0.86:.3f}, 0.07) | move(0, 0, {R-0.02:.3f}) | rot(0, 0, 25) | rot(0, {i*360/nb:g}, 0) | move({cx}, {cy}, {cz}) | {TIRE}")
    for i in range(6):
        a = math.radians(i * 60 + 30)
        lx = cx + math.cos(a) * R * 0.32
        lz = cz + math.sin(a) * R * 0.32
        ly = cy + side * (w2 + 0.045)
        cyl(f"{prefix}_nut{i}", 0.035, 0.05, round(lx, 3), round(ly, 3), round(lz, 3), STEELD, axis="y", segs=6)

wheel("wheel_fl", 1.55,  1.12, 0.82, 0.82, 0.62, +1)
wheel("wheel_fr", 1.55, -1.12, 0.82, 0.82, 0.62, -1)
wheel("wheel_rl", -2.10,  1.00, 0.54, 0.54, 0.44, +1)
wheel("wheel_rr", -2.10, -1.00, 0.54, 0.54, 0.44, -1)

open("combine.sculta", "w", encoding="utf-8").write("\n".join(L) + "\n")
print(f"combine.sculta yazıldı: {len(L)} satır")
