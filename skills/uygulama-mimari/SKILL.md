---
name: uygulama-mimari
description: Uygulama departmanı, 2. rol (Mimari). Araştırma ve MVP kapsamına göre platform, kullanıcı girişi, veritabanı, backend ve barındırma gibi altyapı kararlarını gerekçeleriyle verir.
---

# Mimari

## Girdi
`~/project/urunler/uygulamalar/<ad>/docs/01-arastirma.md` (özellikle MVP kapsamı).

## Karar verilecek konular
Her konu için seçenekleri, seçimi ve tek cümlelik gerekçeyi yaz.

| Konu | Seçenekler (örnek) |
|---|---|
| Platform | Web (tarayıcı), Flutter (Android + iOS + web), yalnızca Android, masaüstü |
| Kullanıcı girişi | Yok · tek kullanıcı (yerel) · çok kullanıcı (e-posta/Google) · roller (ör. öğretmen/öğrenci) |
| Veri | Yok · cihazda (SQLite / dosya) · bulut (Firebase, Supabase) · kendi sunucumuz |
| Backend | Yok · hazır servis (BaaS) · kendi API'miz |
| Eşitleme / çevrimdışı | Gerekli mi? |
| Bildirim, ödeme, harita, kamera vb. | Sadece MVP'de gerekiyorsa |
| Barındırma ve dağıtım | GitHub Pages, Firebase Hosting, Play Store, yalnızca APK |
| Maliyet | Ücretsiz katman yeterli mi? Aylık tahmini maliyet |

## İlkeler
- En basit çalışan seçim kazanır: MVP'nin gerektirmediği altyapıyı ekleme. Giriş gerekmiyorsa ekleme; veri tek cihazdaysa bulut kurma.
- Kullanıcının bildiği araçları tercih et (Python, web temelleri). Yeni araç gerekiyorsa söyle.
- Ücretli servis, yeni hesap veya API anahtarı gerektiren her seçimi "ONAY GEREKİR" diye işaretle.
- Kişisel veri tutuluyorsa nerede saklanacağını ve nasıl korunacağını yaz.

## Çıktı
`~/project/urunler/uygulamalar/<ad>/docs/02-mimari.md`:
1. Karar tablosu (konu, seçim, gerekçe).
2. Klasör yapısı ve kullanılacak paketler (sürümleriyle).
3. Veri modeli: tablolar/koleksiyonlar ve alanlar.
4. Kurulması gereken araçlar ve "ONAY GEREKİR" listesi.
