# AI Holding

WSL Ubuntu üzerinde çalışan, departmanlara ayrılmış AI üretim sistemi.
Her iş bir skill olarak tanımlanır; her departmanın kendi klasörü ve açıklaması vardır.
Kurallar: `CLAUDE.md`. Kararlar: `docs/decisions.md`.

## Departmanlar

| Departman | Ne yapar | Nasıl çalışır | Giriş skill'i | Ayrıntı |
|---|---|---|---|---|
| Reels | Tiny History Tales: çocuklar için dilsiz tarih Shorts'u | Otomatik, her gün 09:00 üretim, 17:00 yayın | `reels-gunluk` | `departmanlar/reels/README.md` |
| Uygulama | Fikirden mobil uygulama | Kullanıcı fikir verince, onaylı aşamalarla | `uygulama-yap` | `departmanlar/uygulama/README.md` |
| Web | Web siteleri | Kuruluyor | (yakında `web-…`) | `departmanlar/web/README.md` |

## Klasörler

```
~/project/
├── ai-holding/                    Şirket: ajanlar + ortak altyapı (bu depo)
│   ├── CLAUDE.md                  Çalışma kuralları (tüm ajanlar için)
│   ├── README.md                  Bu harita
│   ├── departmanlar/
│   │   ├── reels/                 README, fikirler.md, performans.md, videolar/, muzik/
│   │   ├── uygulama/              README, projeler.md (takip tablosu)
│   │   └── web/                   README
│   ├── skills/                    Skill'ler, tek düz liste, departman önekiyle
│   ├── ortak/                     Ortak kod: youtube/ (yukle, istatistik), bildirim/ (telegram)
│   ├── scripts/                   Zamanlanmış görevlerin çalıştırdığı betikler
│   ├── config/                    Ayarlar; youtube/ ve telegram/ gizli, git dışı
│   ├── docs/decisions.md          Karar kaydı
│   ├── arsiv/                     Emekli sürümler (short-uret-v1, v1 deneme videosu)
│   └── logs/                      Çalıştırma kayıtları (git dışı)
└── urunler/                       Departmanların ürettikleri, her biri kendi Git deposu
    ├── uygulamalar/               degerli-anlar, degerli-anlar-gizlilik
    └── web-siteleri/
```

Skill'ler neden departman klasörlerinde değil? Claude skill'leri yalnızca `skills/<ad>/SKILL.md` biçiminde (tek seviye) bulur. Bu yüzden departman, klasörle değil adın önekiyle belirtilir.

## Yeni departman eklemek
1. `departmanlar/<ad>/README.md`: ne yapar, nasıl çalışır, skill'leri, çıktılar nereye gider.
2. Skill'ler `skills/<ad>-<rol>/SKILL.md`.
3. Ürün üretiyorsa ürünler `~/project/urunler/<tür>/<ürün>/` altında, kendi deposunda.
4. Bu tabloya, `CLAUDE.md`'ye ve `docs/decisions.md`'ye satır ekle.
