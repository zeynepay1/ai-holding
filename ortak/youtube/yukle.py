"""YouTube'a Short yükler.

Kullanım (proje kökünden):
  .venv/bin/python ortak/youtube/yukle.py --yetkilendir
  .venv/bin/python ortak/youtube/yukle.py departmanlar/reels/videolar/emu-savasi-v2 --dene
  .venv/bin/python ortak/youtube/yukle.py departmanlar/reels/videolar/emu-savasi-v2
  .venv/bin/python ortak/youtube/yukle.py departmanlar/reels/videolar/emu-savasi-v2 --planla 2026-12-20T18:00:00+03:00

Varsayılan gizlilik: private. Herkese açık yayın yalnızca --gizlilik public ile olur.
Gizli anahtarlar config/youtube/ altında durur ve git'e girmez.
"""

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
AYAR_KLASORU = KOK / "config" / "youtube"
CLIENT_SECRET = AYAR_KLASORU / "client_secret.json"
TOKEN = AYAR_KLASORU / "token.json"
AYARLAR = KOK / "config" / "youtube.json"
LOG = KOK / "logs" / "youtube.log"
KAPSAM = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",  # istatistik.py için
]


def hata(mesaj):
    print(f"HATA: {mesaj}", file=sys.stderr)
    sys.exit(1)


def ayarlari_oku():
    if not AYARLAR.exists():
        hata(f"{AYARLAR} bulunamadı.")
    ayar = json.loads(AYARLAR.read_text(encoding="utf-8"))
    if ayar.get("made_for_kids") not in (True, False):
        hata(
            "config/youtube.json içinde made_for_kids true ya da false olmalı. "
            "Bu, kanal sahibinin vereceği yasal bir beyan; betik kendisi seçmez."
        )
    return ayar


def bilgileri_hazirla(klasor, ayar):
    """Başlık, açıklama ve etiketleri yukleme.json'dan ya da sahne.md'den alır."""
    bilgi = {}
    meta = klasor / "yukleme.json"
    if meta.exists():
        bilgi = json.loads(meta.read_text(encoding="utf-8"))

    if not bilgi.get("baslik"):
        sahne = klasor / "sahne.md"
        if not sahne.exists():
            hata("Başlık yok: yukleme.json ya da sahne.md gerekli.")
        ilk = sahne.read_text(encoding="utf-8").splitlines()[0]
        ad = re.sub(r"^#\s*", "", ilk).split(":")[0]
        bilgi["baslik"] = re.sub(r"\s*\(v\d+\)\s*", "", ad).strip()

    baslik = bilgi["baslik"]
    if "#shorts" not in baslik.lower():
        baslik = f"{baslik} #Shorts"
    if len(baslik) > 100:
        hata(f"Başlık 100 karakteri aşıyor ({len(baslik)}).")

    aciklama = bilgi.get("aciklama") or ayar.get("varsayilan_aciklama", "")
    if "#shorts" not in aciklama.lower():
        aciklama = (aciklama + "\n\n#Shorts").strip()

    return {
        "baslik": baslik,
        "aciklama": aciklama,
        "etiketler": bilgi.get("etiketler") or ayar.get("varsayilan_etiketler", []),
    }


def videoyu_dogrula(video):
    """ffprobe ile dikey ve 3 dakikadan kısa olduğunu kontrol eder."""
    try:
        cikti = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=width,height:format=duration",
             "-of", "json", str(video)],
            capture_output=True, text=True, check=True,
        ).stdout
    except (FileNotFoundError, subprocess.CalledProcessError) as e:
        hata(f"ffprobe çalışmadı: {e}")
    veri = json.loads(cikti)
    gen, yuk = veri["streams"][0]["width"], veri["streams"][0]["height"]
    sure = float(veri["format"]["duration"])
    if yuk <= gen:
        hata(f"Video dikey değil ({gen}x{yuk}); Short sayılmaz.")
    if sure > 180:
        hata(f"Video 3 dakikadan uzun ({sure:.1f} sn).")
    return gen, yuk, sure


def kimlik_al(yeniden=False):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow

    kimlik = None
    if TOKEN.exists() and not yeniden:
        verilen = set(json.loads(TOKEN.read_text(encoding="utf-8")).get("scopes") or [])
        if not set(KAPSAM) <= verilen:
            hata("Kayıtlı YouTube izni eksik (yeni izin eklendi). Şunu çalıştır: "
                 ".venv/bin/python ortak/youtube/yukle.py --yetkilendir")
        kimlik = Credentials.from_authorized_user_file(str(TOKEN), KAPSAM)
    if kimlik and kimlik.valid:
        return kimlik
    if kimlik and kimlik.expired and kimlik.refresh_token:
        kimlik.refresh(Request())
    else:
        if not CLIENT_SECRET.exists():
            hata(
                f"{CLIENT_SECRET} yok. Google Cloud Console'dan 'Desktop app' "
                "türünde OAuth istemcisi oluşturup JSON'u buraya kaydet."
            )
        akis = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SECRET), KAPSAM)
        print("Tarayıcıda açılacak adresi kopyalayıp Windows tarayıcısında aç.")
        kimlik = akis.run_local_server(port=8765, open_browser=False)
    AYAR_KLASORU.mkdir(parents=True, exist_ok=True)
    TOKEN.write_text(kimlik.to_json(), encoding="utf-8")
    TOKEN.chmod(0o600)
    return kimlik


