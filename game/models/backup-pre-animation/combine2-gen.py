#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Biçerdöver #2 (John Deere S780 tarzı, gerçekçi) — Sculta-Pipe üreteci -> combine2.sculta
Komut: python3 combine2-gen.py && npx -y sculta-3d eval --strict --scene \
         --out combine2.glb --render preview-combine2.png --view iso combine2.sculta
Koordinatlar: Z-up, ön +X, metre. Gerçek ölçüler: boy ~10.3 m (tabla dahil), tabla 7.6 m,
yükseklik ~3.95 m, çift ön tekerlek. NOT: Bu model ekstra/ayrı dosyadır; combine.sculta (kırmızı)
oyunda kullanılmaya devam eder, bu dosya onun yerine geçmez.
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

GREEN  = mat("jd_green", (0.16, 0.42, 0.16), 0.30, 0.42)
GREEND = mat("jd_green_dark", (0.12, 0.33, 0.12), 0.30, 0.48)
BLACK  = mat("black_trim", (0.09, 0.09, 0.10), 0.35, 0.60)
DARK   = mat("dark_metal", (0.16, 0.16, 0.17), 0.55, 0.55)
STEEL  = mat("steel", (0.58, 0.59, 0.61), 0.85, 0.32)
STEELD = mat("steel_dark", (0.34, 0.35, 0.37), 0.80, 0.40)
YELLOW = mat("jd_yellow", (0.98, 0.76, 0.08), 0.35, 0.40)
GLASS  = mat("cab_glass", (0.06, 0.14, 0.17), 0.90, 0.12)
TIRE   = mat("tire", (0.055, 0.055, 0.055), 0.0, 0.95)
BELT   = mat("belt_rubber", (0.08, 0.08, 0.09), 0.05, 0.85)
LIGHT  = mat("led_light", (1.0, 0.97, 0.88), 0.1, 0.3, (1.0, 0.96, 0.85), 2.6)
BEACON = mat("beacon", (1.0, 0.55, 0.10), 0.1, 0.4, (1.0, 0.50, 0.08), 2.6)
REARL  = mat("rear_light", (0.85, 0.10, 0.08), 0.1, 0.4, (0.9, 0.08, 0.06), 2.0)
WHITE  = mat("decal_white", (0.90, 0.90, 0.88), 0.2, 0.5)

def box(name, sx, sy, sz, x, y, z, m, pitch=0, roll=0, yaw=0, bevel=None):
    b = f" | bevel(vertical, {bevel}, segs=2)" if bevel else ""
    if pitch or roll or yaw:
        rots = ""
        if roll:  rots += f" | rot({n(roll)}, 0, 0)"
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

def wheel(prefix, cx, cy, cz, R, W, side, lugs=18, nuts=True):
    w2 = W / 2
    prof = (f"[(0.30,{-w2:g}),({R*0.86:.3f},{-w2:g}),({R*0.98:.3f},{-W*0.30:.3f}),({R:g},0),"
            f"({R*0.98:.3f},{W*0.30:.3f}),({R*0.86:.3f},{w2:g}),(0.30,{w2:g}),(0.30,{-w2:g})]")
    out(f"{prefix}_tire = revolve({prof}, segs=30) | rot(90, 0, 0) | move({cx}, {cy}, {cz}) | {TIRE}")
    cyl(f"{prefix}_rim", R * 0.54, W + 0.04, cx, cy, cz, YELLOW, axis="y", segs=22)
    cyl(f"{prefix}_hub", R * 0.19, W + 0.10, cx, cy, cz, DARK, axis="y", segs=12)
    for i in range(lugs):
        out(f"{prefix}_lug{i} = box(0.17, {W*0.88:.3f}, 0.08) | move(0, 0, {R-0.02:.3f}) | rot(0, 0, 30) | rot(0, {i*360/lugs:g}, 0) | move({cx}, {cy}, {cz}) | {TIRE}")
    if nuts:
        for i in range(8):
            a = math.radians(i * 45 + 22)
            cyl(f"{prefix}_nut{i}", 0.038, 0.05,
                round(cx + math.cos(a) * R * 0.33, 3),
                round(cy + side * (w2 + 0.045), 3),
                round(cz + math.sin(a) * R * 0.33, 3), STEELD, axis="y", segs=6)

