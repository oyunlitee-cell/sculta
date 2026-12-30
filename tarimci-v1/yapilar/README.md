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

## Oyuna eklenen 17 yapı (animasyonlu, optimize GLB, toplam 4,5 MB)

- `tas-firin.glb` — Taş Fırın (145 KB, 13 mesh, animasyonlu)
- `ciftlik-ocagi.glb` — Çiftlik Ocağı (132 KB, 17 mesh, animasyonlu)
- `recel-kazani.glb` — Reçel Kazanı (129 KB, 25 mesh, animasyonlu)
- `mangal.glb` — Mangal (272 KB, 55 mesh, animasyonlu)
- `balkabagi-firini.glb` — Balkabağı Turta Fırını (368 KB, 52 mesh, animasyonlu)
- `cay-ocagi.glb` — Semaverli Çay Ocağı (218 KB, 44 mesh, animasyonlu)
- `misir-arabasi.glb` — Mısır Patlatma Arabası (531 KB, 56 mesh, animasyonlu)
- `koy-tandiri.glb` — Köy Tandırı (303 KB, 92 mesh, animasyonlu)
- `dondurma-yayigi.glb` — Dondurma Yayığı (277 KB, 48 mesh, animasyonlu)
- `findik-kavurucu.glb` — Fındık Kavurucu (279 KB, 21 mesh, animasyonlu)
- `tutsu-kulubesi.glb` — Tütsü Kulübesi (300 KB, 18 mesh, animasyonlu)
- `mum-carki.glb` — Mum Çarkı (218 KB, 34 mesh, animasyonlu)
- `lavanta-imbigi.glb` — Lavanta İmbiği (237 KB, 19 mesh, animasyonlu)
- `manti-kulesi.glb` — Buharlı Mantı Kulesi (257 KB, 23 mesh, animasyonlu)
- `cikolata-selalesi.glb` — Çikolata Şelalesi (261 KB, 25 mesh, animasyonlu)
- `seker-carki.glb` — Şeker Çekme Çarkı (210 KB, 30 mesh, animasyonlu)
- `petek-presi.glb` — Petek Gofret Presi (232 KB, 19 mesh, animasyonlu)

Döngüler: fırın1/3/4 = 2 sn, fırın2 = 7,14 sn (gerçek zamanlı). Bina gövdesi sallanmaz, sadece çalışan parçalar oynar; hız orijinalin %65'i.
