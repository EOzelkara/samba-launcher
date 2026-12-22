"""Samba Launcher: SambaSMP sunucusu için Minecraft başlatıcısı."""
import os
import subprocess
import sys
import threading

from PyQt5.QtCore import QObject, QPoint, QTimer, Qt, QUrl, pyqtSignal
from PyQt5.QtGui import QDesktopServices, QFontMetrics, QGuiApplication, QIcon, QPainter, QColor
from PyQt5.QtWidgets import QApplication, QLabel, QLineEdit, QProgressBar, QWidget

import ayar
import hesap
import oyun
import sunucu
import tema
import video
from sunucu import ACIK, KAPALI, SORULUYOR, YOK
from tema import BlokDugme, CanliLogo, Imza, Panel, Tabela, Tac

try:
    import winsound
except ImportError:
    winsound = None

KAYIT_SITESI = "https://playsambasmp.netlify.app"
YENILEME_MS = 30000
MUZIK = "muzik.wav"
IMZA_ALANI = (424, 640, 192, 32)    # alt şeritte, siluetin dolu kısmında


def kaynak_yolu(ad):
    taban = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(taban, ad)


class Muzik:
    """Windows'un kendi çalıcısı; kesintisiz döngü."""
    def __init__(self, yol, sessiz):
        self.yol, self.sessiz = yol, sessiz

    def cal(self):
        if winsound is None or self.sessiz or not os.path.exists(self.yol):
            return
        try:
            winsound.PlaySound(self.yol, winsound.SND_FILENAME | winsound.SND_ASYNC
                               | winsound.SND_LOOP | winsound.SND_NODEFAULT)
        except RuntimeError as e:
            print("Müzik çalınamadı:", e)

    def dur(self):
        if winsound is None:
            return
        try:
            winsound.PlaySound(None, 0)
        except RuntimeError as e:
            print("Müzik durdurulamadı:", e)


class Kopru(QObject):
    """Arka plan iş parçacığından arayüz iş parçacığında işlev çağırır."""
    cagir = pyqtSignal(object)

    def __init__(self, parent):
        super().__init__(parent)
        self.cagir.connect(lambda f: f())

    def gonder(self, f, *a):
        try:
            self.cagir.emit(lambda: f(*a))
        except RuntimeError as e:       # pencere kapanmış
            print("Arayüz kapalı:", e)

    def arka_planda(self, is_, bitince):
        """is_() sonucunu bitince(sonuc, hata) ile arayüze verir."""
        def calis():
            try:
                sonuc, hata = is_(), None
            except Exception as e:      # her hata arayüze mesaj olarak döner
                sonuc, hata = None, e
            self.gonder(bitince, sonuc, hata)
        threading.Thread(target=calis, daemon=True).start()


