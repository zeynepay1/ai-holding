# AI Holding: Çalışma Kuralları

Bu dosya, projede çalışan tüm ajan/araçlar (Claude Code, Codex vb.) için ortak kuraldır.

## Yapı
- Her departmanın açıklaması, takip dosyaları ve çalışma klasörleri `departmanlar/<ad>/` altında. Önce oradaki `README.md`'yi oku.
- Skill'ler `skills/` altında tek düz liste. Ad departman önekiyle başlar: `reels-`, `uygulama-`, `web-`.
- Ortak kod `ortak/` altında (`youtube`, `bildirim`). Emekli sürümler `arsiv/` altında.
- Harita: `README.md`.

## Departmanlar
- **Reels:** Tiny History Tales günlük Shorts hattı. Giriş noktası `reels-gunluk`. Diğerleri: `reels-kitle-arastirma`, `reels-hikaye-fikri`, `reels-short-uret`, `reels-youtube-yukle`.
- **Uygulama:** kullanıcı fikir verince uygulama yapar. Giriş noktası `uygulama-yap`. Roller: `uygulama-arastirma`, `uygulama-mimari`, `uygulama-tasarim`, `uygulama-gelistir`, `uygulama-test`.
- **Web:** kuruluyor.

## Sınırlar
- Yalnızca bu klasörün içinde çalış. Üst dizinlere ve diğer projelere dokunma.
- Tek istisna: departmanların ürettiği ürünler `~/project/urunler/<tür>/<ad>/` altında, her biri kendi Git deposunda durur (uygulamalar: `urunler/uygulamalar/`, web siteleri: `urunler/web-siteleri/`). Oradaki başka klasörlere dokunma.
- Sistem ayarlarını (WSL, kabuk, global paketler) değiştirme.

## Onay gerektirenler (her zaman sor)
1. Harcama (bütçe limitine yaklaşınca veya yeni ücretli servis için)
2. Kurulum ve silme (bu klasör dışında veya geri alınamayan)
3. API anahtarı / hesap erişimi
4. Yayın

## Rutin onay noktası
Yayın öncesi final video. Ara aşamalar sormadan ilerler.
İstisna (2026-12-17, kullanıcı onayıyla): Tiny History Tales günlük hattı (`skills/reels-gunluk`) videoyu gizli + zamanlı (17:00) yükler. Kullanıcı o saate kadar Studio'dan durdurabilir; durdurmazsa yayın onaylanmış sayılır. Bu istisna yalnızca o hat için geçerlidir; hemen herkese açık yükleme hâlâ onay ister.

## Bütçe
`config/budget.json` içindeki limiti aşma. Her ücretli işlemi `logs/` altına kaydet.

## Token tasarrufu
- Cevaplar kısa ve sade olsun; aynı şeyi tekrar özetleme.
- Gereksiz dosya okuma: önce `README.md` ve ilgili departman `README.md`'si, sonra yalnızca gereken dosya (büyük dosyada yalnızca ilgili kısım).
- Aynı aramayı, aynı komutu veya aynı web sayfasını tekrar çalıştırma; sonucu bir kez al, kullan.
- Ekran görüntüsü yerine sayfa metni oku; görsel yalnızca gerçekten gerektiğinde.
- Alt ajan (subagent) ve paralel oturum yalnızca kullanıcı isterse.
- Rutin, gözetimsiz işler daha ucuz modelle çalışır (günlük hat: `--model sonnet`). Kalite düşerse kullanıcıya sorulup değiştirilir.
- Uzun sohbetler ara ara özetlenip yeni oturuma geçilir.

## Çalışma tarzı
- Skill-first: işi önce skill olarak tanımla. Ayrı ajan yalnızca gerekçeyle önerilir.
- Gereksiz teknoloji ekleme. Küçük ve minimal ilerle.
- Kararlar `docs/decisions.md` içinde kayıtlıdır; onaysız değiştirme.
- `skills/reels-short-uret` günlük hattın kullandığı sürümdür; büyük değişiklikten önce onay al ve bir deneme videosuyla dene. `arsiv/` altındakiler değiştirilmez.
