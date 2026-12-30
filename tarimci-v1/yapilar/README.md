# Yapılar (fırın vb.)

18 yapıyı buraya `.glb` olarak at. Eklenirken optimize edilecek:

- Gereksiz düğüm/malzeme temizliği (prune + dedupe)
- Geometrik sıkıştırma (meshopt), doku boyutlandırma
- Hedef: dosya başına mümkün olduğunca küçük boyut (tercihen < 1 MB, en fazla 5 MB)
- Oyun bu yapıları ihtiyaç anında yükler; hepsi aynı anda bellekte tutulmaz
- Yerleşim garajdaki gibi: karo merkezine oturma, 4 açı, yeşil/kırmızı ayak izi, çakışma kontrolü

## Kurallar

- Format: tek dosya `.glb` (doku içinde gömülü)
- Ölçek: 1 birim = 1 metre
- Zemin: taban y=0'da, merkez karenin ortasında
- İsim: küçük harf + tire (örn. `firin.glb`, `depo.glb`, `ev.glb`)

## Oyuna eklenen 17 yapı (optimize GLB, toplam 4,6 MB)

- `tas-firin.glb` — Taş Fırın (140 KB, 8 mesh)
- `ciftlik-ocagi.glb` — Çiftlik Ocağı (132 KB, 8 mesh)
- `recel-kazani.glb` — Reçel Kazanı (136 KB, 3 mesh)
- `mangal.glb` — Mangal (287 KB, 5 mesh)
- `balkabagi-firini.glb` — Balkabağı Turta Fırını (419 KB, 31 mesh)
- `cay-ocagi.glb` — Semaverli Çay Ocağı (353 KB, 25 mesh)
- `misir-arabasi.glb` — Mısır Patlatma Arabası (544 KB, 24 mesh)
- `koy-tandiri.glb` — Köy Tandırı (384 KB, 31 mesh)
- `dondurma-yayigi.glb` — Dondurma Yayığı (420 KB, 28 mesh)
- `findik-kavurucu.glb` — Fındık Kavurucu (220 KB, 4 mesh)
- `tutsu-kulubesi.glb` — Tütsü Kulübesi (275 KB, 4 mesh)
- `mum-carki.glb` — Mum Çarkı (172 KB, 4 mesh)
- `lavanta-imbigi.glb` — Lavanta İmbiği (189 KB, 5 mesh)
- `manti-kulesi.glb` — Buharlı Mantı Kulesi (217 KB, 4 mesh)
- `cikolata-selalesi.glb` — Çikolata Şelalesi (210 KB, 4 mesh)
- `seker-carki.glb` — Şeker Çekme Çarkı (152 KB, 4 mesh)
- `petek-presi.glb` — Petek Gofret Presi (202 KB, 5 mesh)
