<h1 align="center">Samba Launcher</h1>

<p align="center">Un lanzador de Minecraft propio para el servidor SambaSMP.</p>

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

Samba Launcher descarga la versión correcta de Minecraft, la inicia y lleva al jugador directamente al servidor SambaSMP. La ventana está hecha con PyQt5.

## Funciones

- **Inicio con un clic:** instala Minecraft 1.21.11 y entra en el servidor.
- **Carpeta separada:** usa `.sambasmp`, sin tocar tu Minecraft normal.
- **Vigilante de conexión:** cierra el juego si se pierde la conexión, si se abre un mundo individual o si nadie entra en 150 segundos.
- **Pantalla de carga propia:** cambia el logotipo en una copia de la versión, no en el original.
- **Fondo de vídeo:** reproduce un vídeo opcional con sonido.
- **Un solo archivo:** `build.bat` crea un `.exe` con PyInstaller.

## Instalación

Requiere Windows y Python 3. Debes tener Minecraft: Java Edition.

```bash
git clone https://github.com/EOzelkara/samba-launcher.git
cd samba-launcher
python -m pip install -r requirements.txt
```

## Uso

Abre el lanzador, escribe un nombre de jugador y pulsa el botón de inicio.

```bash
python samba_launcher.py
```

Para usar un fondo de vídeo, coloca tu propio `backroundvideo.mp4` junto al script. La dirección del servidor se define en `SERVER_IP`, al principio de `samba_launcher.py`.

## Estructura del proyecto

```text
samba_launcher.py
build.bat
requirements.txt
samba.png
docs/
```

## Limitaciones conocidas

- **El campo de contraseña aún no se usa:** no se comprueba, guarda ni envía. No escribas una contraseña real.
- No hay inicio de sesión de Microsoft ni comprobación de propiedad. El juego usa un nombre sin conexión y solo funciona en servidores en ese modo.
- La comprobación de baneos lee un archivo local y no es una medida de seguridad.
- El juego siempre recibe 4 GB de memoria.
- La interfaz está en turco.

## Créditos

Creado por Efe. Se usaron herramientas de IA al preparar el proyecto y su documentación. Sin relación con Mojang ni Microsoft.

## Licencia

Publicado bajo la [licencia MIT](LICENSE).

---

<sub>Esta traducción se hizo de forma automática.</sub>
