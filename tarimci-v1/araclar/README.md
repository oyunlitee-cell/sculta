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
