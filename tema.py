"""Görünüm: renkler, yazı tipleri, blok silueti, düğme, panel ve canlı logo."""
import math
import os
import random

from PyQt5.QtCore import QElapsedTimer, QRect, QRectF, Qt, QTimer
from PyQt5.QtGui import QColor, QFont, QFontDatabase, QFontMetrics, QImage, QPainter, QPixmap
from PyQt5.QtWidgets import QAbstractButton, QWidget

# ---------- renkler (tek yer) ----------
GECE = "#1C0E0A"
PANEL = "#2E1912"
YAZI = "#FBE9D2"
SOLUK = "#D9BFA3"
VURGU = "#F07A1E"
ALTIN = "#F4B740"
YOSUN = "#47682C"
HATA = "#FFB4A4"
CIMEN_ACIK = "#8FBF4A"
# HAZIR düğmesi: yeşil yüz, koyu yuvada açık yeşil tik
HAZIR_YUZ, HAZIR_UZERI = "#3F7D22", "#498F29"
HAZIR_ACIK, HAZIR_KOYU = "#7FC24C", "#1F3F10"
HAZIR_YUVA, TIK = "#17300C", "#A6E85A"
ALTIN_ACIK, ALTIN_KOYU = "#FFE08A", "#B97F1E"
# imza tabelası: taş
TAS_YUZ, TAS_ACIK, TAS_KOYU = "#35302D", "#6E6A66", "#161210"

# 8 px ızgara; bütün yerleşim mantıksal piksel
HUCRE = 8
GEN, YUK = 1040, 704
VIDEO = QRect(40, 80, 960, 544)

BASLIK = "Jersey 15"
GOVDE = "Hanken Grotesk"


def yazi_tiplerini_yukle(kaynak):
    for ad in ("Jersey15.ttf", "Hanken-Regular.ttf", "Hanken-Bold.ttf"):
        yol = kaynak(os.path.join("yazi", ad))
        try:
            with open(yol, "rb") as f:
                if QFontDatabase.addApplicationFontFromData(f.read()) < 0:
                    print("Yazı tipi yüklenemedi:", ad)
        except OSError as e:
            print("Yazı tipi okunamadı:", e)


def yazi(aile, boyut, kalin=False):
    f = QFont(aile)
    f.setPixelSize(boyut)
    f.setBold(kalin)
    return f


STIL = f"""
QWidget {{ font-family: "{GOVDE}"; color: {YAZI}; font-size: 13px; }}
QLineEdit {{
    background: #150A07; color: {YAZI}; font-size: 16px; padding: 0 8px; border-radius: 0;
    border: 4px solid; border-color: #070302 #5C3D2E #5C3D2E #070302;
    selection-background-color: {VURGU}; selection-color: {GECE};
}}
QLineEdit:focus {{ border-color: {ALTIN}; background: #1F100B; }}
QLineEdit[hatali="true"] {{ border-color: {HATA}; }}
QProgressBar {{ background: #150A07; border: 4px solid #070302; border-radius: 0; }}
QProgressBar::chunk {{ background: {CIMEN_ACIK}; width: 8px; margin-right: 1px; }}
QToolTip {{ background: {GECE}; color: {YAZI}; border: 4px solid #5C3D2E; padding: 4px; }}
"""


def kabartma(p, r, acik, koyu, k=4):
    """4 px blok kabartması: üst-sol açık, alt-sağ koyu."""
    p.fillRect(r.x(), r.y(), r.width(), k, acik)
    p.fillRect(r.x(), r.y(), k, r.height(), acik)
    p.fillRect(r.x(), r.bottom() + 1 - k, r.width(), k, koyu)
    p.fillRect(r.right() + 1 - k, r.y(), k, r.height(), koyu)


# ---------- ada silueti ----------
SUTUN, SATIR = GEN // HUCRE, YUK // HUCRE


def _profil(r, uzunluk, secenek, kisa, uzun):
    """Basamaklı kenar: her parça bir öncekinden farklı derinlikte."""
    cikti, onceki = [], None
    while len(cikti) < uzunluk:
        derinlik = r.choice([s for s in secenek if s != onceki])
        cikti += [derinlik] * r.randint(kisa, uzun)
        onceki = derinlik
    return cikti[:uzunluk]


