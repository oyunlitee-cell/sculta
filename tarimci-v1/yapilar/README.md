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

## Oyuna eklenen 17 yapı (animasyonlu, optimize GLB, toplam 4,4 MB)

- `tas-firin.glb` — Taş Fırın (147 KB, 13 mesh, animasyonlu)
- `ciftlik-ocagi.glb` — Çiftlik Ocağı (133 KB, 17 mesh, animasyonlu)
- `recel-kazani.glb` — Reçel Kazanı (131 KB, 25 mesh, animasyonlu)
- `mangal.glb` — Mangal (273 KB, 55 mesh, animasyonlu)
- `balkabagi-firini.glb` — Balkabağı Turta Fırını (340 KB, 52 mesh, animasyonlu)
- `cay-ocagi.glb` — Semaverli Çay Ocağı (193 KB, 44 mesh, animasyonlu)
- `misir-arabasi.glb` — Mısır Patlatma Arabası (451 KB, 56 mesh, animasyonlu)
- `koy-tandiri.glb` — Köy Tandırı (244 KB, 92 mesh, animasyonlu)
- `dondurma-yayigi.glb` — Dondurma Yayığı (255 KB, 48 mesh, animasyonlu)
- `findik-kavurucu.glb` — Fındık Kavurucu (302 KB, 27 mesh, animasyonlu)
- `tutsu-kulubesi.glb` — Tütsü Kulübesi (323 KB, 24 mesh, animasyonlu)
- `mum-carki.glb` — Mum Çarkı (241 KB, 40 mesh, animasyonlu)
- `lavanta-imbigi.glb` — Lavanta İmbiği (260 KB, 25 mesh, animasyonlu)
- `manti-kulesi.glb` — Buharlı Mantı Kulesi (269 KB, 27 mesh, animasyonlu)
- `cikolata-selalesi.glb` — Çikolata Şelalesi (268 KB, 29 mesh, animasyonlu)
- `seker-carki.glb` — Şeker Çekme Çarkı (218 KB, 35 mesh, animasyonlu)
- `petek-presi.glb` — Petek Gofret Presi (249 KB, 24 mesh, animasyonlu)

Animasyon: 2 sn döngülü 'çalışıyor' klibi — alev titremesi, yükselen duman ve hareketli parçalar oyunda oynatılır.
