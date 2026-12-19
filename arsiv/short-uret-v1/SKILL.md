---
name: short-uret
description: Seçilmiş bir hikâye fikrinden 30 saniyelik dilsiz çizgi film Short'u (MP4) üretir. Hikâye fikri seçildikten sonra kullan.
---

# Short Üret

`departmanlar/reels/fikirler.md` içinden seçilmiş fikri alıp dikey, dilsiz, 30 saniyelik bir MP4'e çevirir.

## Girdi
- Fikir numarası veya adı. Verilmediyse sor, tahmin etme.
- Fikir `fikirler.md` içinde yoksa dur ve sor.

## Çalışma klasörü
Her video için `departmanlar/reels/videolar/<kisa-ad>/` aç. Tüm ara ve son dosyalar buraya gider.
Proje klasörünün dışına hiçbir şey yazma.

## Aşamalar
Ara aşamalarda kullanıcıya sormadan ilerle. Sadece "Dur ve sor" maddelerinde dur.

1. **Sahne planı:** `sahne.md` yaz. Her sahne için süre (toplam 30 sn, en fazla ±2), çizilecek şekiller, hareket, ekran yazısı ve yazının çıkış zamanı. Fikirdeki hook ve ters köşeyi koru.
2. **Çizim:** Python ve Pillow ile `.venv/bin/python` kullan. 1080x1920, 30 fps. Kareleri diske PNG olarak yazma; ffmpeg'e `rawvideo` olarak pipe et. Basit şekiller, düz renkler, az karakter.
3. **Ses:** Müzik ve efektleri kodla üret (Python `wave` ve `math`, ya da ffmpeg `lavfi`). Telifli müzik indirme, internetten dosya çekme.
4. **Önizleme:** Her sahneden bir kare alıp `onizleme.png` yap. Resmi kendin incele: yazı taşıyor mu, Türkçe karakterler (ç ğ ı ö ş ü İ) görünüyor mu, karakterler tanınıyor mu, hook ilk 3 saniyede var mı. Sorun varsa düzelt, tekrar kontrol et.
5. **Video:** `video.mp4` üret: H.264, `-preset veryfast`, `yuv420p`, AAC ses, 30 fps. `ffprobe` ile süre ve çözünürlüğü doğrula.
6. **Kayıt:** `logs/reels.log` dosyasına tek satır ekle: tarih, video adı, süre. Harcama olmadığını yaz.
7. **Teslim:** Kullanıcıya yalnızca dosya yolunu ve en fazla 3 cümlelik özet ver. Yayın kararı kullanıcıdadır.

## Dur ve sor
- Yeni paket veya araç kurulması gerekiyorsa.
- Uygun bir yazı tipi (font) bulunamazsa. Yazı tipi aramak için `fc-list` kullan, kurma.
- Ücretli bir servis veya internet gerekiyorsa.

## Kurallar
- Ücretli araç, API veya hesap kullanma.
- Var olan karakter, marka, film veya ünlü kullanma.
- Doğrulanmamış kesin sayı veya iddiayı ekrana yazma. Fikirdeki "Not" satırlarına uy.
- `Rivayet` etiketli fikirlerde ekranda "rivayete göre" ibaresi küçük yazıyla yer alsın.
- Yeni paket kurma, `.env` okuma, proje dışına çıkma.