def maske_uret(tohum=1121):
    """SATIR x SUTUN doluluk tablosu. Sabit tohum: her açılışta aynı ada."""
    r = random.Random(tohum)
    ust = _profil(r, SUTUN, (0, 1, 2, 3), 4, 10)
    sol = _profil(r, SATIR, (0, 1, 2, 3), 4, 9)
    sag = _profil(r, SATIR, (0, 1, 2, 3), 4, 9)
    alt = _profil(r, SUTUN, (0, 1, 2, 3, 4), 3, 7)
    for bas, en, derin in ((14, 2, 6), (41, 3, 5), (77, 2, 6), (103, 3, 5)):   # derin boşluklar
        alt[bas:bas + en] = [derin] * en
    for bas, en in ((26, 4), (60, 6), (91, 3), (116, 4)):                      # sarkan kayalar
        alt[bas:bas + en] = [0] * en
    m = [[ust[x] <= y < SATIR - alt[x] and sol[y] <= x < SUTUN - sag[y]
          for x in range(SUTUN)] for y in range(SATIR)]
    # asimetrik eksik köşe blokları
    for x0, y0, w, h in ((0, 0, 4, 4), (4, 0, 3, 2), (124, 0, 6, 2), (128, 2, 2, 3),
                         (0, 80, 5, 8), (5, 84, 4, 4), (122, 84, 8, 4), (127, 79, 3, 5)):
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                m[y][x] = False
    return m


_RENK = {
    "cimen": ("#6FA83A", "#7DB843", "#5C9230", "#8FBF4A", "#679F36"),
    "toprak": ("#6B4226", "#5B371F", "#7A4C2C", "#63401F", "#4E2F1B", "#6B4226"),
    "tas": ("#6E6A66", "#605C59", "#7C7773", "#55514F", "#68645F"),
}


