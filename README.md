<h1 align="center">Samba Launcher</h1>

<p align="center">A custom Minecraft launcher for the SambaSMP server.</p>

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

Samba Launcher signs you in with your SambaSMP website account, installs the right Minecraft version and takes you straight to the server. The window is built with PyQt5 and looks like a block cut out of a floating Minecraft island.

## Features

- **Server status:** shows open (with player count), closed or no internet. It does not start the game while the server is closed.
- **Server address box:** type `name` or `name:port` when the address changes; one button restores the default.
- **Website account:** the player name comes from the account. The password is sent only to the account server and is never saved.
- **Sign-in first, play when open:** signing in works even while the server is closed. A green **HAZIR** (ready) button then waits; it starts the game once the server is open. "Hesap değiştir" switches accounts, and the session ends when the launcher closes.
- **Connection guard:** closes the game when the connection drops, when a single-player world starts or when nobody joins within 150 seconds, then comes back and says why.
- **Island-block window:** jagged see-through edges, a logo that builds itself from blocks, background video and original looping music.
- **Separate game folder:** uses `.sambasmp`, so your normal Minecraft stays untouched.
- **Single-file build:** `build.bat` creates one `.exe` with PyInstaller.

## Installation

Requires Windows and Python 3. You need to own Minecraft: Java Edition.

```bash
git clone https://github.com/EOzelkara/samba-launcher.git
cd samba-launcher
python -m pip install -r requirements.txt
```

## Usage

Run the launcher, sign in with the user name and password of your website account (**GİRİŞ YAP**), then press **HAZIR** to start the game.

```bash
python samba_launcher.py
```

To build the `.exe`, run `build.bat`. To include a background video, pass its path, or several clips in order: they are joined with pixelate transitions into a seamless loop, re-encoded without sound at 960x544. The original files are not changed.

```bash
build.bat "C:\path\to\backroundvideo.mp4"
build.bat "C:\path\a.mp4" "C:\path\b.mp4" "C:\path\c.mp4"
```

## Project structure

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

## Known limitations

- The account check happens only in the launcher. It does not protect the server; the in-game `/login` password is separate.
- There is no Microsoft sign-in and no ownership check. The game starts with an offline name, so it only works on offline-mode servers.
- The connection guard runs on the player's computer and is not a security measure.
- IPv6 addresses cannot be typed into the address box.
- The `.exe` is not code-signed, so Windows SmartScreen may warn about it.
- Windows only. The interface is in Turkish.

## Credits

Made by Efe. AI tools were used for the code, the design, the music and the documentation. The music was composed in code for this launcher. Fonts: [Jersey 15](yazi/OFL-Jersey15.txt) and [Hanken Grotesk](yazi/OFL-HankenGrotesk.txt) (SIL OFL). Block textures are drawn in code; no Mojang textures are copied. Not affiliated with Mojang or Microsoft.

## License

Released under the [MIT License](LICENSE).
