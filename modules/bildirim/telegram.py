"""Telegram'a kısa bildirim gönderir. Sadece standart kütüphane kullanır.

Kurulum (bir kez):
  1. Telegram'da @BotFather ile bot oluştur, anahtarı (token) al.
  2. Anahtarı config/telegram/token.txt dosyasına tek satır olarak yaz.
  3. Telegram'da kendi botuna herhangi bir mesaj at (ör. "merhaba").
  4. .venv/bin/python modules/bildirim/telegram.py --kur
     (sohbet numarasını bulup config/telegram/chat_id.txt dosyasına yazar)

Kullanım:
  .venv/bin/python modules/bildirim/telegram.py "mesaj"
"""

import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
KLASOR = KOK / "config" / "telegram"
TOKEN = KLASOR / "token.txt"
CHAT = KLASOR / "chat_id.txt"


def api(metot, **veri):
    token = TOKEN.read_text(encoding="utf-8").strip()
    url = f"https://api.telegram.org/bot{token}/{metot}"
    govde = urllib.parse.urlencode(veri).encode() if veri else None
    with urllib.request.urlopen(url, data=govde, timeout=20) as y:
        return json.load(y)


def kur():
    if not TOKEN.exists():
        sys.exit(f"HATA: {TOKEN} yok. Önce BotFather'dan aldığın anahtarı oraya yaz.")
    sonuc = api("getUpdates")
    sohbetler = {
        u["message"]["chat"]["id"]: u["message"]["chat"].get("first_name", "")
        for u in sonuc.get("result", []) if "message" in u
    }
    if not sohbetler:
        sys.exit("HATA: Bota henüz mesaj gelmemiş. Telegram'da botuna 'merhaba' yaz ve tekrar dene.")
    if len(sohbetler) > 1:
        sys.exit(f"HATA: Birden fazla sohbet var: {sohbetler}. Doğru numarayı {CHAT} dosyasına elle yaz.")
    chat_id = next(iter(sohbetler))
    CHAT.write_text(str(chat_id), encoding="utf-8")
    CHAT.chmod(0o600)
    TOKEN.chmod(0o600)
    print(f"Sohbet kaydedildi: {sohbetler[chat_id]}")
    gonder("AI Holding bildirimleri bu sohbete gelecek. ✅")


def gonder(mesaj):
    if not (TOKEN.exists() and CHAT.exists()):
        print("Telegram kurulu değil; bildirim atlandı.", file=sys.stderr)
        return False
    chat_id = CHAT.read_text(encoding="utf-8").strip()
    sonuc = api("sendMessage", chat_id=chat_id, text=mesaj[:4000], disable_web_page_preview="true")
    return bool(sonuc.get("ok"))


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--kur":
        kur()
    elif len(sys.argv) == 2:
        sys.exit(0 if gonder(sys.argv[1]) else 1)
    else:
        sys.exit(__doc__)
