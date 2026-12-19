---
name: reels-hikaye-fikri
description: AI Reels için özgün, dilsiz çizgi film Short hikâye fikirleri üretir. Kullanıcı yeni video fikri istediğinde kullan.
---

# Hikâye Fikri

30 saniyelik, dilsiz (ekran yazısı + müzik) çizgi film Short'u için hikâye fikirleri üretir.

## Girdi
- Konu veya niş (isteğe bağlı). Verilmezse çeşitli konulardan seç.
- Fikir sayısı (varsayılan: 10).

## Her fikir için yaz
1. **Başlık**
2. **İlk 3 saniye (hook):** İzleyiciyi durduracak açılış.
3. **Sahne planı:** 5-7 kısa sahne, her biri tek cümle.
4. **Ters köşe:** Sonda izleyiciyi şaşırtacak an.
5. **Ekran yazısı:** Toplam en fazla 25 kelime. Ses yok.
6. **Etiket:** `Belgelenmiş`, `Rivayet` veya `Kurgu`.
7. **Neden kolay çizilir:** Az karakter, tek mekân, basit şekiller.

## Doğruluk kuralları
- Tarihî veya gerçek bir olay anlatan fikirlerde web aramasıyla doğrula.
- Emin değilsen etiketi `Rivayet` yap. Asla kaynak veya olay uydurma.
- Gerçek kişilere iftira veya karalama içeren fikir üretme.

## Yasaklar
- Var olan çizgi film, film, oyun veya marka karakterlerini kullanma.
- Futbolcu veya ünlü klibi, telifli müzik veya görüntü kullanma.
- Ücretli araç, API veya harcama gerektiren fikir önerme.

## Çıktı
- Fikirleri `departmanlar/reels/fikirler.md` dosyasına yaz.
- Sonunda en güçlü 1 fikri öner ve nedenini tek cümleyle söyle.
- Kullanıcıdan seçim iste. Seçim gelmeden sonraki aşamaya geçme.
