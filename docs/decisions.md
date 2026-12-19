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

## Uygulama departmanı (2026-12-18)
19. İkinci departman: Uygulama. Otomatik değil; kullanıcı fikir verince `uygulama-yap` çalışır.
20. Minimum ekip, beş rol (her biri bir skill): pazar araştırması, mimari, UI/UX tasarım, geliştirme, test ve güvenlik. Mağaza/yayın işleri ilk aşamada geliştiricide.
21. Onay noktaları: MVP kapsamı, mimari kararları, tasarım taslakları ve push/yayın öncesi.
22. Her uygulama holding dışında, kendi deposunda (2026-12-19 itibarıyla `~/project/urunler/uygulamalar/<ad>/`, bkz. 25). Holding yalnızca skill'leri ve `departmanlar/uygulama/projeler.md` takip tablosunu tutar.

## Yeniden düzenleme (2026-12-19, kullanıcı onayıyla)
23. Her departmanın klasörü `departmanlar/<ad>/` (README, takip dosyaları, çalışma klasörleri). `workspace/` kaldırıldı: boş `output/` silindi, `inbox/` → `departmanlar/reels/muzik/`, videolar → `departmanlar/reels/videolar/`.
24. Skill'ler `skills/` altında tek düz liste kalır (Claude yalnızca tek seviyeyi bulur); departman adın önekiyle belirtilir: `reels-`, `uygulama-`, `web-`. Ortak kod `modules/` → `ortak/`.
25. Ürünler `~/project/urunler/<tür>/<ad>/` altında (`uygulamalar/`, `web-siteleri/`), her biri kendi deposunda. `CLAUDE.md` sınır istisnası buna göre güncellendi.
26. `short-uret` v1 emekli: `arsiv/short-uret-v1`. Günlük hattın kullandığı `short-uret-v2`, `reels-short-uret` adını aldı (yeni video klasörleri yine `-v2` ekiyle adlanabilir).

## Kitle araştırması (2026-12-19, kullanıcı onayıyla)
27. `reels-kitle-arastirma`: web'de kitleyi, benzer içerikleri, özel günleri ve hashtag/etiketleri araştırıp `departmanlar/reels/kitle.md` (konu havuzu + hashtag rehberi) yazar. Ayrı zamanlayıcı yok: `reels-gunluk`, rapor 7 günden eskiyse önce bunu çalıştırır.
28. Günlük hat konu adaylarını önce bu havuzdan alır; açıklamaya rehberden `#Shorts` dahil 3-5 ilgili hashtag ekler. Popüler ama ilgisiz hashtag kullanılmaz.

## Token tasarrufu (2026-12-19, kullanıcı isteğiyle)
29. Token kuralları `CLAUDE.md` "Token tasarrufu" bölümünde. Günlük hat (`scripts/gunluk.sh`) Opus yerine `--model sonnet` ile çalışır; video kalitesi düşerse kullanıcıya sorularak geri alınır.

## Onay modeli
- Rutin onay: yayın öncesi final video.
- Her zaman sorulacaklar: harcama, kurulum/silme, hesap/anahtar, yayın.

## Bütçe
- Toplam tavan 2.000 TL; 1.000 TL Claude'a gidiyor; ek harcama tavanı 1.000 TL.