out("# John Deere S780 tarzı biçerdöver (gerçekçi ekstra model) — Sculta-Pipe, Z-up, metre")
out("# combine2-gen.py ile üretilir. Ön = +X. combine.sculta (kırmızı) aynen durur; bu ayrı modeldir.")
out()

# ------------------------------------------------------------------ gövde (loft)
loft("hull", [
    (0.95, 2.75, -3.85, 1.30),
    (1.55, 2.95, -4.00, 1.42),
    (2.20, 3.00, -4.05, 1.45),
    (2.62, 2.95, -4.00, 1.42)], GREEN)
box("hull_deck", 6.9, 2.75, 0.10, -0.52, 0, 2.60, GREEND)
for sgn in (1, -1):
    tag = "l" if sgn > 0 else "r"
    box(f"body_stripe_{tag}", 5.2, 0.03, 0.20, -0.55, sgn * 1.46, 2.28, YELLOW)
    box(f"body_skirt_{tag}", 5.5, 0.04, 0.40, -0.60, sgn * 1.35, 1.18, BLACK)
    box(f"decal_{tag}", 0.5, 0.03, 0.34, 2.25, sgn * 1.44, 2.52, WHITE)
    box(f"side_intake_{tag}", 1.1, 0.04, 0.55, -3.35, sgn * 1.44, 2.30, BLACK)
    for i in range(4):
        box(f"intake_slat_{tag}{i}", 0.06, 0.03, 0.48, -3.70 + i * 0.24, sgn * 1.47, 2.30, STEELD)

# dingiller
box("axle_f", 0.22, 3.4, 0.22, 2.05, 0, 1.02, DARK)
box("axle_r", 0.20, 2.3, 0.20, -2.75, 0, 0.79, DARK)

# ------------------------------------------------------------- grain tankı + uzantılar
loft("tank", [
    (2.62, 1.35, -3.35, 1.38),
    (3.05, 1.38, -3.38, 1.48),
    (3.42, 1.30, -3.30, 1.58),
    (3.58, 1.22, -3.22, 1.60)], GREEN)
for sgn in (1, -1):
    tag = "l" if sgn > 0 else "r"
    box(f"tank_ext_{tag}", 4.3, 0.05, 0.45, -1.0, sgn * 1.68, 3.66, BLACK, roll=(48 if sgn > 0 else -48))
    box(f"tank_screen_{tag}", 3.4, 0.95, 0.05, -1.15, sgn * 0.82, 3.60, DARK)
cyl("tank_auger_top", 0.09, 4.2, -1.0, 0, 3.64, GREEND, axis="x", segs=12)
# tank ön korkuluğu
for i, py in enumerate((-1.2, 0.0, 1.2)):
    cyl(f"tank_rail_post{i}", 0.025, 0.4, 1.42, py, 3.30, STEELD, segs=8)
out(f"tank_rail = tube([(1.42, -1.25, 3.48), (1.42, 1.25, 3.48)], r=0.025) | {STEELD}")

# motor üstü + arka ızgara
loft("engine_top", [
    (2.62, -3.30, -4.02, 1.30),
    (3.05, -3.38, -4.06, 1.36),
    (3.38, -3.45, -4.02, 1.28)], GREEND)
box("engine_grille_top", 1.15, 1.9, 0.07, -3.72, 0, 3.42, BLACK)
box("rear_grille", 0.07, 1.8, 0.9, -4.08, 0, 2.55, BLACK)
for i in range(5):
    box(f"rear_slat{i}", 0.04, 0.08, 0.82, -4.13, -0.56 + i * 0.28, 2.55, STEELD)
