---
name: reels-youtube-yukle
description: Bitmiş bir Short'u (departmanlar/reels/videolar/<ad>/video.mp4) YouTube'a yükler. Varsayılan gizli (private); herkese açık yayın yalnızca kullanıcı onayıyla.
---

# YouTube'a Yükle

Betik: `ortak/youtube/yukle.py`. Proje kökünden `.venv/bin/python` ile çalıştır.

## Girdi
- Video klasörü: `departmanlar/reels/videolar/<ad>/` (içinde `video.mp4` ve `sahne.md`).
- İsteğe bağlı `yukleme.json`: `{"baslik": "...", "aciklama": "...", "etiketler": ["..."]}`.
  Yoksa başlık `sahne.md`'nin ilk satırından alınır. `#Shorts` otomatik eklenir.

## Aşamalar
1. **Deneme:** `yukle.py <klasör> --dene`. Başlık, açıklama, süre ve çözünürlüğü kontrol et. Başlıkta yazım hatası veya doğrulanmamış iddia varsa `yukleme.json` yaz ve tekrar dene.
2. **Yükleme:** `yukle.py <klasör>`. Video **private** yüklenir.
3. **Kayıt:** Betik `logs/youtube.log` dosyasına satır ekler ve klasöre `yuklendi.json` yazar. Aynı video ikinci kez yüklenmez.
4. **Teslim:** Video bağlantısını ve gizlilik durumunu kullanıcıya ver.

## Dur ve sor
- Herkese açık yayın (`--gizlilik public`) ya da planlı yayın (`--planla`): CLAUDE.md'ye göre yayın onay ister. Kullanıcı açıkça onaylamadan kullanma.
- `config/youtube.json` içinde `made_for_kids` seçilmemişse: kullanıcıya sor, kendin seçme.
- `config/youtube/client_secret.json` yoksa veya yetki süresi dolduysa: kullanıcıdan kurulumu yapmasını iste (aşağıda).

## İlk kurulum (kullanıcı yapar, bir kez)
1. Google Cloud Console'da bir proje aç, "YouTube Data API v3"ü etkinleştir.
2. OAuth izin ekranını ayarla, kendi Google hesabını test kullanıcısı olarak ekle.
3. "Desktop app" türünde OAuth istemcisi oluştur, JSON'u indir ve `config/youtube/client_secret.json` olarak kaydet.
4. `.venv/bin/python ortak/youtube/yukle.py --yetkilendir` çalıştır; çıkan adresi Windows tarayıcısında açıp izin ver.

Not: Google'ın denetiminden (audit) geçmemiş API projeleriyle yüklenen videolar YouTube tarafından gizli tutulabilir. Herkese açık otomatik yayın için bu denetime başvurmak gerekebilir.

## Kurallar
- `config/youtube/` içindeki dosyaları okuma, yazdırma, paylaşma veya commit etme.
- Ücretli servis kullanma. YouTube API ücretsizdir; günlük kota sınırı vardır.
- `docs/decisions.md` madde 8: otomatik yayından önce gelir şartları ve toplu içerik politikası resmî kaynaktan doğrulanmalı.
