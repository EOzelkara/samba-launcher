# PyInstaller tarifi: tek dosya, penceresiz. build.bat bunu kullanır.
import os
from PyInstaller.utils.hooks import collect_dynamic_libs

veriler = [("samba.png", "."), ("muzik.wav", "."), ("yazi", "yazi")]
if os.path.exists(os.path.join("paket", "backroundvideo.mp4")):
    veriler.append((os.path.join("paket", "backroundvideo.mp4"), "."))

a = Analysis(
    ["samba_launcher.py"],
    binaries=collect_dynamic_libs("cv2"),
    datas=veriler,
    excludes=["imageio_ffmpeg", "imageio", "tkinter", "PIL", "matplotlib", "PyQt5.QtQml", "PyQt5.QtQuick",
              "PyQt5.QtMultimedia", "PyQt5.QtSvg", "PyQt5.QtWebSockets", "PyQt5.QtDBus"],
)

# Kullanılmayan Qt parçaları pakete girmesin (yazılım OpenGL, Quick/QML, çeviriler)
ATILACAK = ("opengl32sw", "d3dcompiler", "libglesv2", "libegl", "qt5quick", "qt5qml", "qt5websockets",
            "qt5svg", "qt5dbus", "qtvirtualkeyboard", "qt5virtualkeyboard", "qt5multimedia")


def gerekli(oge):
    ad = oge[0].replace("\\", "/").lower()
    return "/translations/" not in ad and not any(x in os.path.basename(ad) for x in ATILACAK)


a.binaries = [b for b in a.binaries if gerekli(b)]
a.datas = [d for d in a.datas if gerekli(d)]

pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name="SambaLauncher", console=False, upx=False,
          icon="samba.ico" if os.path.exists("samba.ico") else None)
