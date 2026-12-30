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
