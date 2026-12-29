# Tekerlek İzi (çimenli yol dokusu)

Çimenli yolun üstüne çizilen çift tekerlek izi dokusunun kayıtlı hâli (sonra kullanmak için — beğenildi, sahneden kaldırıldı).

- Dosya: `tekerlek-izi.png` (128 × 1024, RGBA şeffaf)
- Desen: iki toprak izi bandı, merkezler **36 ve 92 px** (araları ~1,3 m); çekirdek `#85592f` %35 opaklık + dağınık benekler `#8a5f36` / `#75502c`
- Kullanım: 3 m genişliğindeki çimenli yolun üstüne şeffaf malzeme ile serilir; boyuna tekrar **6** (63,25 m yol boyunda), `depthWrite: false`, roughness 1
- Kaynak: `harita-onizleme/index.html` içindeki eski `makeRutTexture()` (sahneden kaldırıldı)

Not: PNG, aşağıdaki JS kodunun Python (PIL, seed 42) ile üretilmiş eşdeğeridir; desen prosedürel olduğu için benekler bire bir aynı değil, görünüm aynıdır.

```js
function makeRutTexture() {
  const c = document.createElement('canvas'); c.width = 128; c.height = 1024;
  const g = c.getContext('2d');
  const bands = [36, 92]; // iki izin merkezleri (tuval px): arasi ~1,3 m tekerlek izi
  for (const bx of bands) {
    for (let i = 0; i < 900; i++) { // daginik toprak benekleri (yumusak kenar)
      const x = bx + (Math.random() * 2 - 1) * 11;
      const y = Math.random() * 1024;
      g.globalAlpha = .12 + Math.random() * .3;
      g.fillStyle = Math.random() < .5 ? '#8a5f36' : '#75502c';
      g.fillRect(x, y, 2 + Math.random() * 4, 3 + Math.random() * 9);
    }
    g.globalAlpha = .35; g.fillStyle = '#85592f';
    g.fillRect(bx - 6, 0, 12, 1024); // iz cekirdegi
  }
  g.globalAlpha = 1;
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(1, 6); // iz deseni yol boyunca tekrarlanir
  t.anisotropy = renderer.capabilities.getMaxAnisotropy();
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
```

Not: Bu parca sahneden kaldirildi; kayit olarak duruyor, sonra kullanilabilir.
