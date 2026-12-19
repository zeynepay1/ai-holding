---
name: reels-short-uret
description: Tiny History Tales video üreticisi (eski adı short-uret-v2). Seçilmiş hikâye fikrinden daha akıcı animasyon ve gerçek müzikle 30 saniyelik dilsiz çizgi film Short'u üretir. Günlük hat bunu kullanır.
---

# Reels: Short Üret

`arsiv/short-uret-v1` emekli ilk sürümdür; ona ve onun çıktılarına dokunma.
Her video ayrı bir klasöre yazılır.

## Girdi
- Fikir numarası veya adı (`departmanlar/reels/fikirler.md` içinden). Verilmediyse sor.
- İsteğe bağlı müzik: `departmanlar/reels/muzik/` içindeki ses dosyası (mp3, wav, m4a). Yoksa kodla basit müzik üret ve bunu kullanıcıya söyle.

## Çıktı klasörü
`departmanlar/reels/videolar/<kisa-ad>-v2/`. v1 klasörüne yazma.

## v1'den farklar

### 1. Animasyon
- Hareketi doğrusal değil, yumuşatarak (easing) yap: hızlanıp yavaşlama, ufak geri tepme, sıkışıp açılma (squash and stretch).
- Karakterleri tek parça değil, katmanlı çiz: gövde, kafa, uzuvlar ayrı hareket etsin. Kontur ve basit gölge ekle.
- Arka planı katmanlara ayır; kamera hareket ederken katmanlar farklı hızda kaysın (parallax).
- Önemli anlarda hafif kamera sarsıntısı veya yakınlaşma kullan.
- Renkleri tek bir palet sözlüğünde tanımla ve her yerde onu kullan.
- Sahneler arası geçiş: iki yoğun sahneyi üst üste bindirme (crossfade) YAPMA. Hayalet görüntü oluşturur. Sert kesme, kısa kaydırma (wipe) veya tek renge kısa geçiş (fade through color) kullan.
- Karakter tutarlılığı: sahne planında kaç karakter yazıyorsa her karede o kadar olsun. Sayı, kıyafet ve renk sahneler arasında değişmesin. Plan değişmedikçe hook'taki sayı sonraki sahnelerle aynı kalsın.
- Nesneler karakterlerin yüzünün veya gövdesinin üstüne binmesin. Her nesne için çizim sırasını (katman sırasını) sahne planında belirle: arka plan, uzak nesneler, karakterler, ön plan, yazı.

### 2. Ses
- Sert, saf sinüs tonlar kullanma. Efektleri yumuşatılmış zarf (attack/decay) ve alçak geçiren filtreyle üret.
- Efektler çizgi film tarzı olsun: pop, zıplama, swoosh, hafif "boing". Gerçekçi silah, patlama veya şiddet sesi yok.
- Müzik varsa: sesini düşük tut, sahne efektlerinin altında kalsın. Başta ve sonda 1 saniye fade uygula, 30 saniyeye kes.
- Son karışımı `loudnorm` ile normalleştir. Hedef: I=-16.

### 3. Çocuk dostu içerik
- İçerik çocuklar tarafından izlenebilir. Kan, gerçekçi şiddet veya korkutucu görüntü yok.
- Tarihî olaylardaki çatışmayı mizahi ve soyut anlat (ör. silah yerine dürbün, çatışma yerine kovalamaca).

## Aşamalar
Ara aşamalarda sormadan ilerle. Sadece "Dur ve sor" maddelerinde dur.

1. **Sahne planı** (`sahne.md`): v1'deki gibi, ek olarak her sahne için kamera hareketi ve ses efekti notu ekle.
2. **Çizim:** `.venv/bin/python` ve Pillow. 1080x1920, 30 fps. Kareleri PNG yazma, ffmpeg'e `rawvideo` olarak pipe et.
3. **Ses:** Yukarıdaki kurallara göre üret ve karıştır.
4. **Önizleme:** Her sahneden en az 2 kare (başlangıç ve orta) al. Ayrıca her sahne sınırının ±0,5 saniye çevresinden (geçiş anı) kare al. `onizleme.png` yap ve kendin incele: yazı taşması, Türkçe karakterler, karakter tanınırlığı, katmanların düzgün durması, hook'un ilk 3 saniyede olması. Geçiş karelerinde hayalet görüntü, üst üste binme, yüz üstünde nesne ve karakter sayısı tutarsızlığı ara. Bulursan düzelt ve yeniden kontrol et.
5. **Ses kontrolü:** `ffmpeg -i video.mp4 -af volumedetect -f null -` çalıştır. En yüksek ses (max_volume) -1 dB'den yüksek olmasın. Ortalama (mean_volume) -30 dB'den düşük olmasın. Değilse düzelt.
6. **Video:** `video.mp4`: H.264, `-preset veryfast`, `yuv420p`, AAC, 30 fps. `ffprobe` ile süre ve çözünürlüğü doğrula.
7. **Kayıt:** `logs/reels.log` dosyasına tek satır ekle: tarih, video adı, "v2", süre, "müzik: var/yok". Harcama: 0.
8. **Teslim:** Dosya yolunu ve en fazla 3 cümlelik özet ver. v1'e göre ne değiştiğini tek cümleyle yaz.

## Dur ve sor
- Yeni paket veya araç kurulması gerekiyorsa.
- Uygun yazı tipi bulunamazsa (`fc-list` ile ara, kurma).
- Ücretli servis veya internet gerekiyorsa.
- Müzik dosyasının lisansından emin değilsen (kullanıcıya sor, kendi başına karar verme).

## Kurallar
- Ücretli araç, API veya hesap kullanma.
- Var olan karakter, marka, film veya ünlü kullanma.
- Doğrulanmamış kesin sayı veya iddiayı ekrana yazma. Fikirdeki "Not" satırlarına uy.
- `Rivayet` etiketli fikirlerde ekranda "rivayete göre" ibaresi küçük yazıyla yer alsın.
- Müziği internetten kendin indirme. Sadece kullanıcının `departmanlar/reels/muzik/` içine koyduğunu kullan.
- Proje klasörünün dışına yazma, `.env` okuma, sudo kullanma.
