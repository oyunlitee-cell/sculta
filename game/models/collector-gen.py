#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Balya traktörü (New Holland tarzı mavi) + balya römorku — Sculta-Pipe üreteci -> collector.sculta
Komut: python3 collector-gen.py && npx -y sculta-3d eval --strict --scene \
         --out collector.glb --render preview-collector.png --view iso collector.sculta
Koordinatlar: Z-up, ön +X, metre. Oyun uyumu: römork yatağı merkezi x=-3.4 (balya toplama noktası),
ön ağırlık ~+2.5, toplam boy ~7.6 m.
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

BLUE   = mat("tractor_blue", (0.06, 0.32, 0.74), 0.25, 0.42)
BLUED  = mat("tractor_blue_dark", (0.045, 0.22, 0.55), 0.25, 0.48)
BLACK  = mat("black_trim", (0.09, 0.09, 0.10), 0.35, 0.60)
DARK   = mat("dark_metal", (0.16, 0.16, 0.17), 0.55, 0.55)
STEEL  = mat("steel", (0.58, 0.59, 0.61), 0.85, 0.32)
STEELD = mat("steel_dark", (0.34, 0.35, 0.37), 0.80, 0.40)
RIM    = mat("rim_white", (0.85, 0.86, 0.88), 0.60, 0.35)
GLASS  = mat("cab_glass", (0.08, 0.16, 0.24), 0.90, 0.12)
TIRE   = mat("tire", (0.055, 0.055, 0.055), 0.0, 0.95)
ORANGE = mat("trailer_orange", (0.88, 0.42, 0.07), 0.30, 0.48)
ORANGED= mat("trailer_orange_dark", (0.72, 0.34, 0.06), 0.30, 0.52)
DECK   = mat("deck_dark", (0.26, 0.25, 0.24), 0.40, 0.70)
DECK2  = mat("deck_wood", (0.44, 0.34, 0.22), 0.05, 0.85)
LIGHT  = mat("headlight", (1.0, 0.95, 0.75), 0.1, 0.3, (1.0, 0.93, 0.72), 2.4)
BEACON = mat("beacon", (1.0, 0.55, 0.10), 0.1, 0.4, (1.0, 0.50, 0.08), 2.6)
REARL  = mat("rear_light", (0.85, 0.10, 0.08), 0.1, 0.4, (0.9, 0.08, 0.06), 2.0)
PLATE  = mat("plate_white", (0.92, 0.92, 0.90), 0.1, 0.5)

def box(name, sx, sy, sz, x, y, z, m, pitch=0, bevel=None, yaw=0):
    b = f" | bevel(vertical, {bevel}, segs=2)" if bevel else ""
    if pitch or yaw:
        rots = ""
        if pitch: rots += f" | rot(0, {n(pitch)}, 0)"
        if yaw:   rots += f" | rot(0, 0, {n(yaw)})"
        out(f"{name} = box({n(sx)}, {n(sy)}, {n(sz)}){rots} | move({n(x)}, {n(y)}, {n(z)}){b} | {m}")
    else:
        out(f"{name} = box({n(sx)}, {n(sy)}, {n(sz)}, at=({n(x)}, {n(y)}, {n(z)})){b} | {m}")

def cyl(name, r, h, x, y, z, m, axis=None, segs=14):
    ax = f", axis={axis}" if axis else ""
    out(f"{name} = cyl({n(r)}, {n(h)}, segs={segs}{ax}, at=({n(x)}, {n(y)}, {n(z)})) | {m}")

def loft(name, layers, m):
    profs = ", ".join(
        f"({n(z)}, [({n(xf)}, {n(-hw)}), ({n(xr)}, {n(-hw)}), ({n(xr)}, {n(hw)}), ({n(xf)}, {n(hw)})])"
        for (z, xf, xr, hw) in layers)
    out(f"{name} = loft([{profs}]) | {m}")