for sgn in (1, -1):
    box("rear_light_l" if sgn > 0 else "rear_light_r", 0.06, 0.3, 0.13, -4.10, sgn * 1.05, 1.95, REARL)

# saman parçalayıcı + diskler
box("chopper", 0.6, 2.2, 0.7, -4.12, 0, 1.05, BLACK, bevel=0.05)
for i, sy in enumerate((-0.7, 0.7)):
    cyl(f"spreader{i}", 0.34, 0.04, -4.42, sy, 0.62, STEELD, segs=18)
    box(f"spreader_arm{i}", 0.36, 0.10, 0.08, -4.28, sy, 0.78, DARK)

# ------------------------------------------------------- boşaltma burgusu (katlı, hinten)
cyl("auger_riser", 0.15, 0.95, 1.30, 1.30, 3.28, GREEND, segs=14)
cyl("auger_elbow", 0.17, 0.34, 1.30, 1.30, 3.74, GREEND, axis="y", segs=14)
cyl("auger_tube", 0.145, 4.9, -1.15, 1.30, 3.80, GREEN, axis="x", segs=16)
out(f"auger_spout = tube([(-3.60, 1.30, 3.80), (-4.05, 1.30, 3.32), (-4.18, 1.30, 3.08)], r=0.135) | {GREEN}")
box("auger_cradle", 0.10, 0.10, 0.30, -2.90, 1.30, 3.55, DARK)
box("auger_flap", 0.26, 0.26, 0.03, -4.18, 1.30, 3.02, BLACK, pitch=18)

# döner hava filtresi (kabin arkası sol köşe) + egzoz (sağ)
cyl("air_screen", 0.24, 0.55, 1.28, 1.02, 3.02, BLACK, segs=18)
cyl("air_screen_cap", 0.26, 0.06, 1.28, 1.02, 3.32, STEELD, segs=18)
cyl("air_screen_hub", 0.07, 0.62, 1.28, 1.02, 3.02, STEELD, segs=10)
cyl("exhaust_muffler", 0.13, 0.7, 1.45, -0.98, 2.85, BLACK, segs=14)
cyl("exhaust_stack", 0.065, 1.15, 1.45, -0.98, 3.55, BLACK, segs=10)
out(f"exhaust_tip = tube([(1.45, -0.98, 4.08), (1.48, -0.98, 4.18), (1.62, -0.98, 4.22)], r=0.06) | {BLACK}")

# --------------------------------------------------------------------- kabin
box("cab_lower", 1.4, 1.95, 0.75, 2.32, 0, 2.20, GREEN, bevel=0.04)
box("cab_upper", 1.35, 1.9, 1.15, 2.30, 0, 3.05, GREEN, bevel=0.04)
out(f"cab_glass_f = box(0.06, 1.62, 1.25) | rot(0, -16, 0) | move(3.04, 0, 3.05) | {GLASS}")
for sgn in (1, -1):
    box("cab_glass_l" if sgn > 0 else "cab_glass_r", 1.05, 0.05, 1.1, 2.38, sgn * 0.96, 3.05, GLASS)
box("cab_glass_b", 0.05, 1.4, 1.0, 1.61, 0, 3.05, GLASS)
box("cab_roof_trim", 1.42, 1.98, 0.06, 2.32, 0, 3.60, BLACK)
box("cab_roof", 1.5, 2.05, 0.14, 2.32, 0, 3.68, GREEN, bevel=0.03)
box("led_bar", 0.08, 1.5, 0.12, 3.08, 0, 3.60, BLACK)
for i in range(6):
    box(f"led_lamp{i}", 0.04, 0.16, 0.08, 3.13, -0.60 + i * 0.24, 3.60, LIGHT)
box("cab_light_panel", 0.05, 1.3, 0.24, 3.00, 0, 2.32, BLACK)
for sgn in (1, -1):
    box("cab_light_l" if sgn > 0 else "cab_light_r", 0.06, 0.24, 0.12, 3.04, sgn * 0.40, 2.32, LIGHT)
