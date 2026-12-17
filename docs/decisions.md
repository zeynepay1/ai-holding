# Karar Kaydı

## Kapsam ve içerik
1. Pilot: AI Reels, kod tabanlı çizgi film Short'ları; özgün hikâyeler, her fikre "belgelenmiş / rivayet" etiketi.
2. Anlatım: dilsiz (ekran yazısı + müzik). Sesli anlatıcı sonra opsiyonel modül.
3. Platform: önce YouTube Shorts; aynı MP4 sonra Reels'e de gidebilir.
4. Pilot hedefi: gelir değil; üretim hattı kurmak ve ilk 20-30 videoyla veri toplamak.

## Teknik
5. Render: WSL'de CPU ile (RTX 3060 gerekmez). Claude yalnızca planlama ve kod için.
6. Bulut görsel/video üretimi: pilotta yok; ileride bütçe sayacıyla opsiyonel modül.
7. OpenMontage ve üçüncü taraf skill'ler kurulmaz, yalnızca referans.
8. Ertelenen: gelir şartları ve toplu içerik politikasının resmî kaynaktan doğrulanması (otomatik yayından önce).

## Altyapı
9. Ana ajan aracı: Claude Code; Codex ve Ollama sonra eklenebilir.
10. İzolasyon: ayrı klasör, sınırlı izin; Docker şimdilik yok.
11. Bütçe koruması: harcamayı kaydeden ve limitte duran basit sayaç.

## Kanal (2026-12-17)
12. İlk YouTube kanalı: ayrı, deneme amaçlı çocuk kanalı. Her gün farklı bir tarih olayını anlatan bir video.
13. Videolar YouTube'da "çocuklara özel" (made for kids) işaretlenir. Gelir önceliği yok.
14. Çocuklara yönelik olmayan normal videolar için ileride ayrı bir kanal açılır.
15. Günlük hat: her sabah 09:00'da yeni bir tarih olayı seçilir, doğrulanır, video üretilir ve gizli yüklenip 17:00'de (TR) yayına açılacak şekilde zamanlanır. Kullanıcı 17:00'ye kadar Studio'dan iptal edebilir.
16. Konular: her gün yeni, doğrulanmış bir tarih olayı (`Belgelenmiş` veya `Rivayet`). Bu kanalda `Kurgu` fikir kullanılmaz.
17. Zamanlayıcı: Windows Görev Zamanlayıcı'da "TinyHistoryTales-Gunluk" görevi, her gün 09:00'da `scripts/gunluk.sh` çalıştırır (WSL boşta kapandığı için cron kullanılmadı). Bilgisayar ve oturum açık olmalı. Sistem ayarı yasağına kullanıcı onayıyla istisna.
18. Bildirim: Telegram botu. Günlük hat bitince sonuç (link veya hata), ayrıca her gün 15:00'te "TinyHistoryTales-Hatirlatma" görevi o günün videosunu hatırlatır. Anahtar `config/telegram/` (git dışı).

## Onay modeli
- Rutin onay: yayın öncesi final video.
- Her zaman sorulacaklar: harcama, kurulum/silme, hesap/anahtar, yayın.

## Bütçe
- Toplam tavan 2.000 TL; 1.000 TL Claude'a gidiyor; ek harcama tavanı 1.000 TL.
