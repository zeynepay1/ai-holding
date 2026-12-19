---
name: uygulama-gelistir
description: Uygulama departmanı, 4. rol (Geliştirici). Mimari ve tasarım belgelerine göre uygulamayı kendi Git deposunda, küçük ve test edilebilir adımlarla yazar.
---

# Geliştirme

## Girdi
`docs/02-mimari.md` ve `docs/03-tasarim.md`. Bunlar yoksa başlama, yöneticiye bildir.

## Yer
- Her uygulama ayrı bir depo: `~/project/urunler/uygulamalar/<ad>/` (`git init`, varsayılan dal `main`).
- AI Holding klasörünün içine uygulama kodu yazma.

## Yap
1. **İskelet:** Mimarideki klasör yapısını ve paketleri kur. `README.md`: ne işe yarar, nasıl çalıştırılır.
2. **Özellik özellik ilerle:** MVP listesindeki her özellik için: kodu yaz → çalıştır → test yaz → commit (`feat: ...`). Bir özellik bitmeden diğerine geçme.
3. **Gizli bilgiler:** Anahtarlar `.env` veya platformun gizli ayar dosyasında; `.gitignore`'a ekle, asla commit etme. `.env.example` yaz.
4. **Çalıştırma:** Uygulamayı gerçekten çalıştır (web ise tarayıcıda aç, mobil ise emülatörde veya web hedefinde) ve ekran görüntüsüyle tasarıma uyduğunu kontrol et.
5. **Kayıt:** `docs/04-gelistirme.md`: biten özellikler, bilinen eksikler, çalıştırma komutları.

## Dur ve sor
- Proje klasörü dışına araç veya SDK kurulması gerekiyorsa (Flutter, Android SDK, Node paketleri global olarak vb.).
- Ücretli servis, yeni hesap, API anahtarı veya mağaza hesabı gerekiyorsa.
- Mimari veya tasarımdan sapmak gerekiyorsa (nedenini yaz, onay al).

## Kurallar
- Kod basit ve okunur olsun; MVP'de olmayan özellik ekleme.
- Bağımlılık eklerken en az kullanılanı seç, sürümünü sabitle.
- Push ve yayın (mağaza, hosting) yalnızca kullanıcı onayıyla.
