---
name: uygulama-tasarim
description: Uygulama departmanı, 3. rol (UI/UX Tasarım). MVP için ekranları, kullanıcı akışlarını, renk ve yazı düzenini belirler; kod yazılmadan önce ne yapılacağını netleştirir.
---

# Tasarım

## Girdi
`docs/01-arastirma.md` (MVP kapsamı) ve `docs/02-mimari.md` (platform, giriş türü).

## Yap
1. **Ekran listesi:** Her ekran için amaç, üzerindeki öğeler, hangi ekrana geçilir.
2. **Kullanıcı akışları:** MVP'nin her ana işi için adım adım akış (ör. "ilk açılış → kayıt → ana ekran → görev ekle"). Mermaid akış şeması kullan.
3. **Taslaklar:** Her ekran için basit bir HTML taslak (`docs/tasarim/<ekran>.html`). Tek dosya, gerçek içerik örnekleriyle, mobil ise 390 px genişlik.
4. **Görsel dil:** Renk paleti (en fazla 5 renk, kontrast WCAG AA), yazı tipi, köşe yuvarlaklığı, boşluk ölçüleri. Tek bir tablo halinde.
5. **Durumlar:** Boş liste, yükleniyor, hata ve çevrimdışı durumlarında ekranda ne görünür.
6. **Erişilebilirlik:** Dokunma alanları en az 44 px, metinler ölçeklenebilir, ikonların yazılı karşılığı var.

## Çıktı
`~/project/urunler/uygulamalar/<ad>/docs/03-tasarim.md` ve `docs/tasarim/` taslakları.

## Kurallar
- Rakip uygulamaların görsellerini, logolarını veya birebir ekranlarını kopyalama.
- Telifli görsel ve yazı tipi kullanma; açık lisanslı olanları seç ve lisansını yaz.