def wheel(prefix, cx, cy, cz, R, W, side, rim_mat, lugs=16, nuts=True):
    w2 = W / 2
    prof = (f"[(0.30,{-w2:g}),({R*0.86:.3f},{-w2:g}),({R*0.98:.3f},{-W*0.30:.3f}),({R:g},0),"
            f"({R*0.98:.3f},{W*0.30:.3f}),({R*0.86:.3f},{w2:g}),(0.30,{w2:g}),(0.30,{-w2:g})]")
    out(f"{prefix}_tire = revolve({prof}, segs=28) | rot(90, 0, 0) | move({cx}, {cy}, {cz}) | {TIRE}")
    cyl(f"{prefix}_rim", R * 0.54, W + 0.04, cx, cy, cz, rim_mat, axis="y", segs=20)
    cyl(f"{prefix}_hub", R * 0.20, W + 0.10, cx, cy, cz, DARK, axis="y", segs=12)
    for i in range(lugs):
        out(f"{prefix}_lug{i} = box(0.15, {W*0.88:.3f}, 0.07) | move(0, 0, {R-0.02:.3f}) | rot(0, 0, 28) | rot(0, {i*360/lugs:g}, 0) | move({cx}, {cy}, {cz}) | {TIRE}")
    if nuts:
        for i in range(6):
            a = math.radians(i * 60 + 30)
            cyl(f"{prefix}_nut{i}", 0.032, 0.05,
                round(cx + math.cos(a) * R * 0.34, 3),
                round(cy + side * (w2 + 0.045), 3),
                round(cz + math.sin(a) * R * 0.34, 3), STEELD, axis="y", segs=6)

def fender(prefix, cx, cy, cz, R, W, m, a0=-54, a1=54, step=18):
    i = 0
    a = a0
    while a <= a1:
        out(f"{prefix}_{i} = box(0.30, {n(W)}, 0.045) | move(0, 0, {n(R)}) | rot(0, {a}, 0) | move({cx}, {cy}, {cz}) | {m}")
        i += 1
        a += step

out("# Balya Toplama Aracı (New Holland tarzı traktör + Bailey tarzı balya römorku) — Sculta-Pipe, Z-up, metre")
out("# collector-gen.py ile üretilir. Ön = +X, römork yatağı merkezi x=-3.4.")
out()

# ------------------------------------------------------------------ şasi/akşam
box("chassis", 2.4, 0.8, 0.5, 0.35, 0, 0.85, DARK)
box("axle_f_beam", 0.16, 1.6, 0.16, 1.45, 0, 0.55, DARK)
box("axle_f_pivot", 0.30, 0.30, 0.35, 1.45, 0, 0.72, STEELD)
cyl("axle_r_housing", 0.14, 1.7, -0.75, 0, 0.72, DARK, axis="y", segs=12)
box("rear_housing", 1.2, 1.15, 0.75, -0.80, 0, 1.25, BLUED, bevel=0.05)
for sgn in (1, -1):
    box("fuel_tank_l" if sgn > 0 else "fuel_tank_r", 0.85, 0.40, 0.55, 0.30, sgn * 0.66, 0.92, BLACK, bevel=0.03)
cyl("fuel_cap", 0.06, 0.05, 0.30, 0.66, 1.22, STEELD, segs=10)

# ------------------------------------------------------------------ kaput (loft)
loft("hood", [
    (0.55, 2.28, 0.40, 0.50),
    (0.95, 2.36, 0.46, 0.56),
    (1.28, 2.30, 0.52, 0.54),
    (1.46, 2.04, 0.58, 0.47)], BLUE)
box("hood_cap", 1.46, 0.94, 0.06, 1.31, 0, 1.47, BLUE)
for sgn in (1, -1):
    tag = "l" if sgn > 0 else "r"
    box(f"hood_skirt_{tag}", 1.8, 0.04, 0.35, 1.35, sgn * 0.55, 0.78, BLACK)
    box(f"hood_stripe_{tag}", 1.3, 0.03, 0.09, 1.50, sgn * 0.565, 1.22, RIM)
    box(f"hood_vent_{tag}", 0.7, 0.03, 0.22, 0.95, sgn * 0.52, 0.68, BLACK)

# burun: ızgara + farlar + ön ağırlık
box("grille", 0.08, 0.78, 0.62, 2.38, 0, 1.05, BLACK)
for i in range(5):
    box(f"grille_slat{i}", 0.04, 0.08, 0.54, 2.43, -0.28 + i * 0.14, 1.05, STEELD)
for sgn in (1, -1):
    tag = "l" if sgn > 0 else "r"
    box(f"headlight_{tag}", 0.06, 0.22, 0.16, 2.40, sgn * 0.33, 1.30, LIGHT)
    box(f"hood_light_{tag}", 0.10, 0.16, 0.09, 2.24, sgn * 0.40, 1.44, LIGHT)
box("front_weight", 0.18, 1.0, 0.48, 2.42, 0, 0.62, STEELD, bevel=0.03)
box("front_weight_bar", 0.34, 0.20, 0.14, 2.24, 0, 0.82, DARK)

