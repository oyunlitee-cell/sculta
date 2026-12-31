# Araçlar (5 model)

Araç GLB'lerini buraya at. Eklenirken her biri ölçülüp tüm fonksiyonlarıyla oyuna bağlanacak:

- Gerçek metre ölçüsü (boy/en/yükseklik, tekerlek yarıçapı, aks mesafesi, dingil açıklığı)
- Sürüş + dönen tekerlekler + direksiyon kırılması (ön tekerlekler ayrı merkezden dönecek)
- Alet bağlantıları çalışır olacak (pulluk/mibzer/kasa/kültivatör/tabla vb. kendi genişliğinde)
- Farlar (L tuşu) ve dönen parçalar çalışır olacak
- Dosya başına optimize hedefi: < 1 MB (en fazla 5 MB)

## Kurallar

- Format: tek dosya `.glb` (doku içinde gömülü)
- Ölçek: 1 birim = 1 metre; zemin y=0, merkez taban ortasında
- Dönen parçalar (tekerlek, tabla, silindir vb.) ayrı düğüm/mesh olmalı
- İsim: küçük harf + tire (örn. `traktor-1.glb`, `kamyon.glb`, `romork.glb`)

## Ekli modeller (AGRONOVA, Tab ile geçiş)

Ölçülen değerlerle oyuna bağlı (boy×yükseklik×en, iş genişliği, dingil mesafesi):

- `bicerdover-tahil.glb` — 12,06×4,48×9,34 m, tabla 9 m, dingiller 3,8 m
- `bicerdover-misir.glb` — 11,91×4,48×6,34 m, tabla 6 m, dingiller 3,8 m
- `silaj.glb` — 9,34×5,49×7,72 m, tabla 7,5 m, dingiller 3,1 m
- `pamuk.glb` — 10,13×5,16×4,82 m, toplama 4,6 m, dingiller 4,3 m
- `balya.glb` — 5,26×2,88×3,03 m, toplayıcı 1,6 m (ardaki anızı toplar)

Dönen parçalar kaynaktaki ölçülen hızlarla (rps) dönüyor; tekerlekler yarıçapından yuvarlanıyor, arka tekerlekler direksiyonda kırılıyor. Q tabla indir/kaldır, E iş sistemi, F boru/baca/arka kapak, G boşalt, L farlar.

Oyunda ilk biçerdöverin boyu (5,94 m) esas alınarak 0,4925 ölçeğiyle görünürler (iş genişlikleri de aynı oranda: 4,43 / 2,96 / 3,70 / 2,27 / 0,79 m).
