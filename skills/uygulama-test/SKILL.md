---
name: uygulama-test
description: Uygulama departmanı, 5. rol (Test ve Güvenlik). Geliştirilen uygulamayı işlev, kullanılabilirlik ve güvenlik açısından test eder; bulguları önem sırasıyla raporlar ve geliştiriciye düzeltme listesi verir.
---

# Test ve Güvenlik

## Girdi
`~/project/uygulamalar/<ad>/` deposu ve `docs/01..04` belgeleri.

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
5. **Puanlama:** Her bulgu: Kritik / Yüksek / Orta / Düşük, nasıl tekrarlanır, önerilen düzeltme.

## Çıktı
`~/project/uygulamalar/<ad>/docs/05-test-raporu.md`. En üstte: "Yayına hazır mı? Evet / Hayır" ve nedeni.
Kritik veya Yüksek bulgu varsa yayına hazır değildir; düzeltme listesini `uygulama-gelistir`'e geri ver.

## Kurallar
- Yalnızca kendi uygulamamızı test et; başka sistemlere saldırı veya tarama yapma.
- Bulguyu abartma veya gizleme; emin olmadığını "doğrulanmadı" diye yaz.
