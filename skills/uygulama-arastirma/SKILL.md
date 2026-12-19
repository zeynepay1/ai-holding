---
name: uygulama-arastirma
description: Uygulama departmanı, 1. rol (Pazar Araştırması). Kullanıcının uygulama fikrine benzeyen mevcut uygulamaları bulur, özelliklerini karşılaştırır, bizim uygulamaya neler katılabileceğini ve nasıl farklılaşacağını çıkarır.
---

# Pazar Araştırması

## Girdi
- Uygulama fikri ve kısa adı (`<ad>`, küçük harf, tire ile: `ders-takip`).
- `~/project/urunler/uygulamalar/<ad>/docs/00-fikir.md` varsa oradan oku.

## Yap
1. **Benzerleri bul:** Web'de, Google Play ve App Store listelerinde ve web uygulamalarında en az 5 benzer uygulama ara. Her biri için: ad, platform, ücret modeli, puan ve indirme sayısı (sayfada yazıyorsa), öne çıkan 3 özellik, kullanıcı yorumlarındaki en sık 2 şikâyet.
2. **Benzerlik:** Her birinin bizim fikre ne kadar benzediğini yaz (yüksek / orta / düşük) ve nedenini tek cümleyle açıkla.
3. **Özellik tablosu:** Satırlar özellik, sütunlar uygulamalar ve "Bizim (öneri)". Hücreler: var / yok / kısmen.
4. **Alınacaklar:** Bizim uygulamaya katılabilecek en fazla 5 özellik. Her biri için neden işe yarar, hangi uygulamadan esinlenildiği.
5. **Fark:** Rakiplerin şikâyetlerinden çıkan 1-3 farklılaşma fikri. "Neden bizimkini indirsin?" sorusuna tek cümlelik cevap.
6. **MVP kapsamı:** İlk sürümde mutlaka olması gereken en fazla 5 özellik, sonraya bırakılacaklar ayrı liste.

## Çıktı
`~/project/urunler/uygulamalar/<ad>/docs/01-arastirma.md`. Sonunda 3 maddelik özet.

## Kurallar
- Doğrulanmamış sayı yazma. Kaynak sayfanın adını yaz, uydurma.
- Rakiplerin kodunu, tasarımını, adını veya logosunu kopyalamayı önerme; yalnızca fikir ve kullanıcı ihtiyacı düzeyinde esinlen.
- Ücretli araştırma aracı kullanma.
