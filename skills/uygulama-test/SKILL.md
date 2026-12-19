---
name: uygulama-test
description: Uygulama departmanı, 5. rol (Test ve Güvenlik). Geliştirilen uygulamayı işlev, kullanılabilirlik ve güvenlik açısından test eder; bulguları önem sırasıyla raporlar ve geliştiriciye düzeltme listesi verir.
---

# Test ve Güvenlik

## Girdi
`~/project/urunler/uygulamalar/<ad>/` deposu ve `docs/01..04` belgeleri.

## Yap
1. **Otomatik testler:** Tüm testleri ve linter/analiz aracını çalıştır. Çıktıyı özetle.
2. **İşlev testi:** MVP'deki her özelliği gerçekten kullanarak dene: normal kullanım, boş giriş, çok uzun giriş, hatalı veri, internet yokken.
3. **Tasarım uyumu:** Ekranları `docs/03-tasarim.md` ile karşılaştır; ekran görüntüsü al.
4. **Güvenlik kontrol listesi:**
   - Depoda anahtar, şifre veya token var mı? (`git log -p` dahil tara)
   - Kullanıcı girişi varsa: şifreler hash'leniyor mu, oturum süresi, yetkisiz kullanıcı başkasının verisine erişebiliyor mu?
   - Kullanıcıdan gelen her girdi doğrulanıyor mu (SQL/komut/HTML enjeksiyonu)?
   - Bulut veritabanı kuralları herkese açık mı?
   - Bağımlılıklarda bilinen açık var mı (`pip-audit`, `npm audit`, `flutter pub outdated` gibi, araç varsa)?
   - Toplanan kişisel veri gerçekten gerekli mi, nerede saklanıyor?
   - **Sunucu/hesap varsa: yapay zekâ ile yazılan uygulamalarda sık atlanan 5 açık** (kullanıcının önerisi, 2026-12-19). Her biri için "nasıl denendi" yaz:
     1. **IDOR (nesne düzeyinde yetki):** Kimliği/adresi değiştirerek başka kullanıcının kaydı okunabiliyor ya da değiştirilebiliyor mu? İkinci bir test hesabıyla dene. Önlem: her istekte "bu kayıt bu kullanıcının mı?" sunucuda kontrol edilir.
     2. **Mass Assignment:** İstek gövdesine fazladan alan (`rol`, `admin`, `fiyat`, `kullanici_id`) eklenince kaydediliyor mu? Önlem: yazılabilir alanlar için izin listesi.
     3. **Yetkinin istemcide yapılması:** Gizlenen buton ya da ekran, API doğrudan çağrılınca çalışıyor mu? Önlem: yetki sunucuda; rol tabanlı erişim (RBAC).
     4. **Race condition:** Aynı istek aynı anda iki kez gönderilince (kupon, bakiye, stok, oy) iki kez işleniyor mu? Önlem: atomik işlem, kilit ya da benzersizlik kısıtı.
     5. **RLS / veritabanı kuralı hatası (Supabase, Firebase vb.):** Tablolar varsayılan olarak kapalı mı? Anonim anahtarla başkasının satırı okunabiliyor mu? Önlem: varsayılan ret, en az yetki.
   - **Sunucusuz, yalnızca cihazda çalışan uygulamada** yukarıdaki 5 madde "uygulanamaz, nedeni" diye yazılır. Onların yerine şunlar kontrol edilir: dışa açık bileşenler (exported), istenen izinler, yedekleme (`allowBackup`), kilit ekranında bildirim içeriği, imza anahtarının depo dışında olması.
5. **Puanlama:** Her bulgu: Kritik / Yüksek / Orta / Düşük, nasıl tekrarlanır, önerilen düzeltme.

## Çıktı
`~/project/urunler/uygulamalar/<ad>/docs/05-test-raporu.md`. En üstte: "Yayına hazır mı? Evet / Hayır" ve nedeni.
Kritik veya Yüksek bulgu varsa yayına hazır değildir; düzeltme listesini `uygulama-gelistir`'e geri ver.

## Kurallar
- Yalnızca kendi uygulamamızı test et; başka sistemlere saldırı veya tarama yapma.
- Bulguyu abartma veya gizleme; emin olmadığını "doğrulanmadı" diye yaz.