def _tur(x, y, m, damla):
    ust_kenar = next(i for i in range(SATIR) if m[i][x])
    if ust_kenar <= 4 and y - ust_kenar < damla[x]:
        return "cimen"
    if y > 80 + (x * 7 % 13 > 6) + (x * 5 % 11 > 5) or (y > 78 and (x // 3 * 5) % 7 == 0):
        return "tas"
    return "toprak"


def ada_pixmap(dpr, tohum=1121):
    """Çerçeveyi ekran pikselinde, yumuşatmasız çizer; kenarlar her ölçekte keskin kalır."""
    m = maske_uret(tohum)
    r = random.Random(tohum + 1)
    pm = QPixmap(round(GEN * dpr), round(YUK * dpr))
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    px = lambda v: round(v * dpr)

    def kare(x, y, w, h, renk):
        p.fillRect(px(x), px(y), px(x + w) - px(x), px(y + h) - px(y), QColor(renk))

    damla = [r.choice((2, 2, 3, 3, 3, 4, 5)) for _ in range(SUTUN)]
    dolu = lambda x, y: 0 <= x < SUTUN and 0 <= y < SATIR and m[y][x]
    for y in range(SATIR):
        for x in range(SUTUN):
            if not m[y][x]:
                continue
            tur = _tur(x, y, m, damla)
            X, Y = x * HUCRE, y * HUCRE
            kare(X, Y, HUCRE, HUCRE, r.choice(_RENK[tur]))
            if tur == "tas" and r.random() < 0.03:
                kare(X, Y, 4, 4, r.choice((ALTIN, "#7FD4D0", "#D8D2CC")))
            # açıkta kalan kenarlara 4 px kabartma
            if not dolu(x, y - 1):
                kare(X, Y, HUCRE, 4, "#B4E06A" if tur == "cimen" else "#9A6B45")
            if not dolu(x - 1, y):
                kare(X, Y, 4, HUCRE, "#A6D45E" if tur == "cimen" else ("#98938E" if tur == "tas" else "#8E603C"))
            if not dolu(x, y + 1):
                kare(X, Y + 4, HUCRE, 4, "#1E1009")
            if not dolu(x + 1, y):
                kare(X + 4, Y, 4, HUCRE, "#2A170D")
    # video yuvası: içe gömük çerçeve
    v = VIDEO.adjusted(-8, -8, 8, 8)
    kare(v.x(), v.y(), v.width(), v.height(), "#1E1009")
    kare(v.x(), v.y() + v.height() - 4, v.width(), 4, "#9A6B45")
    kare(v.x() + v.width() - 4, v.y(), 4, v.height(), "#8E603C")
    kare(VIDEO.x(), VIDEO.y(), VIDEO.width(), VIDEO.height(), GECE)
    p.end()
    pm.setDevicePixelRatio(dpr)
    return pm


# ---------- panel ----------
def panel_ciz(p, r, yuz=PANEL):
    """Köşeleri 4 px çentikli, kabartmalı opak blok panel."""
    p.fillRect(r.adjusted(4, 0, -4, 0), QColor("#0B0503"))
    p.fillRect(r.adjusted(0, 4, 0, -4), QColor("#0B0503"))
    ic = r.adjusted(4, 4, -4, -4)
    p.fillRect(ic, QColor(yuz))
    kabartma(p, ic, QColor("#5C3D2E"), QColor("#170B07"))


class Panel(QWidget):
    def paintEvent(self, _):
        panel_ciz(QPainter(self), self.rect())


class Tabela(QWidget):
    """Üstteki tahta tabela."""
    def __init__(self, metin, parent):
        super().__init__(parent)
        self.metin = metin
        self.setAttribute(Qt.WA_TransparentForMouseEvents)

    def paintEvent(self, _):
        p = QPainter(self)
        r = self.rect()
        panel_ciz(p, r, "#A8763F")
        ic = r.adjusted(8, 8, -8, -8)
        for y in range(ic.y() + 8, ic.bottom(), 12):
            p.fillRect(ic.x(), y, ic.width(), 2, QColor("#96672F"))
        for x in (ic.x() + 2, ic.right() - 5):
            p.fillRect(x, r.center().y() - 1, 4, 4, QColor("#3A2410"))
        p.setFont(yazi(BASLIK, 30))
        p.setPen(QColor("#D9A862"))
        p.drawText(r.translated(2, 2), Qt.AlignCenter, self.metin)
        p.setPen(QColor(GECE))
        p.drawText(r, Qt.AlignCenter, self.metin)


# ---------- düğme ----------
class BlokDugme(QAbstractButton):
    TURLER = {     # yüz, üzerinde, açık kenar, koyu kenar, yazı
        "ana": (VURGU, "#FF9136", "#FFB36B", "#9A4708", GECE),
        "ikincil": (YOSUN, "#557D35", "#7FA85A", "#24381A", YAZI),
        "tas": ("#4A3328", "#5C4134", "#7A5A49", "#1C100B", YAZI),
        "tehlike": ("#4A3328", "#9B2C20", "#7A5A49", "#1C100B", YAZI),
        "hazir": (HAZIR_YUZ, HAZIR_UZERI, HAZIR_ACIK, HAZIR_KOYU, "#FFFFF2"),
    }

    def __init__(self, metin, parent, tur="ana", boyut=22, ikon=None):
        super().__init__(parent)
        self.setText(metin)
        self.tur, self.boyut, self.ikon = tur, boyut, ikon
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setAttribute(Qt.WA_Hover)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            self.click()
        else:
            super().keyPressEvent(event)

    def paintEvent(self, _):
        p = QPainter(self)
        yuz, ustunde, acik, koyu, renk = self.TURLER[self.tur]
        if not self.isEnabled():
            yuz, acik, koyu, renk = "#4C3A31", "#67524A", "#241712", SOLUK
        elif self.underMouse():
            yuz = ustunde
        r = self.rect()
        p.fillRect(r.adjusted(4, 0, -4, 0), QColor("#0B0503"))
        p.fillRect(r.adjusted(0, 4, 0, -4), QColor("#0B0503"))
        ic = r.adjusted(4, 4, -4, -4)
        p.fillRect(ic, QColor(yuz))
        basili = self.isDown()
        kabartma(p, ic, QColor(koyu if basili else acik), QColor(acik if basili else koyu))
        if self.hasFocus():
            # dış hat altın, koyu zeminde de turuncu düğmede de seçilir
            kabartma(p, r, QColor(YAZI), QColor(YAZI))
        kay = 2 if basili else 0
        if self.ikon == "tik":
            self._tik_ciz(p, r, kay, QColor(renk))
            return
        if self.ikon:
            self._ikon_ciz(p, r.center().x() - 7 + kay, r.center().y() - 7 + kay, QColor(renk))
            return
        p.setPen(QColor(renk))
        p.setFont(yazi(BASLIK, self.boyut))
        p.drawText(r.translated(kay, kay - 1), Qt.AlignCenter, self.text())

    def _tik_ciz(self, p, r, kay, renk):
        """Koyu yuvada pikselli yeşil tik, yanında yazı; ikisi birlikte ortalanır."""
        yazi_tipi = yazi(BASLIK, self.boyut)
        genislik = QFontMetrics(yazi_tipi).horizontalAdvance(self.text())
        yuva, bosluk = 48, 16
        x = r.center().x() - (yuva + bosluk + genislik) // 2 + kay
        y = r.center().y() - yuva // 2 + kay + 1
        p.fillRect(x + 4, y, yuva - 8, yuva, QColor(HAZIR_YUVA))
        p.fillRect(x, y + 4, yuva, yuva - 8, QColor(HAZIR_YUVA))
        # tik: 4 px karelerden, 9 sütun; her sütunda (üst satır, yükseklik)
        for sutun, (ust, boy) in enumerate(((3, 2), (4, 2), (5, 2), (4, 3), (3, 2), (2, 2), (1, 2), (0, 2), (0, 1))):
            p.fillRect(x + 6 + sutun * 4, y + 10 + ust * 4, 4, boy * 4, QColor(TIK))
        p.setFont(yazi_tipi)
        kutu = QRect(x + yuva + bosluk, r.y() + kay - 1, genislik + 8, r.height())
        p.setPen(QColor(HAZIR_KOYU))
        p.drawText(kutu.translated(2, 2), Qt.AlignVCenter | Qt.AlignLeft, self.text())
        p.setPen(renk)
        p.drawText(kutu, Qt.AlignVCenter | Qt.AlignLeft, self.text())

    def _ikon_ciz(self, p, x, y, renk):
        if self.ikon == "kucult":
            p.fillRect(x, y + 12, 16, 4, renk)
        else:                                  # kapat: 4 px karelerden çarpı
            for i in range(4):
                p.fillRect(x + i * 4, y + i * 4, 4, 4, renk)
                p.fillRect(x + 12 - i * 4, y + i * 4, 4, 4, renk)


# ---------- ödül tacı ve imza ----------
class Tac(QWidget):
    """Girişten sonra görünen durağan pikselli altın taç ve birkaç yıldız."""
    DESEN = (   # a: açık altın, g: altın, k: koyu altın, t: turkuaz taş, v: turuncu taş
        "......a......",
        ".....aag.....",
        "a....agg....a",
        "aa..aaggg..ag",
        "aga.agggg.agk",
        "aggaggggggggk",
        "aggggggggggkk",
        "agvggtttggvkk",
        "aggggtttggggk",
        "kkkkkkkkkkkkk",
    )
    RENK = {"a": ALTIN_ACIK, "g": ALTIN, "k": ALTIN_KOYU, "t": "#7FD4D0", "v": VURGU}
    YILDIZLAR = ((-104, 28, ALTIN), (-84, 84, ALTIN_KOYU), (100, 16, ALTIN_ACIK), (84, 72, ALTIN))

    def paintEvent(self, _):
        p = QPainter(self)
        hucre = 8
        x0 = (self.width() - len(self.DESEN[0]) * hucre) // 2
        y0 = (self.height() - len(self.DESEN) * hucre) // 2
        for kayma, renk in ((4, GECE), (0, None)):      # önce 4 px gölge, sonra taç
            for y, satir in enumerate(self.DESEN):
                for x, c in enumerate(satir):
                    if c in self.RENK:
                        p.fillRect(x0 + x * hucre + kayma, y0 + y * hucre + kayma, hucre, hucre,
                                   QColor(renk or self.RENK[c]))
        for dx, dy, renk in self.YILDIZLAR:          # artı biçiminde 4 px pikseller
            x, y = self.width() // 2 + dx - 2, y0 + dy
            p.fillRect(x - 4, y, 12, 4, QColor(renk))
            p.fillRect(x, y - 4, 4, 12, QColor(renk))


class Imza(QWidget):
    """Alt şeritteki küçük taş tabela: Developer | nick."""
    def __init__(self, etiket, nick, parent):
        super().__init__(parent)
        self.etiket, self.nick = etiket, nick
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAccessibleName(f"{etiket} {nick}")

    def paintEvent(self, _):
        p = QPainter(self)
        r = self.rect()
        p.fillRect(r.adjusted(4, 0, -4, 0), QColor("#0B0503"))
        p.fillRect(r.adjusted(0, 4, 0, -4), QColor("#0B0503"))
        ic = r.adjusted(4, 4, -4, -4)
        p.fillRect(ic, QColor(TAS_YUZ))
        kabartma(p, ic, QColor(TAS_ACIK), QColor(TAS_KOYU))
        yazi_alani = r.adjusted(16, -1, -16, -1)
        p.setFont(yazi(BASLIK, 20))
        p.setPen(QColor(SOLUK))
        p.drawText(yazi_alani, Qt.AlignVCenter | Qt.AlignLeft, self.etiket)
        p.setFont(yazi(BASLIK, 26))
        p.setPen(QColor(ALTIN))
        p.drawText(yazi_alani, Qt.AlignVCenter | Qt.AlignRight, self.nick)


# ---------- canlı logo ----------
def animasyon_acik_mi():
    """Windows 'Animasyon efektleri' kapalıysa False."""
    if os.name != "nt":
        return True
    import ctypes
    deger = ctypes.c_int(1)
    if not ctypes.windll.user32.SystemParametersInfoW(0x1042, 0, ctypes.byref(deger), 0):
        return True
    return bool(deger.value)


class CanliLogo(QWidget):
    """Logo bloklarla kurulur, sarsılır, kor saçar; sonra 4 px salınır ve ara ara parıldar."""
    BOYUT = 288
    PARCA = 20
    KURULUM = 1.2
    PARILTI_ARALIGI = 7.0

    def __init__(self, yol, parent, hareketli=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.hareketli = animasyon_acik_mi() if hareketli is None else hareketli
        self.kaynak = QImage(yol)
        self.logo = None
        self.parcalar = []
        self.merkez_y = self.BOYUT // 2
        self.gecen = 0.0 if self.hareketli else 99.0
        self._son_cizim = None
        self.saat = QElapsedTimer()
        self.zamanlayici = QTimer(self)
        self.zamanlayici.timeout.connect(self._adim)

    def _hazirla(self):
        dpr = self.devicePixelRatioF()
        if self.kaynak.isNull() or (self.logo and self.logo.devicePixelRatio() == dpr):
            return
        img = self.kaynak
        # boş kenarları at
        kucuk = img.scaled(img.width() // 8, img.height() // 8).convertToFormat(QImage.Format_ARGB32)
        xs = [x for y in range(kucuk.height()) for x in range(kucuk.width()) if kucuk.pixel(x, y) >> 24 > 24]
        ys = [y for y in range(kucuk.height()) for x in range(kucuk.width()) if kucuk.pixel(x, y) >> 24 > 24]
        if xs:
            img = img.copy(min(xs) * 8, min(ys) * 8, (max(xs) - min(xs) + 1) * 8, (max(ys) - min(ys) + 1) * 8)
        kenar = round(self.BOYUT * dpr)
        olcekli = img.scaled(kenar, kenar, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.logo = QPixmap.fromImage(olcekli)
        self.logo.setDevicePixelRatio(dpr)
        r = random.Random(7)
        self.parcalar = []
        adim = self.PARCA
        w, h = olcekli.width() / dpr, olcekli.height() / dpr
        for gy in range(math.ceil(h / adim)):
            for gx in range(math.ceil(w / adim)):
                x0, y0 = round(gx * adim * dpr), round(gy * adim * dpr)
                x1 = min(olcekli.width(), round((gx + 1) * adim * dpr))
                y1 = min(olcekli.height(), round((gy + 1) * adim * dpr))
                parca = olcekli.copy(x0, y0, x1 - x0, y1 - y0)
                if not any(parca.pixel(x, y) >> 24 > 24
                           for x in range(0, parca.width(), 3) for y in range(0, parca.height(), 3)):
                    continue
                aci, uzak = r.uniform(0, 2 * math.pi), r.uniform(140, 300)
                pm = QPixmap.fromImage(parca)
                pm.setDevicePixelRatio(dpr)
                self.parcalar.append((pm, x0 / dpr, y0 / dpr, math.cos(aci) * uzak,
                                      math.sin(aci) * uzak, r.uniform(0, 0.35)))
        self.korlar = [(r.uniform(-130, 130), r.uniform(40, 140), r.uniform(-90, 90), r.uniform(-150, -40),
                        r.choice((4, 4, 8)), r.choice((ALTIN, VURGU, "#FFDD8A"))) for _ in range(18)]

    # ---- zamanlayıcı: yalnız görünürken ----
    def baslat(self):
        if self.hareketli and not self.zamanlayici.isActive():
            self.saat.start()
            self.zamanlayici.start(16)

    def durdur(self):
        self.zamanlayici.stop()

    def showEvent(self, e):
        self.baslat()
        super().showEvent(e)

    def hideEvent(self, e):
        self.durdur()
        super().hideEvent(e)

    def _adim(self):
        self.gecen += min(0.1, self.saat.restart() / 1000)
        if self.gecen > self.KURULUM + 1.0:
            self.zamanlayici.setInterval(40)
            durum = (self._salinim(), self._parilti_konumu())
            if durum == self._son_cizim:
                return
            self._son_cizim = durum
        self.update()

    def _salinim(self):
        if not self.hareketli or self.gecen < self.KURULUM + 0.3:
            return 0
        return round(math.sin((self.gecen - self.KURULUM) * 2 * math.pi / 5)) * 4

    def _parilti_konumu(self):
        if not self.hareketli:
            return None
        t = (self.gecen - self.KURULUM - 2.0) % self.PARILTI_ARALIGI
        if self.gecen < self.KURULUM + 2.0 or t > 0.7:
            return None
        return round(t / 0.7 * 80) * 8 - 64

    def paintEvent(self, _):
        self._hazirla()
        if not self.logo:
            return
        p = QPainter(self)
        dpr = self.logo.devicePixelRatio()
        w, h = self.logo.width() / dpr, self.logo.height() / dpr
        x0 = round((self.width() - w) / 2)
        y0 = round(self.merkez_y - h / 2)
        t = self.gecen
        if t < self.KURULUM:
            for pm, x, y, dx, dy, gecikme in self.parcalar:
                k = min(1.0, max(0.0, (t - gecikme) / (self.KURULUM - 0.35)))
                if k <= 0:
                    continue
                kalan = (1 - k) ** 3
                p.setOpacity(min(1.0, k * 3))
                p.drawPixmap(QRectF(x0 + x + round(dx * kalan / 4) * 4, y0 + y + round(dy * kalan / 4) * 4,
                                    pm.width() / dpr, pm.height() / dpr), pm, QRectF(pm.rect()))
            return
        sars = 0
        if self.hareketli and t < self.KURULUM + 0.25:
            sars = 4 if int((t - self.KURULUM) / 0.04) % 2 == 0 else -4
        resim = self.logo
        konum = self._parilti_konumu()
        if konum is not None:               # pikselli çapraz parıltı, yalnız logonun üstünde
            resim = QPixmap(self.logo)
            q = QPainter(resim)
            q.setCompositionMode(QPainter.CompositionMode_SourceAtop)
            for y in range(0, int(h) + 8, 8):
                q.fillRect(konum - y // 2 // 8 * 8 + 64, y, 24, 8, QColor(255, 244, 214, 130))
                q.fillRect(konum - y // 2 // 8 * 8 + 32, y, 8, 8, QColor(255, 244, 214, 90))
            q.end()
        p.drawPixmap(x0 + sars, y0 + self._salinim(), resim)
        k = t - self.KURULUM
        if self.hareketli and k < 0.9:
            p.setOpacity(1 - k / 0.9)
            for x, y, vx, vy, boy, renk in self.korlar:
                p.fillRect(round((self.width() / 2 + x + vx * k) / 4) * 4,
                           round((self.merkez_y + y + vy * k + 260 * k * k) / 4) * 4, boy, boy, QColor(renk))
