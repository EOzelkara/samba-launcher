<h1 align="center">Samba Launcher</h1>

<p align="center">SambaSMP sunucusu için özel Minecraft başlatıcısı.</p>

<p align="center">
  <a href="README.md">🇺🇸 English</a> |
  <a href="README.tr.md">🇹🇷 Türkçe</a> |
  <a href="README.de.md">🇩🇪 Deutsch</a> |
  <a href="README.es.md">🇪🇸 Español</a> |
  <a href="README.ja.md">🇯🇵 日本語</a> |
  <a href="README.ar.md">🇸🇦 العربية</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-yellow?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.x">
  <img src="https://img.shields.io/badge/PyQt5-desktop-41CD52?style=for-the-badge&logo=qt&logoColor=white" alt="PyQt5">
  <img src="https://img.shields.io/badge/Minecraft-1.21.11-blue?style=for-the-badge" alt="Minecraft 1.21.11">
  <img src="https://img.shields.io/badge/platform-Windows-purple?style=for-the-badge" alt="Platform: Windows">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green?style=for-the-badge" alt="MIT License"></a>
</p>

<p align="center">
  <img src="docs/launcher.png" alt="Samba Launcher ana penceresi" width="800">
</p>

Samba Launcher web sitesi hesabınla giriş yapar, doğru Minecraft sürümünü kurar ve seni doğrudan sunucuya götürür. Penceresi PyQt5 ile yapıldı ve havada duran bir Minecraft adasından kesilmiş bloğa benzer.

## Özellikler

- **Sunucu durumu:** açık (oyuncu sayısıyla), kapalı ya da internet yok olarak gösterilir. Sunucu kapalıyken oyun başlatılmaz.
- **Sunucu adresi kutusu:** adres değişirse `ad` ya da `ad:port` yaz; tek düğmeyle varsayılana dönülür.
- **Web sitesi hesabı:** oyuncu adı hesaptan gelir. Şifre yalnızca hesap sunucusuna gönderilir ve hiçbir yere kaydedilmez.
- **Önce giriş, sunucu açılınca oyun:** sunucu kapalıyken de giriş yapılır. Ardından yeşil **HAZIR** düğmesi bekler; sunucu açıkken oyunu başlatır. "Hesap değiştir" forma döner, oturum launcher kapanınca biter.
- **Bağlantı bekçisi:** bağlantı koparsa, tek kişilik dünya açılırsa ya da 150 saniye içinde sunucuya girilmezse oyunu kapatır, geri gelip nedenini söyler.
- **Ada bloğu penceresi:** girintili çıkıntılı saydam kenarlar, bloklardan kendini kuran logo, arka plan videosu ve özgün döngü müziği.
- **Ayrı oyun klasörü:** `.sambasmp` klasörünü kullanır, normal Minecraft'ına dokunmaz.
- **Tek dosyalık derleme:** `build.bat`, PyInstaller ile tek bir `.exe` oluşturur.

## Kurulum

Windows ve Python 3 gerekir. Minecraft: Java Edition'a sahip olman gerekir.

```bash
git clone https://github.com/EOzelkara/samba-launcher.git
cd samba-launcher
python -m pip install -r requirements.txt
```

## Kullanım

Başlatıcıyı çalıştır, web sitesi hesabının kullanıcı adı ve şifresiyle giriş yap (**GİRİŞ YAP**), sonra oyunu başlatmak için **HAZIR** düğmesine bas.

```bash
python samba_launcher.py
```

`.exe` üretmek için `build.bat` çalıştır. Arka plan videosu için yolunu ya da sırayla birkaç klip ver: klipler pikselleşme geçişleriyle dikişsiz bir döngüye bağlanır, 960x544 boyutunda ve sessiz olarak yeniden kodlanır. Özgün dosyalar değişmez.

```bash
build.bat "C:\path\to\backroundvideo.mp4"
build.bat "C:\path\a.mp4" "C:\path\b.mp4" "C:\path\c.mp4"
```

## Proje yapısı

```text
samba_launcher.py
sunucu.py
hesap.py
oyun.py
ayar.py
tema.py
video.py
video_hazirla.py
SambaLauncher.spec
build.bat
requirements.txt
samba.png
samba.ico
muzik.wav
yazi/
docs/
```

## Bilinen sınırlar

- Hesap kontrolü yalnızca launcher'da yapılır. Sunucuyu korumaz; oyun içindeki `/login` şifresi ayrıdır.
- Microsoft girişi ve sahiplik kontrolü yok. Oyun çevrimdışı adla başlar, bu yüzden yalnızca çevrimdışı moddaki sunucularda çalışır.
- Bağlantı bekçisi oyuncunun bilgisayarında çalışır, güvenlik önlemi değildir.
- Adres kutusuna IPv6 adresi yazılamaz.
- `.exe` kod imzalı değildir, Windows SmartScreen uyarı gösterebilir.
- Yalnızca Windows. Arayüz Türkçedir.

## Katkılar ve kaynaklar

Efe tarafından yapıldı. Kod, tasarım, müzik ve belgelerde yapay zekâ araçlarından yararlanıldı. Müzik bu launcher için kodla bestelendi. Yazı tipleri: [Jersey 15](yazi/OFL-Jersey15.txt) ve [Hanken Grotesk](yazi/OFL-HankenGrotesk.txt) (SIL OFL). Blok dokuları kodla çizilir, Mojang dokusu kopyalanmaz. Mojang veya Microsoft ile bağlantılı değildir.

## Lisans

Bu proje [MIT Lisansı](LICENSE) ile yayınlanır.
