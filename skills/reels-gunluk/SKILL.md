---
name: reels-gunluk
description: Tiny History Tales günlük hattı. Kitle raporuna (haftalık yenilenir), performansa ve kategori dönüşümüne göre yeni bir tarih olayı seçer, doğrular, reels-short-uret ile güçlü kancalı 30 sn çocuk videosu üretir, rapordaki hashtag rehberiyle açıklama yazar ve 17:00'de (TR) yayına açılacak şekilde gizli yükler. Kullanıcıya soru sormadan, baştan sona tek seferde çalışır.
---

# Günlük Short (Tiny History Tales)

Bu skill `scripts/gunluk.sh` tarafından her sabah, kimse başında yokken çalıştırılır.
Kimseye soru sorma. Bir adım başarısız olursa yükleme yapma, hatayı kaydet ve dur.

Kanal: çocuklara özel, dilsiz, her gün farklı bir tarih olayı (`docs/decisions.md` 12-18).

## 0. Kitle raporu
- `departmanlar/reels/kitle.md` yoksa veya içindeki `Tarih:` 7 günden eskiyse önce `skills/reels-kitle-arastirma/SKILL.md` adımlarını uygula. Araştırma başarısız olursa hattı durdurma; eski rapor varsa onunla, yoksa raporsuz devam et ve bunu kayıt satırına not et.
- Raporu oku: öne çıkanlar, yaklaşan özel günler, konu havuzu, hashtag rehberi.

## 1. Ne işe yaradığını öğren
- `departmanlar/reels/performans.md` dosyasını oku (betik her sabah YouTube'dan günceller; yoksa veya 5'ten az video varsa bu adımı atla).
- Hangi kategori, başlık tarzı ve kancanın daha çok izlendiğine bak. Bugünkü seçimlerde bunu kullan, ama tek bir kalıba sıkışma.

## 2. Kategori seç
- Kategoriler `config/konular.json` içinde.
- Son 7 videoda kullanılan kategorileri `logs/gunluk.log` dosyasının 3. sütunundan bul. Onları seçme.
- Kalanlardan, `performans.md` varsa ortalaması en yüksek olanı, yoksa en uzun süredir kullanılmayanı seç.
- İstisna: kitle raporundaki bir özel gün önümüzdeki 3 gün içindeyse ve son 7 videoda kullanılmamışsa, o günün kategorisini seç.

## 3. Konu seç
- Daha önce kullanılanları öğren: `departmanlar/reels/videolar/*/sahne.md` başlıkları, `departmanlar/reels/fikirler.md` ve `logs/youtube.log`. Aynı olayı tekrar seçme.
- Adaylar önce kitle raporunun konu havuzundan gelir: seçtiğin kategoride durumu `bekliyor` olan konular (özel güne bağlı olan önce). Havuzda yetmezse `skills/reels-hikaye-fikri` kurallarıyla tamamla. Toplam 3 aday düşün, kullanıcı beklemeden en güçlüsünü seç: kancası en şaşırtıcı ve en kolay çizilebilen.
- Havuzdan seçtiysen `kitle.md` içinde o satırın durumunu `kullanıldı (<tarih>)` yap.
- Sadece gerçek tarih olayları: etiket `Belgelenmiş` veya `Rivayet`. `Kurgu` yok.
- Web aramasıyla en az iki güvenilir kaynaktan doğrula. Doğrulayamazsan başka olay seç.
- Çocuk dostu olmalı: savaş, ölüm, felaket veya şiddet merkezli olaylardan kaçın.
- Fikri `departmanlar/reels/fikirler.md` sonuna aynı biçimde ekle, kategorisi ve kaynaklarıyla.

