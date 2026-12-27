# 🌾🌽 Hasat Oyunu v4

v4, v3'ün devamı olarak ayrı klasörde geliştiriliyor (v3 dondurulmuş yedek olarak duruyor).

**v4 yenilikleri:**
- Tarla ikiye bölündü: **batı = buğday**, **doğu = mısır** (karolar 5–20 buğday, 21–36 mısır)
- Yeni Sculta modelleri (bkz. `../concepts/v4-plants/plants-v4-gen.py`): tombul v4 buğdayı + taneli-kavuzlu mısır; tarla için hafif instancing varyantları (`wheat-field-v4`, `corn-field-v4`)
- Mısır hasadı: hücre başına 8 koçan 🌽, ₺3/koçan, mısır deposu kapasitesi 2000. Depoda buğdayla birlikte satılır
- Saman balyaları yalnızca buğdaydan çıkar (v3'teki gibi)
- Harita tasarımı **v5**'te: şimdilik v3 iskeleti (120×84 m, DEPO batıda)

> Kural (v3'ten): SADECE araçta gerçekten var olan özellikleri uygula. Olmayan bir parça için o maddeyi tamamen ATLA.

---

# 🌾 Hasat Zamanı — İzometrik Tarım Oyunu

2D izometrik bir tarım oyunu. Oyundaki **tek 3D modeller** araçlardır; araçlar
bu deponun dili **Sculta** ile üretilip GLB olarak oyuna gömülmüştür. Tarla,
ağaçlar, ahır, balyalar ve efektlerin tamamı 2D'dir (canvas dokuları + sprite'lar).

## Oynanış

1. **Biçerdöverle** (kırmızı) buğdayı biç — tabla (header) genişliğince biçer,
   arkanda anız + saman şeridi kalır, düzenli aralıklarla balya oluşur.
2. Buğday tankı (80 t) dolunca batıdaki **DEPO** bölgesine gidip siloya boşalt (₺ kazan).
3. **Tab** ile balya traktörüne geç, balyaları römorkuna topla (8 kapasite),
   DEPO'da sat (₺350/balya).
4. Yakıt DEPO'da otomatik dolar. Tüm buğdayı biçip balyaları satarsan kazanırsın!

| Tuş | İşlev |
|---|---|
| `W A S D` / ok tuşları | Sür / yönlendir |
| `Shift` | Hızlı sür |
| `Tab` veya `1` / `2` | Araç değiştir |
| `+` / `−`, fare tekerleği | Kamerayı yakınlaştır / uzaklaştır |

Mobilde ekrandaki D-pad ve butonlar kullanılır.

## Çalıştırma

Statik site — herhangi bir HTTP sunucusu yeterli:

```bash
cd game && python3 -m http.server 8000
# http://localhost:8000/
```

## Modeller (Sculta)

Araçlar ayrı `.sculta` dosyalarından çok parçalı GLB sahnelerine çevrildi
(Z-up → GLB Y-up; ön yönü +X):

```bash
npx sculta-3d eval --strict --scene --out combine.glb   --render preview-combine.png   --view iso models/combine.sculta
python3 models/combine2-gen.py && npx sculta-3d eval --strict --scene --out combine2.glb --render preview-combine2.png --view iso models/combine2.sculta  # ekstra gerçekçi JD S780 tarzı model (oyunda kırmızı combine kullanılır)
npx sculta-3d eval --strict --scene --out collector.glb --render preview-collector.png --view iso models/collector.sculta
```

- `models/combine-gen.py` → `models/combine.sculta` — biçerdöver (Case IH tarzı, 330+ parça): tabla, kafes makara, sivri dividerlar, besleme hunisi, loft gövde/tank, katlı boşaltma burgusu, merdivenli kabin, sırtlı lastikler: gövde, buğday tankı, kabin camı, tabla,
  makara, boşaltma burgusu, tekerlekler, farlar…
- `models/collector-gen.py` → `models/collector.sculta` (New Holland tarzı traktör: loft kaput, ızgara/ağırlık, camlı kabin, merdiven, ayna/tepe lambası, çamurluklar; Bailey tarzı iskelet balya römorku) — traktör + balya römorku (toplama kolu ve makarasıyla).
- `models/wheat.sculta` — yetişkin buğday sapı (tek örnek, ~1.07 m): boğumlu sap
  (`loft`), kemerli yapraklar (`sheet`), iki sıralı başakçıklar (`revolve` taneleri)
  ve uzun kılçıklar (`cone`). `models/wheat-clump.sculta` aynı sapın 5'li demeti. Demet, oyunda tarla kenarlarında (kuzey/güney/doğu şeritleri ve
ahır arkası) materyale göre birleştirilip instanced 3D dekor olarak kullanılır;
Ayrıca `models/wheat-field.sculta` (ultra-hafif tarla varyantı, sap başına ~1.3k üçgen)
tarlanın kendisinde kullanılır: biçilebilir tarlanın zemini altın buğday kanopisi dokusu (yukarıdan toprak görünmez; sıra şeritleri + başak benekleri)
dokusudur, üstüne karo başına 16 instanced 3D sap (mobilde 4) — toplam 12.288 sap) + tarlayı santimi santimine kaplayan çapraz kart buğday katmanı (karo başına 100 kart, mobilde 49
toplam 76.800/37.632 kart dizilir; karo
biçilince saplar gizlenir, anız dokusu kalır.
  İkisi de `models/wheat-gen.py` ile üretilir (`python3 wheat-gen.py`).
  Önizlemeler: `preview-wheat-front.png`, `preview-wheat-iso.png`,
  `preview-wheat-clump-iso.png`.

## Teknik notlar

- Three.js (WebGL) + ortografik izometrik kamera, araç `GLTFLoader` ile yüklenir.
- Zemin tek canvas dokusudur; biçilen her karo anında dokuya yeniden çizilir.
- Araştırma temeli: Farming Simulator mekanikleri (tabla ile biçme, saman şeridi,
  balya toplama) ve kazanç/yakıt dengesi.

## Çiftlik sistemi (Hay Day tarzı)

Haritanın batısında binalar, kuzeyinde bahçe yatakları var:

- **Bahçe yatakları** (kuzey, 5 yatak): Buğday 🌾, Mısır 🌽, Havuç 🥕, Kabak 🎃, Çilek 🍓.
  Yanaş + **[E]** ile ek, büyüme aşamalarını izle (filiz → orta → olgun), hazır olunca [E] ile topla.
  Buğday hasadı tanka tahıl ekler; diğerleri envantere ürün girer.
- **Yem değirmeni** (batı, silolu): 0,25 t tahıl → 1 yem 🧺.
- **Fırın** (batı, bacası tüten): 0,25 t tahıl → 1 ekmek 🍞.
- **Tavuk kümesi**: yemle besle → 20 sn'de yumurta 🥚.
- **İnek ahırı**: yemle besle → 40 sn'de süt 🥛.
- **Koyun ağılı** (doğu): yemle besle → 60 sn'de yün 🧶.
- **Siparişler**: Soldaki "Çiftlik" kartından ürünleri teslim et, normal satışın 1,3 katını kazan.
- **Seviye/XP**: Ekim, hasat, üretim ve siparişler XP verir; seviye atlayınca bonus coin.

Kısayol: **[E]** yakınındaki bina/yatak/hayvanla etkileşim. Binalar ve yataklar
araçlarla çarpışır (içinden geçilmez). Minimap'te çiftlik binaları renkli noktalarla işaretli.
- 🐖 **Domuz ağılı** (doğu): yemle besle → 50 sn'de bacon 🥓. Ayrıca büyük ahır, su kuyusu,
  köpek, ayçiçeği tarlası, bina etiketleri ve hazır ürün (!) indikatörleri eklendi.
  Çiftlik mesh'leri artık gölge düşürüyor; kamera gerçek izometrik ortografik.

## Araç modeli kuralı

Modellerde SADECE gerçek araçta var olan parçalar/özellikler uygulanır.
Bir parça o modelde yoksa (veya opsiyon değilse) madde tamamen ATLANIR,
yerine uydurma parça konmaz. Her parça gerçek fotoğraf/spek ile doğrulanır.