# egzoz bacası (sağ yan) + hava filtresi (sol yan)
cyl("exhaust_shield", 0.075, 0.55, 0.28, -0.68, 1.78, STEELD, segs=12)
cyl("exhaust_stack", 0.055, 1.30, 0.28, -0.68, 2.10, BLACK, segs=10)
out(f"exhaust_tip = tube([(0.28, -0.68, 2.70), (0.30, -0.68, 2.84), (0.44, -0.68, 2.90), (0.57, -0.68, 2.88)], r=0.05) | {BLACK}")
cyl("air_filter", 0.11, 0.42, 0.35, 0.62, 1.72, BLACK, segs=14)
cyl("air_precleaner", 0.145, 0.05, 0.35, 0.62, 1.96, STEELD, segs=14)
out(f"air_intake = tube([(0.35, 0.62, 1.55), (0.35, 0.62, 1.30), (0.55, 0.58, 1.22)], r=0.05) | {BLACK}")

# ------------------------------------------------------------------ kabin
box("cab", 1.3, 1.5, 1.3, -0.55, 0, 1.88, BLUE, bevel=0.04)
out(f"cab_glass_f = box(0.05, 1.28, 1.0) | rot(0, -8, 0) | move(0.12, 0, 2.02) | {GLASS}")
for sgn in (1, -1):
    box("cab_glass_l" if sgn > 0 else "cab_glass_r", 0.95, 0.05, 0.95, -0.50, sgn * 0.76, 2.02, GLASS)
box("cab_glass_b", 0.05, 1.25, 0.9, -1.21, 0, 2.00, GLASS)
box("cab_roof_trim", 1.38, 1.56, 0.05, -0.55, 0, 2.50, BLACK)
box("cab_roof", 1.45, 1.62, 0.12, -0.55, 0, 2.57, BLUE, bevel=0.03)
box("roof_light_bar", 0.06, 1.2, 0.10, 0.12, 0, 2.50, BLACK)
for i, sy in enumerate((-0.42, 0.42)):
    box(f"roof_light{i}", 0.05, 0.20, 0.09, 0.16, sy, 2.50, LIGHT)
box("rear_work_bar", 0.06, 0.7, 0.10, -1.24, 0, 2.48, BLACK)
box("rear_work_light", 0.05, 0.20, 0.09, -1.28, 0, 2.48, LIGHT)
cyl("beacon_base", 0.055, 0.03, -1.05, 0.58, 2.65, BLACK, segs=10)
cyl("beacon", 0.045, 0.11, -1.05, 0.58, 2.72, BEACON, segs=10)
out(f"antenna = tube([(-1.12, -0.68, 2.62), (-1.22, -0.78, 2.86)], r=0.012) | {BLACK}")
for sgn in (1, -1):
    tag = "l" if sgn > 0 else "r"
    out(f"mirror_arm_{tag} = tube([(0.05, {sgn*0.72}, 2.45), (0.30, {sgn*1.10}, 2.42), (0.32, {sgn*1.13}, 2.22)], r=0.02) | {BLACK}")
    box(f"mirror_{tag}", 0.05, 0.16, 0.30, 0.32, sgn * 1.13, 2.12, BLACK)
    box(f"mirror_glass_{tag}", 0.02, 0.13, 0.26, 0.29, sgn * 1.13, 2.12, GLASS)

# basamaklar (sol yan) + korkuluk
for i, (sx, sy, sz) in enumerate(((-0.15, 1.02, 1.32), (-0.05, 1.06, 1.02), (0.05, 1.10, 0.72))):
    box(f"cab_step{i}", 0.50, 0.32, 0.05, sx, sy, sz, DARK)
out(f"step_rail_a = tube([(-0.38, 0.95, 1.78), (-0.18, 1.04, 0.62)], r=0.02) | {STEELD}")
out(f"step_rail_b = tube([(0.10, 0.95, 1.78), (0.28, 1.12, 0.62)], r=0.02) | {STEELD}")

# arka çamurluklar + platformlar + çamur sıyırıcılar + arka farlar
for sgn in (1, -1):
    tag = "l" if sgn > 0 else "r"
    fender(f"fender_{tag}", -0.75, sgn * 0.85, 0.72, 0.81, 0.54, BLUE)
    box(f"fender_deck_{tag}", 0.55, 0.5, 0.05, -1.30, sgn * 0.85, 1.50, BLACK)
    box(f"mudflap_{tag}", 0.05, 0.48, 0.42, -1.50, sgn * 0.85, 0.52, BLACK, pitch=8)
    box(f"rear_light_{tag}", 0.05, 0.18, 0.10, -1.44, sgn * 0.88, 1.58, REARL)