## 4. Kanca (ilk 2 saniye)
İzleyici ilk 2 saniyede kaydırıp geçer. Sahne planındaki 1. sahne bu kurallara uysun:
- 0,0 sn'de ekranda hareket olsun. Boş açılış, yavaş giriş, logo yok.
- İlk karede şaşırtıcı bir görüntü: beklenmedik ikili (asker ve emu), dev/küçük oranı, ters giden bir an.
- Ekran yazısı en geç 0,3 sn'de çıksın, en fazla 6 kelime. Merak boşluğu açsın, cevabı vermesin. Örnek kalıplar:
  - Soru: "Neden çıkmıyorlar?"
  - Şaşırtıcı iddia: "Bir ülke kuşlara savaş açtı."
  - Ters köşe ipucu: "Kazanan… kuşlar oldu."
- Cevap ancak videonun ortasında veya sonunda gelsin. Son sahne kancaya geri dönsün (döngü hissi: sonu izleyen başa dönmek istesin).

## 5. Videoyu üret
- `skills/reels-short-uret/SKILL.md` adımlarını eksiksiz uygula (sahne planı, çizim, ses, önizleme kontrolü, ses kontrolü, video, kayıt).
- Önizlemede ayrıca kontrol et: 0,0-2,0 sn arasındaki karelerde hareket ve kanca yazısı var mı?
- O skill'deki "Dur ve sor" durumlarından biri olursa (yeni paket, yazı tipi yok, ücretli servis): yükleme yapma, hatayı kaydet ve dur.
- Önizlemeyi kendin incele. Bulduğun sorunları düzelt. Düzeltemiyorsan yükleme yapma.

## 6. Başlık ve yükleme bilgileri
Önce 3 başlık adayı yaz, sonra en iyisini seç. İyi başlık:
- Türkçe, en fazla 50 karakter (`#Shorts` betik ekler).
- Kancayla aynı merakı taşır ama ekran yazısının aynısı değildir.
- Somut ve şaşırtıcıdır: "Avustralya kuşlara savaş açtı ve kaybetti!" > "Emu Savaşı".
- Yalan ve abartı yok: videoda olmayan bir şeyi vaat etmez. Doğrulanmamış sayı yazmaz.
- Tek emoji kullanılabilir, büyük harfle bağırma yok.

Video klasörüne `yukleme.json` yaz:
```json
{"baslik": "...", "aciklama": "...", "etiketler": ["..."], "kategori": "<id>", "baslik_adaylari": ["...", "...", "..."]}
```
- `aciklama`: 2-3 cümlelik çocuk dostu özet. `Rivayet` ise "Rivayete göre" ile başlasın. Sonra "Kaynaklar:" satırında kullandığın kaynakların adlarını yaz (bağlantı yok). En son satır hashtag satırı: kitle raporunun hashtag rehberinden `#Shorts` + sabit hashtag'ler + bu kategorinin hashtag'leri, toplam 3-5 hashtag, hepsi videonun konusuyla ilgili. Rapor yoksa yalnızca `#Shorts`.
- `etiketler`: 3-6 kısa etiket: rehberdeki kategori etiketleri + bu videoya özgü 1-3 etiket (olayın/kişinin adı gibi).
- Başlıkta hashtag kullanma (`#Shorts`'u betik ekler).

## 7. Yükle
```
.venv/bin/python ortak/youtube/yukle.py departmanlar/reels/videolar/<klasör> --dene
.venv/bin/python ortak/youtube/yukle.py departmanlar/reels/videolar/<klasör> --saat 17:00
```
Video gizli yüklenir, 17:00'de (TR) kendiliğinden yayına açılır. `--gizlilik public` kullanma.

## 8. Kayıt
`logs/gunluk.log` dosyasına tek satır ekle:
`<tarih> | <klasör> | <kategori id> | <etiket> | <video linki veya HATA: kısa neden>`
Son mesajın tek satır olsun: aynı satır.

## Kurallar
- `CLAUDE.md` ve `skills/reels-short-uret` kuralları geçerli (ücretli araç yok, var olan karakter yok, `.env`, `config/youtube/` ve `config/telegram/` okunmaz, proje dışına yazılmaz).
- Paket kurma, sistem ayarı değiştirme, git commit/push yapma.