class SambaLauncher(QWidget):
    def __init__(self, video_yolu=None, hareketli=None):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window | Qt.WindowMinimizeButtonHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(tema.GEN, tema.YUK)
        self.setWindowTitle("Samba Launcher")
        self.setStyleSheet(tema.STIL)

        self.kopru = Kopru(self)
        ayarlar = ayar.oku()
        self.adres = ayarlar.get("sunucu") or sunucu.VARSAYILAN_ADRES
        try:
            sunucu.adres_coz(self.adres)
        except ValueError as e:
            print("Kayıtlı sunucu adresi geçersiz, varsayılan kullanılıyor:", e)
            self.adres = sunucu.VARSAYILAN_ADRES
        self.durum = sunucu.Durum(SORULUYOR)
        self.mesgul = False
        self.oyunda = False
        self.oyuncu = None          # giriş yapan oyuncu; yalnızca bellekte, launcher kapanınca biter
        self.bildirim = None        # HAZIR ekranında durum metninin yerine geçen tek seferlik not
        self.son_bilinen = None     # en son kesin sunucu durumu (soruluyor hariç)
        self.gosterildi = False
        self.kendiliginden_acildi = False
        self.bekleyenler = []
        self.cerceve = None
        self.surukle = None
        self.video_yolu = video_yolu if video_yolu is not None else video.videoyu_bul()
        self.muzik = Muzik(kaynak_yolu(MUZIK), bool(ayarlar.get("sessiz")))

        self.sorgu = sunucu.Sorgu(self)
        self.sorgu.bitti.connect(self.sorgu_bitti)
        self.yenileme = QTimer(self)
        self.yenileme.setInterval(YENILEME_MS)
        self.yenileme.timeout.connect(self.periyodik_sorgu)

        self._kur(hareketli)
        self.durum_goster()
        self.sorgula()

    # ---------- yerleşim ----------
    def _etiket(self, parent, metin, x, y, w, h, boyut=13, renk=tema.YAZI, aile=tema.GOVDE,
                kalin=False, kaydir=False):
        e = QLabel(metin, parent)
        e.setGeometry(x, y, w, h)
        e.setWordWrap(kaydir)
        e.setTextFormat(Qt.PlainText)
        e.setStyleSheet(f'color: {renk}; font-family: "{aile}"; font-size: {boyut}px; '
                        f'font-weight: {700 if kalin else 400};')
        e.setAlignment(Qt.AlignLeft | (Qt.AlignTop if kaydir else Qt.AlignVCenter))
        return e

    def _kur(self, hareketli):
        self.video = video.VideoView(self)
        self.video.setGeometry(tema.VIDEO)
        self.logo = CanliLogo(kaynak_yolu("samba.png"), self, hareketli)
        self.logo.setGeometry(40, 80, 560, 544)
        self.logo.merkez_y = 240 - 80

        Tabela("SAMBA SMP", self).setGeometry(48, 24, 248, 48)
        self.ses_dugme = BlokDugme("", self, "tas", 20)
        self.ses_dugme.setGeometry(776, 28, 120, 44)
        self.ses_dugme.clicked.connect(self.sesi_degistir)
        self.kucult_dugme = BlokDugme("", self, "tas", ikon="kucult")
        self.kucult_dugme.setGeometry(904, 28, 48, 44)
        self.kucult_dugme.clicked.connect(self.showMinimized)
        self.kapat_dugme = BlokDugme("", self, "tehlike", ikon="kapat")
        self.kapat_dugme.setGeometry(960, 28, 48, 44)
        self.kapat_dugme.clicked.connect(self.close)
        for d, ad in ((self.ses_dugme, "Sesi aç veya kapat"), (self.kucult_dugme, "Küçült"),
                      (self.kapat_dugme, "Kapat")):
            d.setAccessibleName(ad)
            d.setToolTip(ad)
        self._ses_yaz()

        # sunucu tabelası (sol alt)
        self.tabela = Panel(self)
        self.durum_kare = QLabel(self.tabela)
        self.durum_kare.setGeometry(20, 22, 16, 16)
        self.durum_baslik = self._etiket(self.tabela, "", 48, 12, 328, 36, 28, aile=tema.BASLIK)
        self.durum_adres = self._etiket(self.tabela, "", 20, 52, 356, 32, 13, tema.SOLUK)
        self.degistir_dugme = BlokDugme("Değiştir", self.tabela, "tas", 20)
        self.degistir_dugme.setGeometry(384, 24, 112, 48)
        self.degistir_dugme.clicked.connect(lambda: self.adres_kutusu(not self.adres_girdi.isVisibleTo(self)))
        self.adres_girdi = QLineEdit(self.tabela)
        self.adres_girdi.setGeometry(16, 92, 352, 44)
        self.adres_girdi.setPlaceholderText("oyun.ornek.com:25565")
        self.adres_girdi.setAccessibleName("Sunucu adresi")
        self.adres_girdi.setMaxLength(260)
        self.adres_girdi.returnPressed.connect(self.adres_kaydet)
        self.adres_girdi.textEdited.connect(lambda: self._hatali(self.adres_girdi, False))
        self.kaydet_dugme = BlokDugme("Kaydet", self.tabela, "ikincil", 20)
        self.kaydet_dugme.setGeometry(376, 92, 120, 44)
        self.kaydet_dugme.clicked.connect(self.adres_kaydet)
        self.varsayilan_dugme = BlokDugme("Varsayılana dön", self.tabela, "tas", 20)
        self.varsayilan_dugme.setGeometry(16, 144, 176, 44)
        self.varsayilan_dugme.clicked.connect(self.varsayilana_don)
        self.adres_hatasi = self._etiket(self.tabela, "", 204, 144, 292, 44, 13, tema.HATA, kaydir=True)
        self.adres_parcalari = (self.adres_girdi, self.kaydet_dugme, self.varsayilan_dugme, self.adres_hatasi)
        self.adres_kutusu(False)

        Imza("Developer", "EFXMC", self).setGeometry(*IMZA_ALANI)

        # giriş paneli (sağ): giriş formu ve girişten sonraki HAZIR görünümü aynı panelde
        panel = Panel(self)
        panel.setGeometry(600, 96, 384, 512)
        form = self.form_alani = QWidget(panel)
        form.setGeometry(0, 0, 384, 512)
        self._etiket(form, "Giriş yap", 24, 16, 336, 44, 40, tema.ALTIN, tema.BASLIK)
        ad_etiket = self._etiket(form, "Kullanıcı adı", 24, 66, 336, 20, kalin=True)
        self.ad_girdi = QLineEdit(form)
        self.ad_girdi.setGeometry(24, 90, 336, 44)
        self.ad_girdi.setMaxLength(16)
        self.ad_girdi.setPlaceholderText("Sitedeki kullanıcı adın")
        ad_etiket.setBuddy(self.ad_girdi)
        sifre_etiket = self._etiket(form, "Şifre", 24, 146, 336, 20, kalin=True)
        self.sifre_girdi = QLineEdit(form)
        self.sifre_girdi.setGeometry(24, 170, 336, 44)
        self.sifre_girdi.setEchoMode(QLineEdit.Password)
        self.sifre_girdi.setMaxLength(128)
        self.sifre_girdi.setPlaceholderText("Sitedeki şifren")
        sifre_etiket.setBuddy(self.sifre_girdi)
        for g in (self.ad_girdi, self.sifre_girdi):
            g.textEdited.connect(lambda _=None, g=g: self._hatali(g, False))
        self.giris_dugme = BlokDugme("GİRİŞ YAP", form, "ana", 30)
        self.giris_dugme.setGeometry(24, 232, 336, 56)
        self.giris_dugme.clicked.connect(self.giris_yap)
        self.ad_girdi.returnPressed.connect(self.giris_dugme.click)
        self.sifre_girdi.returnPressed.connect(self.giris_dugme.click)
        self.kayit_dugme = BlokDugme("Hesap oluştur (web sitesi)", form, "ikincil", 22)
        self.kayit_dugme.setGeometry(24, 388, 336, 44)
        self.kayit_dugme.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(KAYIT_SITESI)))
        self._etiket(form, "Bu, web sitesi hesabının şifresidir. Oyun içindeki /login şifresi ayrıdır "
                           "ve değişmez.", 24, 444, 336, 48, 13, tema.SOLUK, kaydir=True)

        hazir = self.hazir_alani = QWidget(panel)
        hazir.setGeometry(0, 0, 384, 512)
        Tac(hazir).setGeometry(24, 24, 336, 144)
        self._ortala(self._etiket(hazir, "Hoş geldin", 24, 176, 336, 24, 24, tema.SOLUK, tema.BASLIK))
        self.oyuncu_etiketi = self._etiket(hazir, "", 24, 200, 336, 56, 48, tema.ALTIN, tema.BASLIK)
        self._ortala(self.oyuncu_etiketi)
        self.hazir_dugme = BlokDugme("HAZIR", hazir, "hazir", 48, ikon="tik")
        self.hazir_dugme.setGeometry(24, 272, 336, 88)
        self.hazir_dugme.clicked.connect(self.oyuna_gir)
        self.hesap_dugme = BlokDugme("Hesap değiştir", hazir, "tas", 20)
        self.hesap_dugme.setGeometry(96, 456, 192, 44)
        self.hesap_dugme.clicked.connect(self.hesap_degistir)
        hazir.hide()

        # mesaj ve ilerleme çubuğu iki görünümde ortak; yerleri görünüme göre değişir
        self.mesaj = self._etiket(panel, "", 24, 298, 336, 58, kaydir=True)
        self.ilerleme = QProgressBar(panel)
        self.ilerleme.setTextVisible(False)
        self.ilerleme.hide()
        self._yerlestir()

        sira = (self.ad_girdi, self.sifre_girdi, self.giris_dugme, self.kayit_dugme, self.hazir_dugme,
                self.hesap_dugme, self.degistir_dugme, self.adres_girdi, self.kaydet_dugme,
                self.varsayilan_dugme, self.ses_dugme, self.kucult_dugme, self.kapat_dugme)
        for a, b in zip(sira, sira[1:]):
            QWidget.setTabOrder(a, b)
        self.ad_girdi.setFocus()

    def _ortala(self, etiket):
        etiket.setAlignment(Qt.AlignHCenter | (Qt.AlignTop if etiket.wordWrap() else Qt.AlignVCenter))

    def _yerlestir(self):
        """Giriş yapılmışsa HAZIR görünümü, değilse giriş formu."""
        hazir = self.oyuncu is not None
        self.form_alani.setVisible(not hazir)
        self.hazir_alani.setVisible(hazir)
        if hazir:
            self.mesaj.setGeometry(24, 376, 336, 56)
            self.ilerleme.setGeometry(24, 432, 336, 16)
            self.mesaj.setAlignment(Qt.AlignHCenter | Qt.AlignTop)
            # 16 harflik geniş adlar da sığsın
            boyut = 48
            while boyut > 24 and QFontMetrics(tema.yazi(tema.BASLIK, boyut)).horizontalAdvance(self.oyuncu) > 328:
                boyut -= 4
            self.oyuncu_etiketi.setStyleSheet(
                f'color: {tema.ALTIN}; font-family: "{tema.BASLIK}"; font-size: {boyut}px;')
            self.oyuncu_etiketi.setText(self.oyuncu)
        else:
            self.mesaj.setGeometry(24, 298, 336, 58)
            self.ilerleme.setGeometry(24, 360, 336, 16)
            self.mesaj.setAlignment(Qt.AlignLeft | Qt.AlignTop)

    # ---------- küçük yardımcılar ----------
    def _hatali(self, girdi, durum):
        girdi.setProperty("hatali", durum)
        girdi.style().unpolish(girdi)
        girdi.style().polish(girdi)

    def bildir(self, metin, tur="uyari"):
        """HAZIR ekranında da sunucu durumu metninin yerine geçen not."""
        self.bildirim = (metin, tur)
        self.mesaj_yaz(metin, tur)

    def mesaj_yaz(self, metin, tur="bilgi"):
        renk = {"bilgi": tema.SOLUK, "hata": tema.HATA, "uyari": tema.ALTIN}[tur]
        self.mesaj.setStyleSheet(f'color: {renk}; font-size: 13px; font-weight: {400 if tur == "bilgi" else 700};')
        self.mesaj.setText(metin)
        self.mesaj.setToolTip(metin)

    def _ses_yaz(self):
        self.ses_dugme.setText("Ses: Kapalı" if self.muzik.sessiz else "Ses: Açık")
        self.ses_dugme.update()

    def sesi_degistir(self):
        self.muzik.sessiz = not self.muzik.sessiz
        if self.muzik.sessiz:
            self.muzik.dur()
        else:
            self.muzik.cal()
        ayar.yaz({"sessiz": self.muzik.sessiz})
        self._ses_yaz()

    # ---------- sunucu durumu ----------
    def sorgula(self, sonra=None):
        """sonra verilirse sonuç gelince bir kez çağrılır."""
        if sonra:
            self.bekleyenler.append(sonra)
        self.sorgu.sor(*sunucu.adres_coz(self.adres))

    def periyodik_sorgu(self):
        if self.isVisible() and not self.isMinimized() and not self.mesgul:
            self.sorgula()

    def sorgu_bitti(self, durum):
        onceki, self.durum = self.durum.durum, durum
        if durum.durum != SORULUYOR:
            if self.son_bilinen not in (None, durum.durum):
                self.bildirim = None        # durum değişti, eski not geçersiz
            self.son_bilinen = durum.durum
        if durum.durum == KAPALI and onceki != KAPALI:
            if not self.adres_girdi.isVisibleTo(self):
                self.kendiliginden_acildi = True
                self.adres_kutusu(True, odakla=False)
        elif durum.durum == ACIK and self.kendiliginden_acildi and not self.adres_girdi.isModified():
            self.adres_kutusu(False)
        self.durum_goster()
        bekleyenler, self.bekleyenler = self.bekleyenler, []
        for f in bekleyenler:
            f(durum)

    def durum_goster(self):
        d = self.durum
        baslik, renk = {
            SORULUYOR: ("Sunucu soruluyor…", tema.ALTIN),
            ACIK: (f"Sunucu açık · {d.oyuncu}/{d.azami} oyuncu", tema.CIMEN_ACIK),
            KAPALI: ("Sunucu kapalı", tema.HATA),
            YOK: ("İnternet bağlantısı yok", tema.SOLUK),
        }[d.durum]
        self.durum_baslik.setText(baslik)
        self.durum_kare.setStyleSheet(f"background: {renk}; border: 4px solid; "
                                      "border-color: #FFF1D6 #3A2418 #3A2418 #FFF1D6;")
        olcu = QFontMetrics(tema.yazi(tema.GOVDE, 13))
        ek = {KAPALI: "Yeni adres yazabilirsin.", YOK: "Bağlantı gelince yeniden sorulur."}.get(d.durum, "")
        adres = olcu.elidedText(self.adres, Qt.ElideMiddle, 180 if ek else 350)
        self.durum_adres.setText(f"{adres}  ·  {ek}" if ek else adres)
        self.durum_adres.setToolTip(self.adres)
        self._dugme_durumu()

    def _dugme_durumu(self):
        # giriş sunucu durumuna bağlı değildir; HAZIR düğmesi sunucu kapalıyken de yeşil kalır
        self.giris_dugme.setText("BEKLE…" if self.mesgul else "GİRİŞ YAP")
        self.hazir_dugme.setText("BEKLE…" if self.mesgul else "HAZIR")
        self.hazir_dugme.ikon = None if self.mesgul else "tik"
        for d in (self.giris_dugme, self.hazir_dugme):
            d.setEnabled(not self.mesgul)
            d.update()
        for w in (self.ad_girdi, self.sifre_girdi):
            w.setReadOnly(self.mesgul)
        for w in (self.hesap_dugme, self.degistir_dugme, self.adres_girdi, self.kaydet_dugme,
                  self.varsayilan_dugme):
            w.setEnabled(not self.mesgul)
        self._hazir_metni()

    def _hazir_metni(self):
        """HAZIR ekranında düğmenin altı: tek seferlik not, yoksa sunucu durumuna göre açıklama."""
        if self.oyuncu is None or self.mesgul:
            return
        self.mesaj_yaz(*(self.bildirim or {
            SORULUYOR: ("Sunucu soruluyor…", "bilgi"),
            ACIK: ("Sunucu açık. Oyuna girmek için bas.", "bilgi"),
            KAPALI: ("Sunucu kapalı. Açılınca ya da soldan başka adres yazınca girebilirsin.", "uyari"),
            YOK: ("İnternet bağlantısı yok. Bağlantı gelince HAZIR düğmesiyle girebilirsin.", "uyari"),
        }[self.durum.durum]))

    def adres_kutusu(self, ac, odakla=True):
        h = 204 if ac else 96
        self.tabela.setGeometry(64, 608 - h, 512, h)
        for w in self.adres_parcalari:
            w.setVisible(ac)
        self.degistir_dugme.setText("Gizle" if ac else "Değiştir")
        self.degistir_dugme.update()
        self.adres_hatasi.setText("")
        self._hatali(self.adres_girdi, False)
        if ac:
            self.adres_girdi.setText(self.adres)        # isModified sıfırlanır
            if odakla:
                self.adres_girdi.setFocus()
                self.adres_girdi.selectAll()
        else:
            self.kendiliginden_acildi = False

    def adres_kaydet(self):
        metin = self.adres_girdi.text().strip()
        try:
            sunucu.adres_coz(metin)
        except ValueError as e:
            self.adres_hatasi.setText(str(e))
            self._hatali(self.adres_girdi, True)
            self.adres_girdi.setFocus()
            return
        self._adres_uygula(metin)

    def varsayilana_don(self):
        self._adres_uygula(sunucu.VARSAYILAN_ADRES)

    def _adres_uygula(self, metin):
        kayit = None if metin == sunucu.VARSAYILAN_ADRES else metin
        kaydedildi = ayar.yaz({"sunucu": kayit})
        self.adres = metin
        self.adres_kutusu(False)
        self.bildirim = self.son_bilinen = None
        if not kaydedildi:
            self.bildir("Adres kaydedilemedi; yalnızca bu açılışta geçerli.")
        self.durum = sunucu.Durum(SORULUYOR)
        self.durum_goster()
        self.sorgula()

    # ---------- giriş ve başlatma ----------
    def _mesgul_yap(self, mesgul):
        self.mesgul = mesgul
        if not mesgul:
            self.ilerleme.hide()
        self._dugme_durumu()

    def giris_yap(self):
        """Hesabı doğrular; sunucu durumuna bakmaz."""
        if self.mesgul or self.oyuncu is not None:
            return
        ad = self.ad_girdi.text().strip()
        for girdi in (self.ad_girdi, self.sifre_girdi):
            self._hatali(girdi, False)
        if not hesap.AD_DESENI.fullmatch(ad):
            self.mesaj_yaz("Kullanıcı adı 3-16 karakter olmalı: İngilizce harf, rakam ya da alt çizgi.", "hata")
            self._hatali(self.ad_girdi, True)
            self.ad_girdi.setFocus()
            return
        sifre = self.sifre_girdi.text()
        if not sifre:
            self.mesaj_yaz("Şifreni yaz.", "hata")
            self._hatali(self.sifre_girdi, True)
            self.sifre_girdi.setFocus()
            return
        self._mesgul_yap(True)
        self.mesaj_yaz("Hesap kontrol ediliyor…")
        self.kopru.arka_planda(lambda: hesap.giris(ad, sifre), self._giris_bitti)

    def _giris_bitti(self, oyuncu, hata):
        self.sifre_girdi.clear()        # başarılı da olsa olmasa da şifre kutuda kalmaz
        if hata:
            self._mesgul_yap(False)
            if isinstance(hata, hesap.GirisHatasi):
                self.mesaj_yaz(str(hata), "hata")
            else:
                self.mesaj_yaz(f"Giriş yapılamadı ({type(hata).__name__}). Tekrar dene.", "hata")
            self._hatali(self.sifre_girdi, True)
            self.sifre_girdi.setFocus()
            return
        self.oyuncu, self.bildirim = oyuncu, None
        self._yerlestir()
        self._mesgul_yap(False)
        self.hazir_dugme.setFocus()

    def hesap_degistir(self):
        if self.mesgul:
            return
        self.oyuncu = self.bildirim = None
        self._yerlestir()
        self.ad_girdi.clear()
        self.sifre_girdi.clear()
        for girdi in (self.ad_girdi, self.sifre_girdi):
            self._hatali(girdi, False)
        self.mesaj_yaz("")
        self.ad_girdi.setFocus()

    def oyuna_gir(self):
        """HAZIR: sunucuyu yeniden sorar; açıksa oyunu hazırlayıp başlatır."""
        if self.mesgul or self.oyuncu is None:
            return
        self.bildirim = None
        self._mesgul_yap(True)
        self.mesaj_yaz("Sunucu soruluyor…")
        self.sorgula(self._hazirla)

    def _hazirla(self, d):
        if d.durum != ACIK:
            self._mesgul_yap(False)         # sunucu durumuna göre açıklama yazılır
            return
        self.mesaj_yaz("Oyun dosyaları hazırlanıyor…")
        self.ilerleme.setRange(0, 0)
        self.ilerleme.show()
        oyuncu = self.oyuncu
        adres, port = sunucu.adres_coz(self.adres)
        gonder = self.kopru.gonder
        self.kopru.arka_planda(
            lambda: oyun.hazirla(
                oyuncu, adres, port, ayar.OYUN_KLASORU, kaynak_yolu("samba.png"),
                lambda t: gonder(self.mesaj_yaz, t),
                lambda v: gonder(self.ilerleme.setValue, v),
                lambda v: gonder(self.ilerleme.setRange, 0, v)),
            self._hazirlandi)

    def _hazirlandi(self, komut, hata):
        if hata:
            self.bildirim = ("Oyun dosyaları hazırlanamadı. İnternet bağlantını kontrol edip tekrar dene. "
                             f"({type(hata).__name__}: {str(hata)[:60]})", "hata")
            self._mesgul_yap(False)
            return
        # indirme uzun sürebilir: başlatmadan hemen önce yeniden sor
        self.mesaj_yaz("Sunucu soruluyor…")
        self.sorgula(lambda d: self._baslat(komut, d))

    def _baslat(self, komut, d):
        if d.durum != ACIK:
            self.bildirim = ("Oyun dosyaları hazır ama sunucuya şu an ulaşılamıyor, oyun başlatılmadı. "
                             "Açılınca HAZIR düğmesine bas.", "uyari")
            self._mesgul_yap(False)
            return
        log = os.path.join(ayar.OYUN_KLASORU, "logs", "latest.log")
        try:
            surec = subprocess.Popen(komut, cwd=ayar.OYUN_KLASORU,
                                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL)
        except OSError as e:
            self.bildirim = (f"Oyun başlatılamadı: {e.strerror}. Java dosyaları eksik olabilir, tekrar dene.", "hata")
            self._mesgul_yap(False)
            return
        self.oyunda = True
        self.bekci = oyun.Bekci(surec, log, d.uclar)
        self.hide()
        self.video.durdur()     # oyun açılırken video bilgisayarı yormasın
        self.muzik.dur()
        self.yenileme.stop()
        self.kopru.arka_planda(self.bekci.calistir, self._oyun_bitti)

    def _oyun_bitti(self, sonuc, hata):
        self.oyunda = False
        neden, ayrinti = sonuc if sonuc else (oyun.COKTU, type(hata).__name__)
        if neden == oyun.KAPATTI:
            QApplication.quit()
            return
        metin = {
            oyun.KOPTU: "Sunucu bağlantısı koptu, oyun kapatıldı."
                        + (f" Sebep: {ayrinti[:90]}" if ayrinti else ""),
            oyun.SURE: f"{oyun.JOIN_TIMEOUT} saniye içinde sunucuya girilemedi, oyun kapatıldı.",
            oyun.TEK: "Tek kişilik dünya açıldığı için oyun kapatıldı. Yalnızca SambaSMP sunucusu oynanır.",
            oyun.COKTU: f"Oyun beklenmedik şekilde kapandı ({ayrinti}). Ayrıntı: .sambasmp/logs/latest.log",
        }[neden]
        self.bildirim, self.son_bilinen = (metin, "uyari"), None
        self.showNormal()
        self.activateWindow()
        self._mesgul_yap(False)
        self.hazir_dugme.setFocus()
        self.durum = sunucu.Durum(SORULUYOR)
        self.durum_goster()
        self.sorgula()

    # ---------- pencere ----------
    def showEvent(self, e):
        super().showEvent(e)
        if not self.gosterildi:        # ilk açılışta imleç kullanıcı adında olsun
            self.gosterildi = True
            QTimer.singleShot(0, self.ad_girdi.setFocus)
        self._canlandir()

    def _canlandir(self):
        if self.oyunda or self.isMinimized():
            return
        self.video.baslat(self.video_yolu)
        self.logo.baslat()
        self.muzik.cal()
        self.yenileme.start()

    def changeEvent(self, e):
        super().changeEvent(e)
        if e.type() == e.WindowStateChange:
            if self.isMinimized():      # küçükken video, logo ve sorgu durur; müzik çalmaya devam eder
                self.video.durdur()
                self.logo.durdur()
                self.yenileme.stop()
            elif self.isVisible() and not self.oyunda:
                self.video.baslat(self.video_yolu)
                self.logo.baslat()
                self.yenileme.start()
                self.periyodik_sorgu()

    def closeEvent(self, e):
        self.video.durdur()
        self.logo.durdur()
        self.muzik.dur()
        self.yenileme.stop()
        super().closeEvent(e)
        QApplication.quit()

    def paintEvent(self, _):
        dpr = self.devicePixelRatioF()
        if self.cerceve is None or self.cerceve.devicePixelRatio() != dpr:
            self.cerceve = tema.ada_pixmap(dpr)
        QPainter(self).drawPixmap(0, 0, self.cerceve)

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.surukle = e.globalPos() - self.pos()

    def mouseMoveEvent(self, e):
        if self.surukle is not None and e.buttons() & Qt.LeftButton:
            self.move(e.globalPos() - self.surukle)

    def mouseReleaseEvent(self, e):
        self.surukle = None