# üç nokta askı kolları + çekme demiri
box("hitch_bar", 0.7, 0.14, 0.12, -1.55, 0, 0.75, DARK)
for sgn in (1, -1):
    box("hitch_arm_l" if sgn > 0 else "hitch_arm_r", 0.85, 0.07, 0.10, -1.45, sgn * 0.30, 0.70, STEELD, yaw=(20 if sgn > 0 else -20))

# tekerlekler
wheel("wheel_fl",  1.45,  0.80, 0.52, 0.52, 0.34, +1, RIM, lugs=14)
wheel("wheel_fr",  1.45, -0.80, 0.52, 0.52, 0.34, -1, RIM, lugs=14)
wheel("wheel_rl", -0.75,  0.85, 0.72, 0.72, 0.44, +1, RIM, lugs=16)
wheel("wheel_rr", -0.75, -0.85, 0.72, 0.72, 0.44, -1, RIM, lugs=16)

# ------------------------------------------------------------------ balya römorku (iskelet)
for i in range(6):
    box(f"deck_plank{i}", 3.2, 0.27, 0.06, -3.4, -0.85 + i * 0.34, 0.92, DECK if i % 2 else DECK2)
for sgn in (1, -1):
    box("trailer_rail_l" if sgn > 0 else "trailer_rail_r", 3.3, 0.12, 0.14, -3.4, sgn * 0.82, 0.82, ORANGED)
for sgn in (1, -1):
    tag = "l" if sgn > 0 else "r"
    for i, px in enumerate((-4.90, -4.10, -3.30, -2.50, -1.95)):
        box(f"trailer_post_{tag}{i}", 0.07, 0.07, 0.78, px, sgn * 0.95, 1.34, ORANGE)
    for i, pz in enumerate((1.12, 1.40, 1.68)):
        box(f"trailer_side_{tag}{i}", 3.15, 0.06, 0.09 if i < 2 else 0.13, -3.42, sgn * 0.95, pz, ORANGE)
# ön başlık (headboard) + arka kapı çerçevesi + çaprazları
for i, pz in enumerate((1.12, 1.40, 1.68)):
    box(f"headboard_rail{i}", 0.06, 1.9, 0.09 if i < 2 else 0.13, -1.88, 0, pz, ORANGE)
    box(f"rear_door_rail{i}", 0.06, 1.9, 0.09 if i < 2 else 0.13, -4.95, 0, pz, ORANGE)
for sgn in (1, -1):
    box("headboard_post_l" if sgn > 0 else "headboard_post_r", 0.07, 0.07, 0.78, -1.88, sgn * 0.95, 1.34, ORANGE)
out(f"rear_brace_a = box(0.06, 0.06, 1.35) | rot(55, 0, 0) | move(-4.95, -0.30, 1.38) | {ORANGE}")
out(f"rear_brace_b = box(0.06, 0.06, 1.35) | rot(-55, 0, 0) | move(-4.95, 0.30, 1.38) | {ORANGE}")
box("rear_plate", 0.04, 0.5, 0.22, -5.02, 0, 1.02, PLATE)
for sgn in (1, -1):
    box("trailer_light_l" if sgn > 0 else "trailer_light_r", 0.05, 0.18, 0.10, -5.0, sgn * 0.82, 1.24, REARL)
# dingil + tekerlekler + çamurluklar
cyl("trailer_axle", 0.07, 1.84, -3.85, 0, 0.42, DARK, axis="y", segs=10)
wheel("trailer_wheel_l", -3.85,  0.92, 0.42, 0.42, 0.30, +1, ORANGED, lugs=12, nuts=False)
wheel("trailer_wheel_r", -3.85, -0.92, 0.42, 0.42, 0.30, -1, ORANGED, lugs=12, nuts=False)
for sgn in (1, -1):
    fender("trailer_fender_l" if sgn > 0 else "trailer_fender_r", -3.85, sgn * 0.92, 0.42, 0.50, 0.40, ORANGE, a0=-42, a1=42, step=21)
# A-çerçeve çekme kolu + ayak
for sgn in (1, -1):
    box("drawbar_l" if sgn > 0 else "drawbar_r", 1.05, 0.10, 0.12, -1.45, sgn * 0.38, 0.72, ORANGED, yaw=(30 if sgn > 0 else -30))
box("drawbar_tongue", 0.55, 0.14, 0.12, -1.25, 0, 0.70, ORANGED)
box("stand_leg", 0.07, 0.07, 0.74, -2.05, 0.55, 0.40, STEELD, pitch=12)
box("stand_foot", 0.22, 0.22, 0.04, -2.01, 0.55, 0.05, STEELD)

open("collector.sculta", "w", encoding="utf-8").write("\n".join(L) + "\n")
print(f"collector.sculta yazıldı: {len(L)} satır")
