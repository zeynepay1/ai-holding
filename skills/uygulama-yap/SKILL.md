---
name: uygulama-yap
description: Uygulama departmanının yöneticisi. Kullanıcı bir uygulama fikri verdiğinde kullan. Beş rolü (araştırma, mimari, tasarım, geliştirme, test) sırayla çalıştırır, onay noktalarında kullanıcıya sorar ve ilerlemeyi takip eder.
---

# Uygulama Yap (yönetici)

Kullanıcı fikir verdiğinde çalışır; zamanlanmış veya otomatik değildir.

## Başlangıç
1. Fikri bir paragrafta özetle, kısa ad öner (`<ad>`: küçük harf, tire).
2. `~/project/urunler/uygulamalar/<ad>/docs/00-fikir.md` yaz: fikir, hedef kullanıcı, kullanıcının özel istekleri.
3. `departmanlar/uygulama/projeler.md` tablosuna satır ekle (ad, tarih, aşama, klasör).

## Akış
| # | Rol (skill) | Çıktı | Sonra |
|---|---|---|---|
| 1 | `uygulama-arastirma` | `docs/01-arastirma.md` | **ONAY 1:** MVP kapsamını kullanıcıya göster, onay veya değişiklik iste. |
| 2 | `uygulama-mimari` | `docs/02-mimari.md` | **ONAY 2:** Karar tablosunu ve "ONAY GEREKİR" listesini göster. |
| 3 | `uygulama-tasarim` | `docs/03-tasarim.md`, `docs/tasarim/` | **ONAY 3:** Taslakları göster (HTML'leri aç). |
| 4 | `uygulama-gelistir` | Kod + `docs/04-gelistirme.md` | Sormadan teste geç. |
| 5 | `uygulama-test` | `docs/05-test-raporu.md` | Kritik/Yüksek bulgu varsa 4'e dön (en fazla 3 tur). |
| 6 | Teslim | — | **ONAY 4:** Push, yayın veya mağaza için kullanıcıya sor. |

Her aşamadan sonra `projeler.md` içindeki aşamayı güncelle ve kullanıcıya en fazla 3 cümlelik durum ver.

## Onay noktaları dışında da dur ve sor
- `CLAUDE.md` "Onay gerektirenler": harcama, proje dışına kurulum/silme, hesap/API anahtarı, yayın.
- Kullanıcının isteğiyle çelişen bir karar gerekiyorsa.

## Devam etme
Yarım kalmış bir uygulama için `projeler.md` ve `docs/` dosyalarına bakıp kalınan aşamadan devam et; biten aşamayı tekrarlama.
