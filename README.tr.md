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
  <img src="docs/launcher.png" alt="Samba Launcher main window" width="800">
</p>

Samba Launcher doğru Minecraft sürümünü indirir, başlatır ve oyuncuyu doğrudan SambaSMP sunucusuna götürür. Penceresi PyQt5 ile yapıldı.

## Özellikler

- **Tek tıkla başlatma:** Minecraft 1.21.11 sürümünü kurar ve sunucuya bağlanır.
- **Ayrı oyun klasörü:** `.sambasmp` klasörünü kullanır, normal Minecraft'ına dokunmaz.
- **Bağlantı bekçisi:** sunucu bağlantısı koparsa, tek kişilik dünya açılırsa veya 150 saniye içinde sunucuya girilmezse oyunu kapatır.
- **Özel yükleme ekranı:** logoyu orijinalde değil, oyun sürümünün kopyasında değiştirir.
- **Video arka plan:** isteğe bağlı videoyu sesiyle oynatır.
- **Tek dosyalık derleme:** `build.bat`, PyInstaller ile `.exe` oluşturur.

## Kurulum

Windows ve Python 3 gerekir. Minecraft: Java Edition'a sahip olman gerekir.

```bash
git clone https://github.com/EOzelkara/samba-launcher.git
cd samba-launcher
python -m pip install -r requirements.txt
```

## Kullanım

Başlatıcıyı çalıştır, oyuncu adını yaz ve giriş düğmesine bas.

```bash
python samba_launcher.py
```

Video arka plan için kendi `backroundvideo.mp4` dosyanı betiğin yanına koy. Sunucu adresi `samba_launcher.py` dosyasının başındaki `SERVER_IP` ile ayarlanır.

## Proje yapısı

```text
samba_launcher.py
build.bat
requirements.txt
samba.png
docs/
```

## Bilinen sınırlar

- **Şifre alanı henüz kullanılmıyor:** kontrol edilmez, saklanmaz ve gönderilmez. Gerçek şifreni yazma.
- Microsoft girişi ve sahiplik kontrolü yok. Oyun çevrimdışı adla başlar, bu yüzden yalnızca çevrimdışı moddaki sunucularda çalışır.
- Ban kontrolü yerel bir dosyayı okur, güvenlik önlemi değildir.
- Oyuna her zaman 4 GB bellek ayrılır.
- Arayüz Türkçedir.

## Katkılar ve kaynaklar

Efe tarafından yapıldı. Projenin ve belgelerin hazırlanmasında yapay zekâ araçlarından yararlanıldı. Mojang veya Microsoft ile bağlantılı değildir.

## Lisans

Bu proje [MIT Lisansı](LICENSE) ile yayınlanır.
