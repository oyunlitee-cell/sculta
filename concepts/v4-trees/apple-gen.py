#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
v4 elma ağacı — Sculta-Pipe üreteci (Z-up, metre), internet referanslarına göre baştan tasarım.
İncelenen tarzlar: BlendKit/SummerEngine düşük poli elma ağaçları (refs/ klasörü):
  - taç: tek düzgün top değil, faceted çekirdek toplar + yüzeyde küçük tomurcuk (brokoli) kümeleri
  - gövde: kısa, kalın, kökte genişleyen; taç altında kısa dallar görünür
  - elmalar: tomurcuk aralarına gömülü, parlak kırmızı
  - renk: üstte açık/güneşli yeşil, altta koyu yeşil
Üretir: apple-tree-v4.sculta, apple-orchard-v4.sculta. Boy ~3.9 m, taç ~3.6 m.
Çalıştırma: python3 apple-gen.py
"""
import math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
R = random.Random(42)

def n(v): return '%g' % v
def f4(v): return f"{v:.4f}"

def mat(name, color, roughness=0.7, metallic=0.0):
    return f'mat("{name}", color={color}, metallic={metallic}, roughness={roughness})'

BARK   = mat("apple_bark_v4",  (0.45,0.30,0.18), 0.9)
GREENS = [mat("apple_leaf_deep_v4", (0.22,0.52,0.20), 0.7),    # 0 koyu (alt)
          mat("apple_leaf_mid_v4",  (0.34,0.66,0.24), 0.65),   # 1 orta
          mat("apple_leaf_lt_v4",   (0.50,0.77,0.28), 0.6),    # 2 açık
          mat("apple_leaf_sun_v4",  (0.64,0.86,0.36), 0.55)]   # 3 güneşli (tepe)
APPLE1 = mat("apple_red_v4",   (0.95,0.16,0.12), 0.25)
APPLE2 = mat("apple_red2_v4",  (0.97,0.26,0.15), 0.25)


def green_by_height(z, jitter):
    if z > 3.25: base = 3
    elif z > 2.75: base = 2
    elif z > 2.15: base = 1
    else: base = 0
    return GREENS[max(0, min(3, base + jitter))]


def emit_tree(L, parts):
    def part(name, expr, m):
        L.append(f"{name} = {expr} | scale(2, 2, 2) | {m}")  # boy 2 katı (orantı korunur)
        parts.append((name, m))

    # gövde: kısa, kalın, kökte genişleyen loft
    st = [(0.00,0.000,0.30),(0.25,0.005,0.20),(0.80,0.020,0.14),(1.30,0.040,0.105),(1.55,0.050,0.085)]
    seg = 7; prof = []
    for (z, cx, r) in st:
        pts = ", ".join(f"({f4(cx+r*math.cos(2*math.pi*i/seg))}, {f4(r*math.sin(2*math.pi*i/seg))})" for i in range(seg))
        prof.append(f"({f4(z)}, [{pts}])")
    part("t_trunk", "loft([\n    " + ",\n    ".join(prof) + "\n  ]) | smooth(20)", BARK)
    # kök çıkıntıları
    for i, az in enumerate([30, 120, 210, 300]):
        part(f"t_root{i+1}", f"cone(0.080, 0.022, 0.30, segs=6) | move(0, 0, 0.15) | rot(0, 58, 0) | rot(0, 0, {az}) | move(0, 0, 0.09)", BARK)
    # görünür kısa dallar (gövde üstünden taç içine)
    S = (0.04, 0.0, 1.35)
    for i, (azd, tilt, ln) in enumerate([(25,38,1.15),(140,44,1.05),(255,36,1.1)]):
        part(f"t_limb{i+1}", f"cone(0.075, 0.032, {n(ln)}, segs=6) | move(0, 0, {n(ln/2)}) | rot(0, {tilt}, 0) | rot(0, 0, {azd}) | move({n(S[0])}, {n(S[1])}, {n(S[2])})", BARK)

    # taç çekirdekleri: faceted icosphere'ler (referanslardaki köşeli kütle)
    cores = [
        (( 0.00, 0.00, 2.75), 1.00),
        ((-0.85, 0.20, 2.45), 0.74),
        (( 0.90,-0.15, 2.50), 0.78),
        (( 0.10, 0.85, 2.35), 0.70),
        ((-0.10,-0.85, 2.45), 0.72),
        (( 0.55, 0.45, 3.15), 0.66),
        ((-0.50,-0.40, 3.10), 0.62),
    ]
    CC = (0.0, 0.0, 2.65)
    puffs = []
    for ci, (C, r) in enumerate(cores):
        part(f"t_core{ci+1}", f"icosphere({n(r)}, subdiv=1) | move({n(C[0])}, {n(C[1])}, {n(C[2])}) | flat()", green_by_height(C[2], 0))
        # yüzey tomurcukları (brokoli kümesi): Fibonacci yönleriyle
        cnt = 9 if r > 0.8 else 7
        for i in range(cnt):
            yy = 1.0 - (i+0.5)/cnt*1.7          # -0.7 .. +0.92 (çoğunlukla üst/yan)
            rad = math.sqrt(max(0.0, 1-yy*yy))
            th = i*2.399963 + ci*1.3
            d = (rad*math.cos(th), rad*math.sin(th), yy)
            pr = r * R.uniform(0.30, 0.43)
            pc = (C[0]+d[0]*(r*0.78), C[1]+d[1]*(r*0.78), C[2]+d[2]*(r*0.78))
            puffs.append((pc, pr, d))
    for pi, (pc, pr, d) in enumerate(puffs):
        jit = R.choice([-1, 0, 0, 1])
        part(f"t_puff{pi+1}", f"sphere({n(pr)}, segs=8, rings=6) | move({n(pc[0])}, {n(pc[1])}, {n(pc[2])}) | smooth(50)", green_by_height(pc[2]+pr, jit))
    # elmalar: tomurcuklar arasına/taç yüzeyine gömülü
    ai = 0
    for pi, (pc, pr, d) in enumerate(puffs):
        if pi % 2 == 1: continue
        vx, vy, vz = pc[0]-CC[0], pc[1]-CC[1], pc[2]-CC[2]
        vl = math.sqrt(vx*vx+vy*vy+vz*vz) or 1.0
        dist = pr*0.78
        ax, ay, az2 = pc[0]+vx/vl*dist, pc[1]+vy/vl*dist, pc[2]+vz/vl*dist
        if az2 < 1.55: continue
        ar = R.uniform(0.078, 0.098)
        ai += 1
        part(f"t_apple{ai}", f"sphere({n(ar)}, segs=8, rings=6) | scale(1, 1, 1.06) | move({n(ax)}, {n(ay)}, {n(az2)})",
             APPLE1 if ai % 2 else APPLE2)
    # yere düşmüş elmalar
    for i, (gx, gy) in enumerate([(0.62,0.5),(-0.58,0.62),(0.22,-0.8)]):
        part(f"t_fallen{i+1}", f"sphere(0.068, segs=8, rings=6) | move({n(gx)}, {n(gy)}, 0.062)", APPLE2 if i % 2 else APPLE1)
    return parts


def build_tree():
    L = ["# v4 elma ağacı (referans tasarımı, 2 kat boy): faceted çekirdek + tomurcuk taç. Boy ~7.8 m.\n"]
    emit_tree(L, [])
    return "\n".join(L) + "\n"


def build_orchard():
    L = ["# v4 elma bahçe öbeği: 3 ağaç (ana + 2 yavru).\n"]
    parts = emit_tree(L, [])
    for (cn, (px, py), tilt, az, sc) in [(2, (5.4, 1.8), 3, 120, 0.85), (3, (-5.0, -2.0), 4, 250, 1.08)]:
        for (nm, m) in parts:
            L.append(f"{nm}_c{cn} = {nm} | scale({n(sc)}, {n(sc)}, {n(sc)}) | rot(0, {n(tilt)}, 0) | rot(0, 0, {n(az)}) | move({n(px)}, {n(py)}, 0) | {m}")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    files = {
        "apple-tree-v4.sculta": build_tree(),
        "apple-orchard-v4.sculta": build_orchard(),
    }
    for fname, text in files.items():
        with open(os.path.join(HERE, fname), "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"{fname}: {len(text.splitlines())} satır")
