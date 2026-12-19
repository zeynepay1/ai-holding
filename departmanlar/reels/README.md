# Reels departmanı: Tiny History Tales

Çocuklar için dilsiz, 30 saniyelik tarih Shorts'u. Kanal: YouTube @TinyHistoryTalesTR.

## Nasıl çalışır
- Her gün 09:00'da Windows Görev Zamanlayıcı (`TinyHistoryTales-Gunluk`) `scripts/gunluk.sh`'ı çalıştırır:
  önce istatistikleri günceller, sonra `reels-gunluk` skill'i (kitle raporu 7 günden eskiyse önce onu yeniler) konu seçer, video üretir ve gizli + 17:00 zamanlı yükler.
- 15:00'te `scripts/hatirlat.sh` Telegram'dan o günün videosunu hatırlatır. Beğenmezsen 17:00'den önce Studio'dan durdurursun.

## Skill'ler
| Skill | Görev |
|---|---|
| `reels-gunluk` | Yönetici: konu seçer, doğrular, üretir, yükler |
| `reels-kitle-arastirma` | Haftalık kitle araştırması: tutan konular, özel günler, konu havuzu, hashtag rehberi |
| `reels-hikaye-fikri` | Hikâye fikri üretir |
| `reels-short-uret` | 30 sn videoyu üretir |
| `reels-youtube-yukle` | Videoyu YouTube'a yükler (`ortak/youtube/yukle.py`) |

## Bu klasör
| Yer | İçerik |
|---|---|
| `kitle.md` | Kitle raporu: konu havuzu ve hashtag rehberi (7 günden eskiyse günlük hat yeniler) |
| `fikirler.md` | Kullanılan ve aday fikirler |
| `performans.md` | YouTube istatistikleri (her sabah otomatik yazılır) |
| `videolar/<ad>/` | Her videonun sahne planı, üretim kodu, önizleme; `video.mp4` ve `ses.wav` git dışı |
| `muzik/` | Kullanıcının verdiği müzik dosyaları (git dışı) |

Kayıtlar: `logs/gunluk.log`, `logs/gunluk/<tarih>.log`, `logs/youtube.log`.
Bakım: YouTube izni ~7 günde bir yenilenir (`reels-youtube-yukle` içindeki adımlar).