cyl("beacon_base", 0.06, 0.03, 1.78, 0.80, 3.77, BLACK, segs=10)
cyl("beacon", 0.05, 0.12, 1.78, 0.80, 3.84, BEACON, segs=10)
for sgn in (1, -1):
    tag = "l" if sgn > 0 else "r"
    out(f"mirror_arm_{tag} = tube([(2.92, {sgn*0.90}, 3.30), (3.32, {sgn*1.34}, 3.26), (3.36, {sgn*1.37}, 2.96)], r=0.025) | {BLACK}")
    box(f"mirror_{tag}", 0.06, 0.20, 0.38, 3.36, sgn * 1.37, 2.82, BLACK)
    box(f"mirror_glass_{tag}", 0.02, 0.16, 0.32, 3.32, sgn * 1.37, 2.82, GLASS)

# ön-sol merdiven (ön lastiğin önünde) + platform + korkuluklar
box("ladder_platform", 0.55, 0.45, 0.06, 3.10, 1.12, 2.02, DARK)
box("ladder_arm", 0.5, 0.08, 0.08, 2.80, 1.05, 1.98, DARK)
for i, sz in enumerate((1.68, 1.34, 1.00, 0.66)):
    box(f"ladder_step{i}", 0.44, 0.34, 0.05, 3.22, 1.14, sz, DARK)
out(f"ladder_rail_a = tube([(3.22, 0.98, 2.20), (3.30, 1.02, 0.55)], r=0.022) | {STEELD}")
out(f"ladder_rail_b = tube([(3.22, 1.30, 2.20), (3.30, 1.30, 0.55)], r=0.022) | {STEELD}")
out(f"ladder_rail_top = tube([(3.22, 0.98, 2.20), (2.95, 1.02, 2.35)], r=0.022) | {STEELD}")

# ----------------------------------------------------------------- besleyici
box("feederhouse", 1.9, 1.42, 0.85, 3.85, 0, 1.45, GREEND, pitch=38)
box("feeder_face", 0.7, 1.42, 0.80, 4.52, 0, 0.92, BLACK, pitch=38)
cyl("feeder_drum", 0.42, 1.5, 4.68, 0, 0.86, BLACK, axis="y", segs=18)
for sgn in (1, -1):
    box("feeder_side_l" if sgn > 0 else "feeder_side_r", 1.9, 0.06, 0.7, 3.85, sgn * 0.74, 1.45, GREEN, pitch=38)
    cyl("feeder_pivot_l" if sgn > 0 else "feeder_pivot_r", 0.20, 0.10, 3.15, sgn * 0.76, 2.02, STEELD, axis="y", segs=14)

# ----------------------------------------------------------------- tabla (draper 7.6 m)
box("header_pan", 1.35, 7.6, 0.10, 5.05, 0, 0.42, GREEND)
for sgn in (1, -1):
    box("belt_l" if sgn > 0 else "belt_r", 1.25, 2.9, 0.05, 5.05, sgn * 1.85, 0.50, BELT)
box("header_center", 1.35, 1.5, 0.35, 4.75, 0, 0.60, GREEN)
cyl("header_drum", 0.30, 1.5, 4.58, 0, 0.80, GREEND, axis="y", segs=16)
out(f"header_back = box(0.10, 7.6, 0.75) | rot(0, -16, 0) | move(4.38, 0, 0.85) | {GREEN}")
for sgn in (1, -1):
    box("header_side_l" if sgn > 0 else "header_side_r", 1.5, 0.10, 0.85, 5.0, sgn * 3.75, 0.80, GREEN)
    box("header_toprail_l" if sgn > 0 else "header_toprail_r", 1.5, 0.14, 0.10, 5.0, sgn * 3.75, 1.26, GREEN)
box("cutter_beam", 0.24, 7.6, 0.16, 5.72, 0, 0.30, STEELD)
box("knife_strip", 0.10, 7.55, 0.05, 5.82, 0, 0.31, STEEL)
for i in range(38):
    box(f"cutter_guard{i}", 0.24, 0.16, 0.08, 5.88, -3.71 + i * 0.20, 0.22, STEELD)
