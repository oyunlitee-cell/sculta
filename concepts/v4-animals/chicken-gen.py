#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
v4 tavuk — Sculta üreteci (Z-up, metre, ön +X).
Tarz: Hay Day tombul tavuk: yumurta gövde, kocaman kafa, kırmızı ibik/gerdan,
turuncu gaga+bacaklar, arkada 3 tüy kuyruk, yanlarda kanatlar.
Boy ~1.55 m (karikatür oranda iri, araziye uygun).
Çalıştırma: python3 chicken-gen.py  -> chicken-v4.sculta (+ eval GLB)
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))

def n(v): return '%g' % v

def mat(name, color, roughness=0.7):
    return f'mat("{name}", color={color}, metallic=0, roughness={roughness})'

WHITE  = mat("chicken_white_v4",  (0.96, 0.94, 0.88), 0.8)
CREAM  = mat("chicken_cream_v4",  (0.88, 0.80, 0.66), 0.85)
RED    = mat("chicken_red_v4",    (0.90, 0.16, 0.12), 0.5)
ORANGE = mat("chicken_orange_v4", (0.95, 0.55, 0.16), 0.6)
BLACK  = mat("chicken_eye_v4",    (0.07, 0.06, 0.06), 0.35)

L = ["# v4 tavuk: Hay Day tombul tavuk, boy ~1.55 m.\n"]

def part(name, expr, m):
    L.append(f"{name} = {expr} | {m}")

# gövde: yumurta
part("body", "sphere(0.5, segs=12, rings=10) | scale(1.12, 0.96, 1.02) | move(0, 0, 0.68) | smooth(35)", WHITE)
# boyun/göğüs geçişi
part("neck", "sphere(0.3, segs=10, rings=8) | scale(1.0, 0.85, 1.15) | move(0.34, 0, 0.98) | smooth(35)", WHITE)
# kafa
part("head", "sphere(0.27, segs=12, rings=10) | scale(1.02, 0.95, 1.0) | move(0.50, 0, 1.18) | smooth(35)", WHITE)
# gaga (+X'e dönük koni)
part("beak", "cone(0.085, 0.012, 0.30, segs=8) | move(0, 0, 0.15) | rot(0, 90, 0) | move(0.68, 0, 1.14)", ORANGE)
# ibik: 3 kırmızı top
for i, (cx, cz, r) in enumerate([(0.62, 1.42, 0.075), (0.52, 1.47, 0.095), (0.42, 1.42, 0.075)]):
    part(f"comb{i+1}", f"sphere({r}, segs=8, rings=6) | move({n(cx)}, 0, {n(cz)})", RED)
# gerdan (gaga altı)
part("wattle", "sphere(0.075, segs=8, rings=6) | scale(1, 0.8, 1.25) | move(0.66, 0, 0.92)", RED)
# gözler
for i, sy in enumerate([0.20, -0.20]):
    part(f"eye{i+1}", f"sphere(0.042, segs=8, rings=6) | move(0.68, {n(sy)}, 1.22)", BLACK)
# kanatlar
for i, sy in enumerate([0.40, -0.40]):
    part(f"wing{i+1}", f"sphere(0.30, segs=10, rings=8) | scale(1.2, 0.38, 0.8) | move(-0.02, {n(sy)}, 0.66) | smooth(35)", CREAM)
# kuyruk: arkada 3 tüy koni
for i, az in enumerate([-28, 0, 28]):
    m = WHITE if az == 0 else CREAM
    part(f"tail{i+1}", f"cone(0.085, 0.012, 0.48, segs=7) | move(0, 0, 0.24) | rot(0, -58, 0) | rot(0, 0, {az}) | move(-0.34, 0, 0.92)", m)
# bacaklar + ayaklar
for i, sy in enumerate([0.17, -0.17]):
    part(f"leg{i+1}", f"cone(0.038, 0.032, 0.40, segs=6) | move(0.06, {n(sy)}, 0.20)", ORANGE)
    part(f"foot{i+1}", f"sphere(0.085, segs=8, rings=6) | scale(1.5, 1.15, 0.4) | move(0.10, {n(sy)}, 0.03)", ORANGE)

out = os.path.join(HERE, "chicken-v4.sculta")
with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(L) + "\n")
print("yazıldı:", out)