def ekrana_sigdir():
    """Çalışma alanı pencereden küçükse (ör. 1920x1080'de %150) bütün arayüzü orantılı küçültür."""
    if os.name != "nt":
        return
    import ctypes
    from ctypes import wintypes
    alan = wintypes.RECT()
    if not ctypes.windll.user32.SystemParametersInfoW(0x30, 0, ctypes.byref(alan), 0):   # SPI_GETWORKAREA
        return
    try:
        dpi = ctypes.windll.user32.GetDpiForSystem() / 96
    except AttributeError:      # eski Windows
        dpi = 1.0
    mevcut = float(os.environ.get("QT_SCALE_FACTOR") or 1)
    olcek = sigdirma_orani((alan.right - alan.left) / dpi, (alan.bottom - alan.top) / dpi, mevcut)
    if olcek < 1:
        os.environ["QT_SCALE_FACTOR"] = f"{mevcut * olcek:.4f}"


def sigdirma_orani(alan_g, alan_y, mevcut=1.0):
    return min(1.0, alan_g / (tema.GEN * mevcut), alan_y / (tema.YUK * mevcut))


def uygulama_olustur(argv):
    ekrana_sigdir()
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps)
    QGuiApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app = QApplication(argv)
    tema.yazi_tiplerini_yukle(kaynak_yolu)
    app.setWindowIcon(QIcon(kaynak_yolu("samba.ico")))
    return app


def main():
    app = uygulama_olustur(sys.argv)
    pencere = SambaLauncher()
    pencere.show()
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
