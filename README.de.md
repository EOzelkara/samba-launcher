<h1 align="center">Samba Launcher</h1>

<p align="center">Ein eigener Minecraft-Launcher für den SambaSMP-Server.</p>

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

Samba Launcher lädt die passende Minecraft-Version, startet sie und bringt Spieler direkt auf den SambaSMP-Server. Das Fenster ist mit PyQt5 gebaut.

## Funktionen

- **Start mit einem Klick:** installiert Minecraft 1.21.11 und verbindet mit dem Server.
- **Eigener Spielordner:** verwendet `.sambasmp`, das normale Minecraft bleibt unberührt.
- **Verbindungswächter:** schließt das Spiel, wenn die Verbindung abbricht, eine Einzelspielerwelt startet oder nach 150 Sekunden niemand beigetreten ist.
- **Eigener Ladebildschirm:** ändert das Logo in einer Kopie der Spielversion, nicht im Original.
- **Videohintergrund:** spielt ein optionales Video mit Ton.
- **Einzeldatei:** `build.bat` erstellt mit PyInstaller eine `.exe`.

## Installation

Benötigt Windows und Python 3. Du musst Minecraft: Java Edition besitzen.

```bash
git clone https://github.com/EOzelkara/samba-launcher.git
cd samba-launcher
python -m pip install -r requirements.txt
```

## Verwendung

Launcher starten, Spielernamen eingeben und die Startschaltfläche drücken.

```bash
python samba_launcher.py
```

Für einen Videohintergrund eine eigene `backroundvideo.mp4` neben das Skript legen. Die Serveradresse steht als `SERVER_IP` am Anfang von `samba_launcher.py`.

## Projektstruktur

```text
samba_launcher.py
build.bat
requirements.txt
samba.png
docs/
```

## Bekannte Einschränkungen

- **Das Passwortfeld wird noch nicht verwendet:** Es wird weder geprüft noch gespeichert noch gesendet. Kein echtes Passwort eingeben.
- Es gibt keine Microsoft-Anmeldung und keine Besitzprüfung. Das Spiel startet mit einem Offline-Namen und funktioniert nur auf Servern im Offline-Modus.
- Die Bannprüfung liest eine lokale Datei und ist keine Sicherheitsmaßnahme.
- Das Spiel erhält immer 4 GB Arbeitsspeicher.
- Die Oberfläche ist auf Türkisch.

## Mitwirkung und Quellen

Erstellt von Efe. Bei der Vorbereitung des Projekts und der Dokumentation wurden KI-Werkzeuge verwendet. Nicht mit Mojang oder Microsoft verbunden.

## Lizenz

Veröffentlicht unter der [MIT-Lizenz](LICENSE).

---

<sub>Diese Übersetzung wurde maschinell erstellt.</sub>
