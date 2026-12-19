#!/usr/bin/env bash
# Tiny History Tales günlük hattı.
# Windows Görev Zamanlayıcı ("TinyHistoryTales-Gunluk") her gün 09:00'da çalıştırır:
#   wsl.exe -d Ubuntu-24.04 -- /home/zeynep/project/ai-holding/scripts/gunluk.sh
# Elle çalıştırmak için de aynı komut kullanılır.
set -euo pipefail

KOK="$(cd "$(dirname "$0")/.." && pwd)"
cd "$KOK"
export PATH="$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin"

mkdir -p logs/gunluk
BUGUN="$(TZ=Europe/Istanbul date +%F)"
KAYIT="logs/gunluk/$BUGUN.log"

# Aynı anda iki çalışma olmasın.
exec 9>logs/gunluk/.kilit
flock -n 9 || { echo "Zaten çalışıyor." >>"$KAYIT"; exit 0; }

bildir() { .venv/bin/python ortak/bildirim/telegram.py "$1" >>"$KAYIT" 2>&1 || true; }

# Sıradaki 17:00 (TR) yayın saatine zaten bir video planlandıysa çık.
# (yukle.py --saat ile aynı kural: 15 dakikadan az kaldıysa ertesi gün.)
SIMDI=$(date +%s)
HEDEF_S=$(TZ=Europe/Istanbul date -d "today 17:00" +%s)
(( HEDEF_S <= SIMDI + 900 )) && HEDEF_S=$(TZ=Europe/Istanbul date -d "tomorrow 17:00" +%s)
HEDEF=$(date -u -d "@$HEDEF_S" +%Y-%m-%dT%H:%M:%SZ)
if grep -q "planlı: $HEDEF" logs/youtube.log 2>/dev/null; then
  echo "$(date) $HEDEF için zaten video planlı, atlandı" >>"$KAYIT"
  exit 0
fi
ONCEKI=$(wc -l <logs/gunluk.log 2>/dev/null || echo 0)

echo "=== $(date) başladı" >>"$KAYIT"

# Konu seçiminden önce izlenme verisini güncelle (performans.md). Hata hattı durdurmaz.
.venv/bin/python ortak/youtube/istatistik.py >>"$KAYIT" 2>&1 || echo "istatistik alınamadı" >>"$KAYIT"
claude -p "skills/reels-gunluk/SKILL.md dosyasını oku ve bugün ($BUGUN) için adımlarını baştan sona uygula." \
  --model sonnet --permission-mode acceptEdits \
  --allowedTools "Read" "Write" "Edit" "Glob" "Grep" "WebSearch" "WebFetch" \
    "Bash(.venv/bin/python:*)" "Bash(ffmpeg:*)" "Bash(ffprobe:*)" "Bash(fc-list:*)" \
    "Bash(ls:*)" "Bash(mkdir:*)" "Bash(date:*)" "Bash(cat:*)" "Bash(head:*)" "Bash(tail:*)" "Bash(grep:*)" \
  --disallowedTools "Bash(git:*)" "Bash(sudo:*)" "Bash(pip:*)" "Bash(rm:*)" \
  >>"$KAYIT" 2>&1 || echo "$BUGUN | - | - | HATA: claude çıkış kodu $?" >>logs/gunluk.log
echo "=== $(date) bitti" >>"$KAYIT"

# Bu çalışmanın sonucunu Telegram'a bildir.
SONUC=$(tail -n +"$((ONCEKI + 1))" logs/gunluk.log 2>/dev/null | tail -1)
if [[ "$SONUC" == *youtu* ]]; then
  bildir "🎬 Tiny History Tales: yeni video planlandı (17:00).
$SONUC
Beğenmezsen 17:00'den önce Studio'dan durdurabilirsin."
else
  bildir "⚠️ Tiny History Tales günlük hattı başarısız.
${SONUC:-sonuç satırı yazılmadı}
Ayrıntı: logs/gunluk/$BUGUN.log"
fi
