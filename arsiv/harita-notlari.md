# Arşiv — Harita Önizleme ve Harita V1 notları

Bu iki klasör kaldırıldı. Tam dosyaları bu commit'in öncesinde GitHub'da durur:
geri getirmek için `git checkout 66e60be -- harita-onizleme harita-v1`.

## harita-onizleme/index.html (son hâli: 66e60be / fadb308)
- Alan: 4.000 m² tam kare (63,25×63,25 m), dokulu çimen (`makeGrassTexture`, eski oyunun dokusu/deseni).
- Kamera: karenin kenarına dönük izometrik, baklava görünümü yok; sayısal fit, alt kenar ekran tabanında.
- Sistemler: pulluk boyama (tuval), ×1–×5 genişlik, buğday (30 sn olgunlaşma), anız, toprak parçacıkları, ek/biç/temizle.

## harita-v1/index.html (son hâli: 66e60be; ilk sürüm 52b7737, isim değişikliği 59189ed)
- Sıfırdan yazılmış deneme haritası: 250 m² tam kare (15,81×15,81 m), eski çimen dokusu.
- Aynı kamera/fit ve aynı sistemler (pulluk, ekim, hasat, anız, parçacıklar); dört köşede sürme+ekim+hasat test edildi.

## Korunan bilgiler
- Çimen dokusu üretimi: taban `#63c53e`, tonlar `#5ab836/#6fd44b/#57b233/#6cc243`, 140 yumuşak leke + 9000 ot çizgisi; karo tekrarı `round(SIDE/2.635)`.
- Pulluk boyama: genişlik 1,05 m × çarpan; adım 0,1 m; yön yumuşatma (çizgi kayması yok); dolgu renkleri `#8a5a2e/#85592c/#916231/#7d5228`.
- Buğday: 30 sn olgunlaşma, hücre başına tek bitki (0,25 m), biçilince anız; pulluk anızı temizler.
