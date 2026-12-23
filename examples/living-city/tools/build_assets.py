"""Çizimden oyunun kullandığı katmanları üretir.

    python build_assets.py ORIJINAL.png BUYUTULMUS.png

ORIJINAL   1463x1075 çizim (data.js koordinatları bu boyuta göre).
BUYUTULMUS Aynı çizimin 4x büyütülmüş hali (Real-ESRGAN x4plus-anime ile üretildi).

Çıktılar (assets/):
  city.webp     zemin resmi
  front.webp    yolların önünde kalan ağaç/çalılar: araç ve insanların ÜSTÜNE çizilir
  windows.webp  pencerelerin gece ışığı
  ../js/windows.js  her pencerenin [x, y, w, h, bina] kutusu
Gerekenler: pillow numpy scipy
"""
import json, pathlib, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCALE = 2.75  # 4096 px'lik mobil doku sınırının altında kalır
s = (ROOT / "js/data.js").read_text()
C = json.loads(s[s.index("= {") + 2 : s.rindex(";")])
W, H, K = C["w"], C["h"], C["k"]
src = Image.open(sys.argv[1]).convert("RGB")
size = (round(W * SCALE), round(H * SCALE))
big = Image.open(sys.argv[2]).convert("RGB").resize(size, Image.LANCZOS)
big.save(ROOT / "assets/city.webp", quality=88, method=6)

px = np.asarray(src).astype(float)
R, G, B = px[..., 0], px[..., 1], px[..., 2]
yy, xx = np.mgrid[0:H, 0:W].astype(float)

def dist(poly):
    """Çoklu çizgiye uzaklık ve en yakın noktanın ne kadar altında kalındığı.
    Dikey eksen izometrik ezilmeden kurtarılarak ölçülür."""
    best, below = np.full((H, W), 1e9), np.zeros((H, W))
    for (ax, ay), (bx, by) in zip(poly, poly[1:]):
        ay, by = ay / K, by / K
        dx, dy = bx - ax, by - ay
        t = np.clip(((xx - ax) * dx + (yy / K - ay) * dy) / (dx * dx + dy * dy), 0, 1)
        d = np.hypot(xx - ax - t * dx, yy / K - ay - t * dy)
        near = d < best
        best = np.where(near, d, best)
        below = np.where(near, yy / K - ay - t * dy, below)
    return best, below

# Yolun izleyiciye yakın yarısını örten yapraklar kesin olarak öndeki ağaçlardır.
band = np.zeros((H, W), bool)
width = {"hwy": 44, "road": 27, "dirt": 14}
lines = [([C["nodes"][e[0]]] + (e[3] if len(e) > 3 else []) + [C["nodes"][e[1]]], width[e[2]]) for e in C["edges"] if e[2] != "lot"]
for poly, w in lines + [(C["rail"], 9)]:
    d, below = dist(poly)
    # rayın kendi koyu kenarı yeşile çaldığından orada yalnızca parlak yaprağı say
    band |= (d < w) & (below > -3) & ((G > 88) | (poly is not C["rail"]))
d, below = dist([C["track"]["c1"], C["track"]["c2"]])
band |= (d > 55) & (d < 70) & (below > 0)

owner = Image.new("I", (W, H), 0)
dr = ImageDraw.Draw(owner)
for i, b in enumerate(C["buildings"]):
    dr.polygon([tuple(p) for p in b["base"] + b["top"]], fill=i + 1)
owner = np.asarray(owner)

# Ağaç yeşili koyu ve az kırmızılıdır; çimen sarıya kaçar.
leaf = (G > R * 1.12) & (G > B * 1.2) & ((R < G * 0.52) | (G < 105)) & (G > 35)
leaf = ndi.binary_closing(leaf, iterations=2) & (G > R * 1.02) & (G > B)
leaf &= owner == 0
raw, leaf = leaf, leaf & band
for _ in range(15):  # ağacın yolun üstüne taşan tepesi de aynı ağaca aittir
    leaf[:-1] |= raw[:-1] & leaf[1:]
