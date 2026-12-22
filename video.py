"""Arka plan videosu: OpenCV ile ayrı iş parçacığında okunur (Qt oynatıcısı Windows'ta codec sorunu çıkarıyordu)."""
import os
import shutil
import sys
import threading
import time

from PyQt5.QtCore import QObject, QRect, pyqtSignal
from PyQt5.QtGui import QColor, QImage, QPainter
from PyQt5.QtWidgets import QWidget

from tema import GECE

# numpy'nin OpenBLAS'ı her çekirdek için bellek ayırır (20 çekirdekte ~600 MB); burada gerekmiyor.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
try:
    import cv2
    import numpy as np
except ImportError:
    cv2 = np = None

VIDEO_UZANTILARI = (".mp4", ".mov", ".avi", ".wmv", ".mkv", ".webm", ".m4v")
VIDEO_ADLARI = ("backroundvideo", "backgroundvideo")
UST_ORAN = 0.69     # karenin alt kısmındaki gömülü yazı ve logo gösterilmez (launcher kendi logosunu çiziyor)


def videoyu_bul():
    klasorler = [getattr(sys, "_MEIPASS", None), os.path.dirname(os.path.abspath(__file__)),
                 os.path.dirname(os.path.abspath(sys.argv[0]))]
    for d in klasorler:
        if not d or not os.path.isdir(d):
            continue
        for fn in os.listdir(d):
            govde, uzanti = os.path.splitext(fn)
            if govde.lower() in VIDEO_ADLARI and uzanti.lower() in VIDEO_UZANTILARI:
                return os.path.join(d, fn)
    return None


def guvenli_yol(p):
    """OpenCV, Windows'ta klasör adında Türkçe harf olunca videoyu açamayabiliyor.
    Yolda ASCII olmayan karakter varsa videoyu güvenli bir klasöre kopyalar."""
    if p.isascii():
        return p
    for taban in (os.environ.get("PUBLIC"), os.environ.get("SystemDrive", "C:") + "\\"):
        if not taban or not taban.isascii():
            continue
        try:
            d = os.path.join(taban, "SambaSMP")
            os.makedirs(d, exist_ok=True)
            hedef = os.path.join(d, "bgvideo" + os.path.splitext(p)[1].lower())
            if not os.path.exists(hedef) or os.path.getsize(hedef) != os.path.getsize(p):
                shutil.copyfile(p, hedef)
            return hedef
        except OSError as e:
            print("Video kopyalanamadı:", e)
    return p


class VideoView(QWidget):
    """Kareleri cihaz pikselinde birebir çizer. Video yoksa düz koyu zemin."""
    kare_geldi = pyqtSignal(QImage)

    def __init__(self, parent):
        super().__init__(parent)
        self.kare = None
        self.okuyucu = None
        self._calisiyor = None
        self._mesgul = threading.Event()
        self.kare_geldi.connect(self._al)

    def baslat(self, yol):
        if cv2 is None or not yol or self._calisiyor:
            return
        self._calisiyor = dur = threading.Event()
        self._mesgul.clear()
        dpr = self.devicePixelRatioF()
        hedef = (max(1, round(self.width() * dpr)), max(1, round(self.height() * dpr)))
        self.okuyucu = threading.Thread(target=self._oku, args=(yol, hedef, dur), daemon=True)
        self.okuyucu.start()

    def durdur(self):
        if self._calisiyor:
            self._calisiyor.set()
            self.okuyucu.join(2)
            self._calisiyor = None

    def _al(self, img):
        self.kare = img
        self.kare.setDevicePixelRatio(self.devicePixelRatioF())
        self._mesgul.clear()
        self.update()

    def _oku(self, yol, hedef, dur):
        cap = cv2.VideoCapture(guvenli_yol(yol))
        if not cap.isOpened():
            print("Video açılamadı:", yol)
            return
        fps = cap.get(cv2.CAP_PROP_FPS)
        if not fps or fps < 1 or fps > 240:
            fps = 30.0
        atla = max(0, int(round(fps / 30.0)) - 1)    # 60 fps videoda ara kareleri atla
        aralik = (atla + 1) / fps
        sonraki = time.time()
        tw, th = hedef
        while not dur.is_set():
            ok, kare = cap.read()
            if not ok:
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ok, kare = cap.read()
                if not ok:
                    break
            for _ in range(atla):
                cap.grab()
            if not self._mesgul.is_set():    # arayüz yetişemiyorsa kareyi atla, kuyruk büyümesin
                kare = kare[:int(kare.shape[0] * UST_ORAN)]
                fh, fw = kare.shape[:2]
                olcek = max(tw / fw, th / fh)
                nw, nh = max(tw, int(fw * olcek + 0.5)), max(th, int(fh * olcek + 0.5))
                kare = cv2.resize(kare, (nw, nh), interpolation=cv2.INTER_AREA if olcek < 1 else cv2.INTER_LINEAR)
                x0, y0 = (nw - tw) // 2, (nh - th) // 2
                rgb = np.ascontiguousarray(cv2.cvtColor(kare[y0:y0 + th, x0:x0 + tw], cv2.COLOR_BGR2RGB))
                img = QImage(rgb.data, tw, th, 3 * tw, QImage.Format_RGB888).copy()
                self._mesgul.set()
                try:
                    self.kare_geldi.emit(img)
                except RuntimeError as e:    # pencere kapanmış
                    print("Video durdu:", e)
                    break
            sonraki += aralik
            bekle = sonraki - time.time()
            if bekle > 0:
                dur.wait(bekle)
            else:
                sonraki = time.time()
        cap.release()

    def paintEvent(self, _):
        p = QPainter(self)
        if self.kare is None:
            p.fillRect(self.rect(), QColor(GECE))
            return
        p.drawImage(QRect(0, 0, self.width(), self.height()), self.kare)
        p.fillRect(self.rect(), QColor(28, 14, 10, 70))     # video panellerle yarışmasın
