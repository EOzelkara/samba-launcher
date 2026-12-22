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

Samba Launcher downloads the right Minecraft version, starts it and takes the player straight to the SambaSMP server. The window is built with PyQt5.

## Features

- **One-click start:** installs Minecraft 1.21.11 and joins the server.
- **Separate game folder:** uses `.sambasmp`, so your normal Minecraft stays untouched.
- **Connection guard:** closes the game when the server connection drops, when a single-player world starts or when nobody joins within 150 seconds.
- **Custom loading screen:** changes the logo in a copy of the game version, not in the original.
- **Video background:** plays an optional video with sound.
- **Single-file build:** `build.bat` creates an `.exe` with PyInstaller.

## Installation

Requires Windows and Python 3. You need to own Minecraft: Java Edition.

```bash
git clone https://github.com/EOzelkara/samba-launcher.git
cd samba-launcher
python -m pip install -r requirements.txt
```

## Usage

Run the launcher, type a player name and press the start button.

```bash
python samba_launcher.py
```

For a video background, put your own `backroundvideo.mp4` next to the script. The server address is set with `SERVER_IP` at the top of `samba_launcher.py`.

## Project structure

```text
samba_launcher.py
build.bat
requirements.txt
samba.png
docs/
```

## Known limitations

- **The password field is not used yet:** it is not checked, stored or sent. Do not type a real password.
- There is no Microsoft sign-in and no ownership check. The game starts with an offline name, so it only works on offline-mode servers.
- The ban check reads a local file and is not a security measure.
- The game always gets 4 GB of memory.
- The interface is in Turkish.

## Credits

Made by Efe. AI tools were used while preparing the project and its documentation. Not affiliated with Mojang or Microsoft.

## License

Released under the [MIT License](LICENSE).
