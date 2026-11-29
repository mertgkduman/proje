---
status: clean
reviewed: 2026-11-29
---

# Faz 6 kod incelemesi

Düzeltme işlemi tek SQLite işleminde yazılıyor. Çakışan, kanıtsız veya geleceğe tarihli girdi geri alınıyor. Yeniden aynı girdiyi çalıştırmak ikinci bir düzeltme üretmiyor.

İncelemede alıntının tam pasajla eşleşmesi kayıt aşamasına taşındı. Çevrimdışı üretim bütün kaynak denetimlerini aynı arşiv köküne yöneltiyor. Karşılaştırma ve HTML kontrollerinin dizinlenmiş sonuçları mevcut sözleşme testleriyle denetlendi.
