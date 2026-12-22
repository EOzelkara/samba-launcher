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
  <img src="docs/launcher.png" alt="Hauptfenster von Samba Launcher" width="800">
</p>

Samba Launcher meldet dich mit deinem Konto der SambaSMP-Website an, installiert die passende Minecraft-Version und bringt dich direkt auf den Server. Das Fenster ist mit PyQt5 gebaut und sieht aus wie ein Block aus einer schwebenden Minecraft-Insel.

## Funktionen

- **Serverstatus:** zeigt offen (mit Spielerzahl), geschlossen oder kein Internet. Solange der Server geschlossen ist, startet das Spiel nicht.
- **Feld für die Serveradresse:** bei geänderter Adresse `name` oder `name:port` eingeben; ein Knopf stellt den Standard wieder her.
- **Website-Konto:** der Spielername kommt aus dem Konto. Das Passwort geht nur an den Kontoserver und wird nie gespeichert.
- **Erst anmelden, spielen wenn offen:** die Anmeldung klappt auch bei geschlossenem Server. Danach wartet ein grüner **HAZIR**-Knopf (bereit), der das Spiel startet, sobald der Server offen ist. „Hesap değiştir“ wechselt das Konto; die Sitzung endet mit dem Launcher.
- **Verbindungswächter:** schließt das Spiel, wenn die Verbindung abbricht, eine Einzelspielerwelt startet oder nach 150 Sekunden niemand beigetreten ist, kehrt zurück und nennt den Grund.
- **Inselblock-Fenster:** gezackte durchsichtige Ränder, ein Logo, das sich aus Blöcken zusammensetzt, Videohintergrund und eigene Musik in Schleife.
- **Eigener Spielordner:** verwendet `.sambasmp`, das normale Minecraft bleibt unberührt.
- **Einzeldatei:** `build.bat` erstellt mit PyInstaller eine `.exe`.

## Installation

Benötigt Windows und Python 3. Du musst Minecraft: Java Edition besitzen.

```bash
git clone https://github.com/EOzelkara/samba-launcher.git
cd samba-launcher
python -m pip install -r requirements.txt
```

## Verwendung

Launcher starten, mit Benutzernamen und Passwort des Website-Kontos anmelden (**GİRİŞ YAP**), dann zum Starten des Spiels **HAZIR** drücken.

```bash
python samba_launcher.py
```

Zum Erstellen der `.exe` `build.bat` ausführen. Für ein Hintergrundvideo dessen Pfad oder mehrere Clips in Reihenfolge angeben: sie werden mit Pixel-Übergängen zu einer nahtlosen Schleife verbunden und ohne Ton in 960x544 neu kodiert. Die Originale bleiben unverändert.

```bash
build.bat "C:\path\to\backroundvideo.mp4"
build.bat "C:\path\a.mp4" "C:\path\b.mp4" "C:\path\c.mp4"
```

## Projektstruktur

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

## Bekannte Einschränkungen

- Die Kontoprüfung findet nur im Launcher statt. Sie schützt den Server nicht; das `/login`-Passwort im Spiel ist getrennt.
- Es gibt keine Microsoft-Anmeldung und keine Besitzprüfung. Das Spiel startet mit einem Offline-Namen und funktioniert nur auf Servern im Offline-Modus.
- Der Verbindungswächter läuft auf dem Rechner des Spielers und ist keine Sicherheitsmaßnahme.
- IPv6-Adressen können nicht in das Adressfeld eingegeben werden.
- Die `.exe` ist nicht signiert, daher kann Windows SmartScreen warnen.
- Nur Windows. Die Oberfläche ist auf Türkisch.

## Mitwirkung und Quellen

Erstellt von Efe. Für Code, Gestaltung, Musik und Dokumentation wurden KI-Werkzeuge verwendet. Die Musik wurde für diesen Launcher in Code komponiert. Schriften: [Jersey 15](yazi/OFL-Jersey15.txt) und [Hanken Grotesk](yazi/OFL-HankenGrotesk.txt) (SIL OFL). Die Blocktexturen werden im Code gezeichnet; es werden keine Mojang-Texturen kopiert. Nicht mit Mojang oder Microsoft verbunden.

## Lizenz

Veröffentlicht unter der [MIT-Lizenz](LICENSE).

---

<sub>Diese Übersetzung wurde maschinell erstellt.</sub>
