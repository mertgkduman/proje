---
phase: 06-guncellenebilir-veri-tabani-ve-paylasilabilir-rapor
verified: 2026-11-29
status: passed
score: 4/4
verified_against: 11095f18
release_id: 5bd44f3a4c484b3ca8cf63d0d47b19eb
---

# Faz 6 doğrulaması

| Gereksinim | Kanıt |
|---|---|
| RAP-01 | Canlı raporda 11 sekme, 4.948 karşılaştırma bağlantısı ve gerekçeli eksikler. Yeni Yol bulgusundan açılan özgün AYM PDF’si arşiv baytlarıyla eşleşti. |
| RAP-03 | Chromium’da 360 ve 1.365 pikselde ok tuşuyla sekme, Enter ile düzeltme geçmişi ve eski bulguya doğrudan bağlantı çalıştı. Siyah alıntı, koyu mavi özet ve tekil kimlikler korundu. |
| VER-02 | Mevcut belge ve sürüm komutları iki belge sürümüyle sınandı. Gerçek Yeni Yol düzeltmesi komutla eklendi ve tekrar uygulamada tek kayıt kaldı. Önceki kayıt, kaynaklar, tarih ve gerekçe SQL ve HTML’de görüldü. |
| VER-03 | Faz 5 tabanıyla karşılaştırmada yalnız bir bulgu, dört kanıt bağı, bir inceleme ve bir revizyon eklendi. Faz 4 tabanından v1.0 arşivi geri yüklendi ve HTML SQLite’tan birebir üretildi. |

15 hedefli test, SQLite bütünlüğü, dış anahtarlar ve üç çıktı özeti doğrulandı. [Makine okunur makbuz](06-01-checks/final-release.json)

Standart `publish --refresh` komutu yalıtılmış çalışma kopyasında yayımdan önce 56 önceki sürümü ve v1.0 çıktısını denetledi. Komut başarıyla sonlandı, güncel sürüm işaretçisi v1.0’a geçti ve yazma kilidi kaldırıldı. Geri yüklenen HTML’de aynı klavye ve PDF kontrolleri yerel sunucudan tekrarlandı.
