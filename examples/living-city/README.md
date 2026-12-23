# Sahilkent: yaşayan izometrik şehir

Elle çizilmiş bir şehir haritasını canlı bir simülasyona dönüştüren, bağımlılıksız bir tarayıcı uygulaması.
Derleme adımı yoktur: `index.html` dosyasını tarayıcıda aç ya da bu klasörde `python3 -m http.server` çalıştır.

`?saat=21` ile istediğin saatten başlatabilirsin.

| Dosya | Görevi |
|---|---|
| `js/data.js` | Haritanın verisi: yollar, binalar, kapılar, lambalar. Koordinatlar 1463x1075 çizimin pikselleri |
| `js/world.js` | Geometri, yol ve kaldırım ağı, yol bulma, "binanın arkasında mı" testi |
| `js/sim.js` | Saat, hava, trafik, sakinler, tren, gemi, yarış, maç, yangın |
| `js/draw.js` | Araç, insan, tren, tekne gibi hareketli nesnelerin çizimi |
| `js/main.js` | Kamera, gece ışığı, arayüz, ana döngü |
| `tools/build_assets.py` | Çizimden `assets/` katmanlarını ve `js/windows.js` dosyasını üretir |

Bina adı, çalışma saati ya da meslek değiştirmek için `js/data.js` yeterlidir.

Telefon için tek dosya: `python3 tools/build_single.py` komutu her şeyi `sahilkent.html` içinde toplar.
