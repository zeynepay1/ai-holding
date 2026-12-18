# AI Holding

WSL Ubuntu üzerinde çalışan, departmanlara ayrılmış AI üretim sistemi.
Her iş önce bir skill olarak tanımlanır (`skills/`); ortak kod `modules/` altında durur.
Kurallar: `CLAUDE.md`. Kararlar: `docs/decisions.md`.

## Departmanlar

### 1. Reels: Tiny History Tales (otomatik, her gün)
Çocuklar için dilsiz tarih Shorts'u. Her sabah 09:00'da üretilir, 17:00'de YouTube'da yayına açılır.

| Skill | Görev |
|---|---|
| `gunluk-short` | Günlük hattın yöneticisi: konu seçer, üretir, yükler |
| `hikaye-fikri` | Hikâye fikri üretir ve doğrular |
| `short-uret-v2` | 30 sn videoyu üretir (`short-uret` = kararlı v1) |
| `youtube-yukle` | Videoyu YouTube'a yükler |

Çalıştıranlar: `scripts/gunluk.sh` (09:00), `scripts/hatirlat.sh` (15:00), Windows Görev Zamanlayıcı.

### 2. Uygulama (kullanıcı fikir verince)
Giriş noktası: `uygulama-yap`. Beş rol sırayla çalışır, arada kullanıcı onayı alınır.

| # | Skill | Rol | Çıktı |
|---|---|---|---|
| 1 | `uygulama-arastirma` | Pazar araştırması | Benzer uygulamalar, alınacak özellikler, MVP |
| 2 | `uygulama-mimari` | Mimari | Platform, giriş, veritabanı, backend kararları |
| 3 | `uygulama-tasarim` | UI/UX tasarım | Ekranlar, akışlar, HTML taslaklar |
| 4 | `uygulama-gelistir` | Geliştirici | Kod, kendi Git deposunda |
| 5 | `uygulama-test` | Test ve güvenlik | Test raporu, güvenlik kontrolü |

Uygulamalar holding dışında durur: `~/project/uygulamalar/<ad>/` (her biri ayrı depo).
Takip tablosu: `workspace/uygulama/projeler.md`.

## Klasörler

```
ai-holding/
├── CLAUDE.md              Çalışma kuralları (tüm ajanlar için)
├── README.md              Bu harita
├── docs/decisions.md      Karar kaydı
├── skills/                Skill'ler (departman önekiyle)
├── modules/               Ortak kod
│   ├── youtube/           yukle.py, istatistik.py
│   └── bildirim/          telegram.py
├── scripts/               Zamanlanmış görevlerin çalıştırdığı betikler
├── config/                Ayarlar (budget, youtube, konular); youtube/ ve telegram/ gizli, git dışı
├── workspace/
│   ├── reels/             Video klasörleri, fikirler.md, performans.md
│   ├── uygulama/          projeler.md
│   ├── inbox/             Girdi (ör. müzik)
│   └── output/            Çıktı
└── logs/                  Çalıştırma kayıtları (git dışı)
```

## Durum
- Reels: çalışıyor, günlük hat aktif.
- Uygulama: skill'ler hazır, ilk fikir bekleniyor.
