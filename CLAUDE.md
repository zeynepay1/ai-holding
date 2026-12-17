# AI Holding: Çalışma Kuralları

Bu dosya, projede çalışan tüm ajan/araçlar (Claude Code, Codex vb.) için ortak kuraldır.

## Sınırlar
- Yalnızca bu klasörün içinde çalış. Üst dizinlere ve diğer projelere dokunma.
- Sistem ayarlarını (WSL, kabuk, global paketler) değiştirme.

## Onay gerektirenler (her zaman sor)
1. Harcama (bütçe limitine yaklaşınca veya yeni ücretli servis için)
2. Kurulum ve silme (bu klasör dışında veya geri alınamayan)
3. API anahtarı / hesap erişimi
4. Yayın

## Rutin onay noktası
Yayın öncesi final video. Ara aşamalar sormadan ilerler.
İstisna (2026-12-17, kullanıcı onayıyla): Tiny History Tales günlük hattı (`skills/gunluk-short`) videoyu gizli + zamanlı (17:00) yükler. Kullanıcı o saate kadar Studio'dan durdurabilir; durdurmazsa yayın onaylanmış sayılır. Bu istisna yalnızca o hat için geçerlidir; hemen herkese açık yükleme hâlâ onay ister.

## Bütçe
`config/budget.json` içindeki limiti aşma. Her ücretli işlemi `logs/` altına kaydet.

## Çalışma tarzı
- Skill-first: işi önce skill olarak tanımla. Ayrı ajan yalnızca gerekçeyle önerilir.
- Gereksiz teknoloji ekleme. Küçük ve minimal ilerle.
- Kararlar `docs/decisions.md` içinde kayıtlıdır; onaysız değiştirme.
- skills/short-uret kararlı v1 sürümüdür; onay olmadan değiştirme. Geliştirme skills/short-uret-v2 içinde yapılır.
