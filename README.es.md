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
  <img src="docs/launcher.png" alt="Ventana principal de Samba Launcher" width="800">
</p>

Samba Launcher inicia sesión con tu cuenta de la web de SambaSMP, instala la versión correcta de Minecraft y te lleva directamente al servidor. La ventana está hecha con PyQt5 y parece un bloque recortado de una isla flotante de Minecraft.

## Características

- **Estado del servidor:** muestra abierto (con número de jugadores), cerrado o sin internet. No inicia el juego mientras el servidor esté cerrado.
- **Cuadro de dirección:** si la dirección cambia, escribe `nombre` o `nombre:puerto`; un botón restaura la predeterminada.
- **Cuenta de la web:** el nombre de jugador viene de la cuenta. La contraseña solo se envía al servidor de cuentas y nunca se guarda.
- **Primero sesión, jugar cuando abra:** puedes iniciar sesión aunque el servidor esté cerrado. Después espera un botón verde **HAZIR** (listo), que inicia el juego cuando el servidor está abierto. «Hesap değiştir» cambia de cuenta y la sesión termina al cerrar el lanzador.
- **Vigilante de conexión:** cierra el juego si se corta la conexión, si se abre un mundo de un jugador o si nadie entra en 150 segundos; después vuelve y explica el motivo.
- **Ventana de bloque de isla:** bordes transparentes e irregulares, un logotipo que se arma con bloques, vídeo de fondo y música original en bucle.
- **Carpeta de juego separada:** usa `.sambasmp`, tu Minecraft normal no se toca.
- **Un solo archivo:** `build.bat` genera un `.exe` con PyInstaller.

## Instalación

Requiere Windows y Python 3. Debes poseer Minecraft: Java Edition.

```bash
git clone https://github.com/EOzelkara/samba-launcher.git
cd samba-launcher
python -m pip install -r requirements.txt
```

## Uso

Ejecuta el lanzador, inicia sesión con el usuario y la contraseña de tu cuenta de la web (**GİRİŞ YAP**) y pulsa **HAZIR** para empezar a jugar.

```bash
python samba_launcher.py
```

Para generar el `.exe`, ejecuta `build.bat`. Para incluir un vídeo de fondo, indica su ruta o varios clips en orden: se unen con transiciones pixeladas en un bucle sin cortes y se recodifican sin sonido a 960x544. Los archivos originales no cambian.

```bash
build.bat "C:\path\to\backroundvideo.mp4"
build.bat "C:\path\a.mp4" "C:\path\b.mp4" "C:\path\c.mp4"
```

## Estructura del proyecto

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

## Limitaciones conocidas

- La comprobación de la cuenta solo ocurre en el lanzador. No protege el servidor; la contraseña `/login` del juego es distinta.
- No hay inicio de sesión de Microsoft ni comprobación de propiedad. El juego empieza con un nombre sin conexión, así que solo funciona en servidores en modo offline.
- El vigilante de conexión se ejecuta en el equipo del jugador y no es una medida de seguridad.
- No se pueden escribir direcciones IPv6 en el cuadro.
- El `.exe` no está firmado, por lo que Windows SmartScreen puede avisar.
- Solo Windows. La interfaz está en turco.

## Créditos

Creado por Efe. Se usaron herramientas de IA para el código, el diseño, la música y la documentación. La música se compuso en código para este lanzador. Fuentes: [Jersey 15](yazi/OFL-Jersey15.txt) y [Hanken Grotesk](yazi/OFL-HankenGrotesk.txt) (SIL OFL). Las texturas de bloques se dibujan por código; no se copian texturas de Mojang. Sin afiliación con Mojang ni Microsoft.

## Licencia

Publicado bajo la [licencia MIT](LICENSE).

---

<sub>Esta traducción se generó automáticamente.</sub>
