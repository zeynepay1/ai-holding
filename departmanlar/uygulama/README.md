# Uygulama departmanı

Kullanıcının fikrinden mobil uygulama yapar. Otomatik değildir; kullanıcı fikir verince `uygulama-yap` çalışır.

## Akış
araştırma → **onay (MVP)** → mimari → **onay** → tasarım → **onay** → geliştirme → test → (Kritik/Yüksek bulgu varsa geliştirmeye döner) → **onay (push/yayın)**

| # | Skill | Rol | Çıktı (ürün deposunda) |
|---|---|---|---|
| 0 | `uygulama-yap` | Yönetici | `docs/00-fikir.md`, takip satırı |
| 1 | `uygulama-arastirma` | Pazar araştırması | `docs/01-arastirma.md` |
| 2 | `uygulama-mimari` | Mimari | `docs/02-mimari.md` |
| 3 | `uygulama-tasarim` | UI/UX tasarım | `docs/03-tasarim.md`, HTML taslaklar |
| 4 | `uygulama-gelistir` | Geliştirici | Kod, `docs/04-gelistirme.md` |
| 5 | `uygulama-test` | Test ve güvenlik | `docs/05-test-raporu.md` |

## Nerede
- Ürünler: `~/project/urunler/uygulamalar/<ad>/`, her biri kendi Git deposunda.
- Takip tablosu: `projeler.md` (bu klasör).
- Araçlar (Flutter, JDK, Android SDK): `~/araclar`.