def yukle(video, bilgi, gizlilik, yayin_zamani, cocuklara_yonelik, kategori):
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    youtube = build("youtube", "v3", credentials=kimlik_al())
    durum = {
        "privacyStatus": gizlilik,
        "selfDeclaredMadeForKids": cocuklara_yonelik,
    }
    if yayin_zamani:
        durum["publishAt"] = yayin_zamani
    govde = {
        "snippet": {
            "title": bilgi["baslik"],
            "description": bilgi["aciklama"],
            "tags": bilgi["etiketler"],
            "categoryId": kategori,
            "defaultLanguage": "tr",
        },
        "status": durum,
    }
    medya = MediaFileUpload(str(video), mimetype="video/mp4", chunksize=-1, resumable=True)
    istek = youtube.videos().insert(part="snippet,status", body=govde, media_body=medya)
    yanit = None
    while yanit is None:
        ilerleme, yanit = istek.next_chunk()
        if ilerleme:
            print(f"Yükleniyor: %{int(ilerleme.progress() * 100)}")
    return yanit


def main():
    p = argparse.ArgumentParser(description="YouTube'a Short yükler (varsayılan: private).")
    p.add_argument("klasor", nargs="?", help="departmanlar/reels/videolar/<ad> klasörü")
    p.add_argument("--gizlilik", choices=["private", "unlisted", "public"], default="private")
    p.add_argument("--planla", help="Yayın zamanı, ISO 8601 (ör. 2026-12-20T18:00:00+03:00). Video private yüklenir, o saatte açılır.")
    p.add_argument("--saat", help="Türkiye saatiyle HH:MM (ör. 17:00). Bugün o saat geçmediyse bugün, geçtiyse yarın yayına açılır. --planla yerine kullanılır.")
    p.add_argument("--dene", action="store_true", help="Hiçbir şey yüklemeden kontrol et ve ne gönderileceğini göster.")
    p.add_argument("--yetkilendir", action="store_true", help="Sadece YouTube hesabına giriş izni al.")
    p.add_argument("--tekrar", action="store_true", help="Daha önce yüklenmiş olsa da yeniden yükle.")
    a = p.parse_args()

    if a.yetkilendir:
        kimlik_al(yeniden=True)
        print(f"Yetki alındı: {TOKEN}")
        return

    if not a.klasor:
        p.error("klasör gerekli")
    klasor = (KOK / a.klasor).resolve()
    if KOK not in klasor.parents:
        hata("Klasör proje içinde olmalı.")
    video = klasor / "video.mp4"
    if not video.exists():
        hata(f"{video} bulunamadı.")

    kayit = klasor / "yuklendi.json"
    if kayit.exists() and not a.tekrar:
        onceki = json.loads(kayit.read_text(encoding="utf-8"))
        hata(f"Bu video zaten yüklendi: https://youtu.be/{onceki['video_id']} (yine de yüklemek için --tekrar)")

    if a.saat:
        if a.planla:
            hata("--saat ve --planla birlikte kullanılmaz.")
        m = re.fullmatch(r"([01]\d|2[0-3]):([0-5]\d)", a.saat)
        if not m:
            hata("--saat HH:MM biçiminde olmalı (ör. 17:00).")
        tr = dt.timezone(dt.timedelta(hours=3))
        simdi = dt.datetime.now(tr)
        hedef = simdi.replace(hour=int(m[1]), minute=int(m[2]), second=0, microsecond=0)
        if hedef <= simdi + dt.timedelta(minutes=15):
            hedef += dt.timedelta(days=1)
        a.planla = hedef.isoformat()

    yayin_zamani = None
    if a.planla:
        try:
            zaman = dt.datetime.fromisoformat(a.planla)
        except ValueError:
            hata("--planla ISO 8601 biçiminde olmalı.")
        if zaman.tzinfo is None:
            hata("--planla saat dilimi içermeli (ör. +03:00).")
        if zaman <= dt.datetime.now(dt.timezone.utc):
            hata("--planla gelecekte bir zaman olmalı.")
        if a.gizlilik != "private":
            hata("--planla yalnızca private ile kullanılır; video o saatte public olur.")
        yayin_zamani = zaman.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z")

    ayar = ayarlari_oku()
    bilgi = bilgileri_hazirla(klasor, ayar)
    gen, yuk, sure = videoyu_dogrula(video)

    print(f"Video     : {video.relative_to(KOK)} ({gen}x{yuk}, {sure:.1f} sn)")
    print(f"Başlık    : {bilgi['baslik']}")
    print(f"Açıklama  : {bilgi['aciklama']!r}")
    print(f"Etiketler : {', '.join(bilgi['etiketler']) or '-'}")
    print(f"Gizlilik  : {a.gizlilik}" + (f" → {yayin_zamani} tarihinde public" if yayin_zamani else ""))
    print(f"Çocuklara yönelik: {ayar['made_for_kids']}")

    if a.dene:
        print("Deneme: hiçbir şey yüklenmedi.")
        return

    yanit = yukle(video, bilgi, a.gizlilik, yayin_zamani, ayar["made_for_kids"], ayar.get("kategori", "1"))
    vid = yanit["id"]
    gercek = yanit.get("status", {}).get("privacyStatus", a.gizlilik)
    print(f"Yüklendi: https://youtu.be/{vid} (durum: {gercek})")

    zaman = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    kayit.write_text(json.dumps({
        "video_id": vid, "tarih": zaman, "gizlilik": gercek, "yayin_zamani": yayin_zamani,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(f"{zaman} | {klasor.relative_to(KOK)} | {vid} | {gercek}"
                f"{' | planlı: ' + yayin_zamani if yayin_zamani else ''} | harcama: 0 TL\n")


if __name__ == "__main__":
    main()
