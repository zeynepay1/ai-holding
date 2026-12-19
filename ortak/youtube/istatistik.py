"""Yüklenen videoların YouTube istatistiklerini çekip departmanlar/reels/performans.md yazar.

Günlük hat (reels-gunluk) bu dosyayı okuyup hangi kategori ve başlık tarzının
tuttuğuna göre sonraki konuyu seçer.

Kullanım (proje kökünden):
  .venv/bin/python ortak/youtube/istatistik.py
"""

import datetime as dt
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from yukle import KOK, kimlik_al  # noqa: E402

YLOG = KOK / "logs" / "youtube.log"
CIKTI = KOK / "departmanlar" / "reels" / "performans.md"


def yuklenenler():
    """logs/youtube.log satırlarından {video_id: klasör} çıkarır."""
    sonuc = {}
    if not YLOG.exists():
        return sonuc
    for satir in YLOG.read_text(encoding="utf-8").splitlines():
        parca = [p.strip() for p in satir.split("|")]
        if len(parca) >= 3:
            sonuc[parca[2]] = parca[1]
    return sonuc


def main():
    videolar = yuklenenler()
    if not videolar:
        print("Henüz yüklenmiş video yok.")
        return

    from googleapiclient.discovery import build
    youtube = build("youtube", "v3", credentials=kimlik_al())

    satirlar = []
    idler = list(videolar)
    for i in range(0, len(idler), 50):
        yanit = youtube.videos().list(
            part="snippet,statistics,status", id=",".join(idler[i:i + 50])
        ).execute()
        for v in yanit.get("items", []):
            durum = v["status"]["privacyStatus"]
            if durum != "public":
                continue  # henüz yayınlanmamış ya da durdurulmuş
            klasor = KOK / videolar[v["id"]]
            meta = {}
            if (klasor / "yukleme.json").exists():
                meta = json.loads((klasor / "yukleme.json").read_text(encoding="utf-8"))
            yayin = dt.datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))
            gun = max((dt.datetime.now(dt.timezone.utc) - yayin).days, 1)
            izl = int(v["statistics"].get("viewCount", 0))
            satirlar.append({
                "tarih": yayin.date().isoformat(),
                "baslik": v["snippet"]["title"].replace(" #Shorts", ""),
                "kategori": meta.get("kategori", "-"),
                "izlenme": izl,
                "begeni": int(v["statistics"].get("likeCount", 0)),
                "gun": gun,
                "gunluk": round(izl / gun, 1),
            })

    satirlar.sort(key=lambda s: s["gunluk"], reverse=True)
    kat = defaultdict(list)
    for s in satirlar:
        kat[s["kategori"]].append(s["gunluk"])

    zaman = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    md = [
        "# Performans (otomatik)",
        "",
        f"Güncellendi: {zaman}. Sadece herkese açık videolar. Kaynak: YouTube Data API.",
        f"Toplam {len(satirlar)} video. Sıralama: günlük ortalama izlenme.",
        "",
        "## Kategoriler",
        "",
        "| Kategori | Video | Ort. izlenme/gün |",
        "|---|---|---|",
    ]
    for k, degerler in sorted(kat.items(), key=lambda x: -sum(x[1]) / len(x[1])):
        md.append(f"| {k} | {len(degerler)} | {sum(degerler) / len(degerler):.1f} |")
    md += [
        "",
        "## Videolar",
        "",
        "| Yayın | Başlık | Kategori | İzlenme | Beğeni | Gün | İzlenme/gün |",
        "|---|---|---|---|---|---|---|",
    ]
    for s in satirlar:
        md.append(f"| {s['tarih']} | {s['baslik']} | {s['kategori']} | {s['izlenme']} | "
                  f"{s['begeni']} | {s['gun']} | {s['gunluk']} |")
    CIKTI.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"{CIKTI.relative_to(KOK)} yazıldı ({len(satirlar)} herkese açık video).")


if __name__ == "__main__":
    main()
