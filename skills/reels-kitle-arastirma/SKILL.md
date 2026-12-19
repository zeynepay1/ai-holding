---
name: reels-kitle-arastirma
description: Tiny History Tales için haftalık kitle araştırması. Çocukların ve ebeveynlerin ne izlediğini, benzer kanallarda neyin tuttuğunu, yaklaşan özel günleri ve çocuk videolarının keşfedilmesine yardım eden hashtag/etiketleri web'de araştırır; departmanlar/reels/kitle.md raporunu (konu havuzu + hashtag rehberi) yazar. reels-gunluk, rapor 7 günden eskiyse bunu önce çalıştırır; kullanıcı da istediğinde çalıştırabilir.
---

# Reels: Kitle Araştırması

Amaç: günlük hattın konu ve hashtag seçimini tahmine değil, dışarıdaki gerçek ilgiye dayandırmak.
Kimseye soru sorma; gözetimsiz de çalışabilir. Sonuç tek dosya: `departmanlar/reels/kitle.md`.

## Kitle
- İzleyici: 6-12 yaş çocuklar; videoyu çoğu zaman ebeveyn açar veya birlikte izler. Dil Türkçe.
- Kanal "çocuklara özel" (made for kids): yorumlar kapalı, kişiselleştirilmiş reklam yok; keşif çoğunlukla öneri akışından ve aramadan gelir.

## Önce oku
- `departmanlar/reels/kitle.md` (varsa): eski havuzdaki kullanılmamış konuları kaybetme, yeni raporda koru.
- `departmanlar/reels/performans.md`: kendi videolarımızda neyin tuttuğu.
- `config/konular.json`: kategori kimlikleri. Önerileri bu kategorilere bağla.
- Kullanılmış konular: `departmanlar/reels/videolar/*/sahne.md`, `departmanlar/reels/fikirler.md`. Bunları yeniden önerme.

## Araştır (web araması, en az 8 arama)
1. **Benzer içerik:** Çocuklara tarih, icat, "ilk"ler, hayvanlar, tuhaf gerçekler anlatan Türkçe ve İngilizce kısa video kanalları. Hangi konular ve başlık/kanca kalıpları çok izleniyor? Kanal adı ve gözlemi yaz; görsel, karakter veya metin kopyalama.
2. **Merak edilenler:** Çocukların ve ebeveynlerin sorduğu sorular ("… nasıl icat edildi", "ilk … ne zaman"), okul müfredatına yakın konular.
3. **Takvim:** Önümüzdeki 4 haftanın özel günleri ve yıldönümleri (Türkiye'de ve dünyada: resmî bayramlar, okul tatilleri, bir icadın/keşfin yıldönümü). Tarihi web'de doğrula.
4. **Hashtag ve etiketler:**
   - YouTube'un hashtag ve etiketler hakkındaki **resmî** yardım sayfalarını oku (Google/YouTube Yardım). Kurallarını raporda kendi cümlelerinle özetle (kaç hashtag, nerede gösterilir, ne yasak). Ezberden yazma; okuduğun sayfanın adını yaz.
   - Çocuk/tarih/eğitim Shorts'larında yaygın Türkçe ve İngilizce hashtag'lere bak. Hangisi ilgili, hangisi kalabalık ve anlamsız, ayır.

## Rapor: `departmanlar/reels/kitle.md`
Bu başlıklarla yaz (başka biçim kullanma; reels-gunluk bu başlıkları okur):

```
# Kitle Raporu
Tarih: YYYY-AA-GG

## Öne çıkanlar
(en fazla 5 madde: neyin tuttuğu, hangi kanca/başlık kalıpları, kaçınılacaklar)

## Yaklaşan özel günler
| Tarih | Gün | Uygun konu fikri | Kategori |

## Konu havuzu
| # | Kategori | Olay | Neden ilgi çeker | Kanca fikri | Durum |
(10-15 satır. Durum: `bekliyor` veya `kullanıldı (YYYY-AA-GG)`. Eski havuzdaki bekleyenleri de taşı.)

## Hashtag rehberi
Kurallar: (resmî sayfadan kısa özet + kaynak adı)
Sabit: #Shorts + 1-2 kanal hashtag'i
Kategoriye göre: kategori id → 2-3 hashtag
Etiketler (tags): kategori id → 3-6 etiket

## Kaynaklar
(sayfa adları; bağlantı gerekmez)
```

## Kurallar
- Uydurma yok: bir kanalın izlenme sayısını, bir hashtag'in etkisini veya bir tarihi doğrulamadan yazma. Emin değilsen "doğrulanmadı" yaz.
- Hashtag'ler videonun konusuyla ilgili olmalı. Popüler ama ilgisiz hashtag, başka kanal/marka/ünlü adı, yanıltıcı veya çok sayıda hashtag kullanma (spam ve yanıltıcı meta veri YouTube kurallarına aykırıdır).
- Konu havuzu `reels-gunluk` kurallarına uyar: gerçek olay (`Belgelenmiş`/`Rivayet`), çocuk dostu (savaş, ölüm, felaket, şiddet merkezli değil), kolay çizilebilir.
- Çocuklar hakkında kişisel veri toplama; yalnızca herkese açık, genel bilgilere bak.
- Ücretli araç, hesap açma, paket kurma yok. Yalnızca `departmanlar/reels/kitle.md` dosyasına yaz.
- Son mesaj tek satır: `kitle.md güncellendi: <havuzdaki bekleyen konu sayısı> konu, <özel gün sayısı> özel gün`.