lab, n = ndi.label(leaf)
cnt = ndi.sum(leaf, lab, range(n + 1))
leaf = (cnt > 25)[lab]
alpha = Image.fromarray((leaf * 255).astype("uint8")).resize(size, Image.BICUBIC)
front = big.copy(); front.putalpha(alpha)
front.save(ROOT / "assets/front.webp", quality=88, method=6)

# Pencereler: bina siluetinin içinde kalan küçük mavi/lacivert lekeler
glass = (B > R * 1.18) & (B > 60) & (G > R * 0.95)
WALL = {"otel": 24, "pideci": 21, "kofteci": 24, "balikci": 26, "kebapci": 24, "galerioto": 40, "koseapt": 62, "sariapt": 44}
rects, mask = [], np.zeros((H, W), bool)
for i, b in enumerate(C["buildings"]):
    if b["id"] in ("stadyum", "karavan", "koskkirmizi", "gecekulubu", "hipodrom", "gise", "itfaiye", "otopark"):
        continue
    lum = px.mean(2)
    m = glass & (owner == i + 1)
    if b["id"] in WALL:  # çatıdaki tabela ve cam yansımalarını ele
        foot = np.interp(xx[0], [p[0] for p in b["base"]], [p[1] for p in b["base"]])
        m &= yy > foot - WALL[b["id"]]
    if b["id"] == "hastane":
        m &= (B > 150) & (yy > 440)
    if b["id"] in ("maviapt", "teknoloji", "polis", "galeri", "cicekci", "kitapci"):
        # duvar da mavi: duvardan belirgin koyu ya da açık olan camı al
        m &= (lum < 92) | ((lum > 165) & (G > 150))
    lab, n = ndi.label(m)
    for j, sl in enumerate(ndi.find_objects(lab)):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        c = lab[sl] == j + 1
        if not (10 <= c.sum() <= (600 if b["id"] == "galerioto" else 170) and w <= 60 and 4 <= h <= 45 and w >= 3 and c.sum() / (w * h) > 0.32):
            continue
        mask[sl] |= c
        rects.append([sl[1].start, sl[0].start, w, h, i])
# Otel kulelerinin kat bantları tek leke halinde olduğundan pencereleri elle dizilir
hotel = next(i for i, b in enumerate(C["buildings"]) if b["id"] == "otel")
towers = [(911, 931, 797, 0.34, 11), (937, 957, 803, -0.34, 10), (965, 984, 778, 0.05, 12)]
for x0, x1, y0, slope, floors in towers:
    for f in range(floors):
        for x in range(x0, x1, 5):
            y = round(y0 + f * 7.6 + (x - x0) * slope)
            mask[y : y + 4, x : x + 3] = True
            rects.append([x, y, 3, 4, hotel])
mask = ndi.binary_fill_holes(mask)
# Yumuşat ve yeniden eşikle: büyütünce basamaklı kenar kalmaz
soft = ndi.gaussian_filter(ndi.zoom(mask.astype(np.float32), 3, order=0), 1.6)
soft = np.clip((soft - 0.38) / 0.24, 0, 1)
a = np.asarray(Image.fromarray((soft * 255).astype("uint8")).resize(size, Image.LANCZOS)).astype(float)
bl = np.asarray(big).astype(float).mean(2, keepdims=True) / 255
warm = np.clip(np.array([255, 205, 110]) * (0.72 + 0.5 * bl), 0, 255)
Image.fromarray(np.dstack([warm, a]).astype("uint8"), "RGBA").save(ROOT / "assets/windows.webp", quality=80, method=6)
(ROOT / "js/windows.js").write_text("// tools/build_assets.py üretir\nwindow.WINDOWS = " + json.dumps(rects, separators=(",", ":")) + ";\n")
print("pencere:", len(rects), "agac pikseli:", int(leaf.sum()))