for sgn in (1, -1):
    tag = "l" if sgn > 0 else "r"
    yaw = 10 if sgn > 0 else -10
    out(f"divider_{tag} = cone(0.34, 0.02, 1.9, segs=4) | scale(0.55, 0.85, 1) | rot(0, 90, 0) | rot(0, 0, {yaw}) | move(5.35, {sgn*3.88}, 0.42) | {GREEN}")
    # tabla destek tekerlekleri
    cyl(f"header_wheel_{tag}", 0.26, 0.18, 4.60, sgn * 3.45, 0.26, BLACK, axis="y", segs=16)
    box(f"header_wheel_fork_{tag}", 0.5, 0.08, 0.5, 4.62, sgn * 3.45, 0.55, GREEND)
    # makara kolları
    box(f"reel_arm_{tag}", 1.18, 0.09, 0.16, 5.08, sgn * 3.62, 1.08, BLACK, pitch=7)

# makara: mil + örümcekler + 6 kangal + yoğun dişler
RCX, RCZ = 5.62, 1.02
cyl("reel_shaft", 0.05, 7.3, RCX, 0, RCZ, STEELD, axis="y", segs=10)
RING = "[(0.46,-0.04),(0.54,-0.04),(0.54,0.04),(0.46,0.04),(0.46,-0.04)]"
for si, sy in enumerate((-3.55, -1.20, 1.20, 3.55)):
    out(f"reel_spider{si} = revolve({RING}, segs=28) | rot(90, 0, 0) | move({RCX}, {sy:g}, {RCZ}) | {BLACK}")
    for k in range(6):
        out(f"reel_spoke{si}_{k} = box(0.04, 0.04, 0.52) | move(0, 0, 0.25) | rot(0, {k*60}, 0) | move({RCX}, {sy:g}, {RCZ}) | {BLACK}")
for b in range(6):
    a = b * 60
    out(f"reel_bat{b} = box(0.04, 7.35, 0.13) | move(0, 0, 0.48) | rot(0, {a}, 0) | move({RCX}, 0, {RCZ}) | {BLACK}")
    for t in range(24):
        ty = -3.55 + t * (7.1 / 23)
        out(f"reel_tine{b}_{t} = cone(0.008, 0.001, 0.12, segs=4) | move(0, 0, 0.60) | rot(0, {a}, 0) | move({RCX}, {ty:.3f}, {RCZ}) | {STEELD}")

# ----------------------------------------------------------------- tekerlekler (çift ön)
wheel("wheel_fil", 2.05,  1.32, 1.02, 1.02, 0.62, +1, lugs=18, nuts=False)
wheel("wheel_fol", 2.05,  2.04, 1.02, 1.02, 0.62, +1, lugs=18, nuts=True)
wheel("wheel_fir", 2.05, -1.32, 1.02, 1.02, 0.62, -1, lugs=18, nuts=False)
wheel("wheel_for", 2.05, -2.04, 1.02, 1.02, 0.62, -1, lugs=18, nuts=True)
wheel("wheel_rl", -2.75,  1.18, 0.79, 0.79, 0.52, +1, lugs=16, nuts=True)
wheel("wheel_rr", -2.75, -1.18, 0.79, 0.79, 0.52, -1, lugs=16, nuts=True)
for sgn in (1, -1):
    box("front_mudflap_l" if sgn > 0 else "front_mudflap_r", 0.05, 0.66, 0.55, 0.98, sgn * 1.32, 0.85, BLACK)
    box("front_mudflap2_l" if sgn > 0 else "front_mudflap2_r", 0.05, 0.66, 0.55, 0.98, sgn * 2.04, 0.85, BLACK)

open("combine2.sculta", "w", encoding="utf-8").write("\n".join(L) + "\n")
print(f"combine2.sculta yazıldı: {len(L)} satır")
