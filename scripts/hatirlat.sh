#!/usr/bin/env bash
# Her gün 15:00'te (TR) o gün 17:00'de yayınlanacak videoyu Telegram'dan hatırlatır.
# Windows Görev Zamanlayıcı ("TinyHistoryTales-Hatirlatma") çalıştırır:
#   wsl.exe -d Ubuntu-24.04 -- /home/zeynep/project/ai-holding/scripts/hatirlat.sh
set -euo pipefail

KOK="$(cd "$(dirname "$0")/.." && pwd)"
cd "$KOK"

HEDEF=${HEDEF:-}
[[ -n "$HEDEF" ]] || HEDEF=$(date -u -d "@$(TZ=Europe/Istanbul date -d 'today 17:00' +%s)" +%Y-%m-%dT%H:%M:%SZ)
SATIR=$(grep "planlı: $HEDEF" logs/youtube.log 2>/dev/null | tail -1 || true)

if [[ -n "$SATIR" ]]; then
  KLASOR=$(echo "$SATIR" | cut -d'|' -f2 | xargs)
  VID=$(echo "$SATIR" | cut -d'|' -f3 | xargs)
  BASLIK=$(.venv/bin/python -c 'import json,sys;print(json.load(open(sys.argv[1]))["baslik"])' "$KLASOR/yukleme.json" 2>/dev/null || basename "$KLASOR")
  MESAJ="⏰ Bugünün videosu 17:00'de yayına açılacak: $BASLIK
İzle: https://youtu.be/$VID
Beğenmezsen Studio'dan durdur: https://studio.youtube.com/video/$VID/edit"
else
  MESAJ="⚠️ Bugün 17:00 için planlanmış video yok. Sabahki çalışmanın kaydına bak: logs/gunluk.log"
fi

.venv/bin/python modules/bildirim/telegram.py "$MESAJ"
