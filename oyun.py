"""Oyunu kurma, başlatma ayarları ve bağlantı bekçisi."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import time
import zipfile

import minecraft_launcher_lib
from PyQt5.QtCore import QBuffer, QIODevice, Qt
from PyQt5.QtGui import QImage, QPainter

from sunucu import ip_duzelt

# psutil varsa daha hızlı çalışır, yoksa netstat kullanılır
try:
    import psutil
except ImportError:
    psutil = None

SURUM = "1.21.11"
JOIN_TIMEOUT = 150      # saniye: oyun açıldıktan sonra sunucuya girilmezse kapat
LEAVE_GRACE = 1.5       # saniye: sunucu bağlantısı bu kadar süre yoksa oyunu kapat
PATCH_VERSION = "v2"    # logo yama mantığı değişirse artır
# Java, TEMP yolunda Türkçe harf olan bazı Windows hesaplarında "Unable to establish loopback connection" verir.
# Var olmayan bir klasör gösterilince eski yönteme (TCP döngüsü) döner ve oyun sunucuya bağlanabilir.
LOOPBACK_BAYRAGI = "-Djdk.net.unixdomain.tmpdir=C:/sambasmp-yok-boyle-klasor"

# Oyunun kapanma nedenleri
KOPTU, SURE, TEK, COKTU, KAPATTI = "koptu", "sure", "tek", "coktu", "kapatti"


def bellek_mb(toplam_bayt=None):
    """-Xmx: toplam RAM'in yarısı, 2 ile 4 GB arası."""
    if toplam_bayt is None:
        if psutil is None:
            return 2048
        toplam_bayt = psutil.virtual_memory().total
    return max(2048, min(4096, toplam_bayt // (2 * 1024 * 1024)))


def secenekler(oyuncu, adres, port):
    return {
        "username": oyuncu,
        "uuid": "",
        "token": "",
        "jvmArguments": ["-Xms512M", f"-Xmx{bellek_mb()}M", LOOPBACK_BAYRAGI],
        "quickPlayMultiplayer": adres if port is None else f"{adres}:{port}",
    }


def hazirla(oyuncu, adres, port, klasor, logo_yolu, durum, ilerleme, azami):
    """Sürümü kurar ve başlatma komutunu döner (engeller; ayrı iş parçacığında çağır)."""
    durum("Oyun dosyaları kontrol ediliyor...")
    minecraft_launcher_lib.install.install_minecraft_version(
        SURUM, klasor, callback={"setStatus": durum, "setProgress": ilerleme, "setMax": azami})
    baslatilacak = SURUM
    try:
        durum("SambaSMP yükleme ekranı hazırlanıyor...")
        baslatilacak = ozel_surum(klasor, logo_yolu)
    except (OSError, RuntimeError, ValueError, zipfile.BadZipFile) as e:
        print("Logo yaması başarısız, özgün sürümle devam:", e)
    ayarlari_hazirla(klasor)
    return minecraft_launcher_lib.command.get_minecraft_command(
        baslatilacak, klasor, secenekler(oyuncu, adres, port))


# ---------- MOJANG LOGOSUNU DEĞİŞTİRME ----------
# Mojang yükleme ekranı resource pack'ten DEĞİL, doğrudan oyunun .jar dosyasından okunur.
# Burada orijinal sürümü kopyalayıp kopyanın jar'ındaki logoyu değiştiriyoruz.
def _logo_dokusu(logo_yolu):
    img = QImage(logo_yolu)
    if img.isNull():
        raise RuntimeError("samba.png okunamadı")
    # Yükleme ekranı logoyu 2 yarım olarak çizer: üst yarı = sol taraf, alt yarı = sağ taraf.
    genis = QImage(1024, 256, QImage.Format_ARGB32)
    genis.fill(Qt.transparent)
    olcekli = img.scaled(1024, 256, Qt.KeepAspectRatio, Qt.SmoothTransformation)
    p = QPainter(genis)
    p.drawImage((1024 - olcekli.width()) // 2, (256 - olcekli.height()) // 2, olcekli)
    p.end()
    cikti = QImage(512, 512, QImage.Format_ARGB32)
    cikti.fill(Qt.transparent)
    p = QPainter(cikti)
    p.drawImage(0, 0, genis, 0, 0, 512, 256)       # sol yarı -> üst
    p.drawImage(0, 256, genis, 512, 0, 512, 256)   # sağ yarı -> alt
    p.end()
    tampon = QBuffer()
    tampon.open(QIODevice.WriteOnly)
    cikti.save(tampon, "PNG")
    return bytes(tampon.data())


def ozel_surum(klasor, logo_yolu):
    if not os.path.exists(logo_yolu):
        return SURUM
    yeni = f"samba-{SURUM}"
    kaynak = os.path.join(klasor, "versions", SURUM)
    hedef = os.path.join(klasor, "versions", yeni)
    os.makedirs(hedef, exist_ok=True)
    hedef_jar = os.path.join(hedef, f"{yeni}.jar")
    hedef_json = os.path.join(hedef, f"{yeni}.json")
    isaret = os.path.join(hedef, ".samba_sig")
    with open(logo_yolu, "rb") as f:
        imza = hashlib.sha1(f.read() + PATCH_VERSION.encode()).hexdigest()
    if all(os.path.exists(p) for p in (hedef_jar, hedef_json, isaret)):
        with open(isaret) as f:
            if f.read().strip() == imza:
                return yeni
    doku = _logo_dokusu(logo_yolu)
    girdi = "assets/minecraft/textures/gui/title/mojangstudios.png"
    gecici = hedef_jar + ".tmp"
    with zipfile.ZipFile(os.path.join(kaynak, f"{SURUM}.jar")) as zin, \
            zipfile.ZipFile(gecici, "w", zipfile.ZIP_DEFLATED) as zout:
        for oge in zin.infolist():
            if oge.filename != girdi:
                zout.writestr(oge, zin.read(oge.filename))
        zout.writestr(girdi, doku)
    os.replace(gecici, hedef_jar)
    with open(os.path.join(kaynak, f"{SURUM}.json"), encoding="utf-8") as f:
        veri = json.load(f)
    veri["id"] = yeni
    with open(hedef_json, "w", encoding="utf-8") as f:
        json.dump(veri, f)
    with open(isaret, "w") as f:
        f.write(imza)
    return yeni


# ---------- options.txt AYARLARI ----------
def ayarlari_hazirla(klasor):
    # Eski denemeden kalan işe yaramaz resource pack'i temizle
    eski = os.path.join(klasor, "resourcepacks", "SambaUI")
    if os.path.isdir(eski):
        shutil.rmtree(eski, onerror=lambda _f, yol, _e: print("Silinemedi:", yol))
    istenen = {"darkMojangStudiosBackground": "true"}     # koyu arka planda logo daha güzel
    yol = os.path.join(klasor, "options.txt")
    satirlar = []
    if os.path.exists(yol):
        with open(yol, encoding="utf-8") as f:
            satirlar = f.read().splitlines()
    bulunan, yeni = set(), []
    for satir in satirlar:
        anahtar = satir.split(":", 1)[0]
        if anahtar in istenen:
            yeni.append(f"{anahtar}:{istenen[anahtar]}")
            bulunan.add(anahtar)
        elif anahtar == "resourcePacks" and "SambaUI" in satir:
            yeni.append('resourcePacks:["vanilla"]')
        else:
            yeni.append(satir)
    yeni += [f"{a}:{d}" for a, d in istenen.items() if a not in bulunan]
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(yeni) + "\n")


# ---------- BAĞLANTI BEKÇİSİ ----------
# Oyunun internet bağlantılarına bakar. Sunucuya girildikten sonra bağlantı koparsa oyun ana menüde
# bırakılmadan kapatılır; hiç girilmezse JOIN_TIMEOUT sonra kapatılır; tek kişilik dünya açılırsa hemen kapatılır.
def baglantilar(pid):
    sonuc = []
    if psutil is not None:
        try:
            p = psutil.Process(pid)
            surecler = [p] + p.children(recursive=True)
        except psutil.Error:
            return sonuc
        for s in surecler:
            try:
                fn = getattr(s, "net_connections", None) or s.connections
                sonuc += [(c.raddr.ip, c.raddr.port) for c in fn(kind="tcp")
                          if c.status == psutil.CONN_ESTABLISHED and c.raddr]
            except psutil.Error:
                continue
        return sonuc
    try:
        cikti = subprocess.check_output(["netstat", "-ano", "-p", "TCP"], text=True, errors="ignore",
                                        creationflags=0x08000000)  # CREATE_NO_WINDOW
    except (OSError, subprocess.CalledProcessError) as e:
        print("netstat çalıştırılamadı:", e)
        return sonuc
    for satir in cikti.splitlines():
        p = satir.split()
        if len(p) >= 5 and p[0] == "TCP" and p[3] == "ESTABLISHED" and p[4] == str(pid):
            ip, _, port = p[2].rpartition(":")
            if port.isdigit():
                sonuc.append((ip.strip("[]"), int(port)))
    return sonuc


class Bekci:
    def __init__(self, surec, log_yolu, uclar=(), join_timeout=JOIN_TIMEOUT,
                 leave_grace=LEAVE_GRACE, baglanti_listesi=baglantilar):
        self.surec = surec
        self.log_yolu = log_yolu
        self.uclar = {(ip_duzelt(ip), port) for ip, port in uclar}
        self.join_timeout = join_timeout
        self.leave_grace = leave_grace
        self.baglanti_listesi = baglanti_listesi
        self.basladi = time.time()
        self.log = None
        self.yarim = ""
        self.tek_kisilik = False
        self.oyuncu_kapatti = False
        self.koptu_logu = False
        self.sebep = ""

    def sunucuya_bagli(self):
        for ip, port in self.baglanti_listesi(self.surec.pid):
            ip = ip_duzelt(ip)
            if (ip, port) in self.uclar:        # sunucunun kendisi: yerel ya da 80/443 olsa da
                return True
            if ip in ("127.0.0.1", "::1") or port in (80, 443, 53):   # web istekleri sunucu değil
                continue
            return True
        return False

    def logu_oku(self):
        if self.log is None:
            try:
                if not (os.path.exists(self.log_yolu)
                        and os.path.getmtime(self.log_yolu) >= self.basladi - 2):
                    return
                self.log = open(self.log_yolu, encoding="utf-8", errors="ignore")
            except OSError as e:
                print("Oyun logu açılamadı:", e)
                return
        for _ in range(2000):
            parca = self.log.readline()
            if not parca:
                return
            if not parca.endswith("\n"):        # satır henüz bitmemiş
                self.yarim += parca
                return
            satir, self.yarim = self.yarim + parca.rstrip("\n"), ""
            self._satir(satir)

    def _satir(self, satir):
        kucuk = satir.lower()
        if "[chat]" in kucuk:       # sohbete yazılan metin bekçiyi kandıramasın
            return
        if "starting integrated minecraft server" in kucuk:
            self.tek_kisilik = True
        elif kucuk.endswith("]: stopping!"):
            self.oyuncu_kapatti = True
        elif "couldn't connect to server" in kucuk:
            self.koptu_logu = True
        else:
            m = re.search(r"client disconnected with reason:\s*(.*)", satir, re.IGNORECASE)
            if m:
                self.koptu_logu = True
                self.sebep = re.sub("§.", "", m.group(1)).strip()

    def oldur(self):
        try:
            self.surec.kill()
            self.surec.wait(10)
        except (OSError, subprocess.TimeoutExpired) as e:
            print("Oyun kapatılamadı:", e)

    def calistir(self):
        """Oyun bitene kadar bekler, (neden, ayrıntı) döner."""
        girdi = False
        kayip = kapaniyor = None
        try:
            while self.surec.poll() is None:
                simdi = time.time()
                self.logu_oku()
                if self.tek_kisilik:
                    self.oldur()
                    return TEK, ""
                if self.oyuncu_kapatti:         # pencere kapatılıyor: kaydetmesini bekle
                    kapaniyor = kapaniyor or simdi
                    if simdi - kapaniyor > 30:
                        self.oldur()
                        return KAPATTI, ""
                else:
                    bagli = self.sunucuya_bagli()
                    if bagli and not self.koptu_logu:
                        girdi, kayip = True, None
                    elif girdi or self.koptu_logu:
                        kayip = kayip or simdi
                        if simdi - kayip >= self.leave_grace:
                            self.logu_oku()
                            if not self.oyuncu_kapatti:
                                self.oldur()
                                return KOPTU, self.sebep
                    elif simdi - self.basladi > self.join_timeout:
                        self.oldur()
                        return SURE, ""
                time.sleep(0.1)
            self.logu_oku()
            if self.tek_kisilik:
                return TEK, ""
            if self.oyuncu_kapatti or self.surec.returncode == 0:
                return KAPATTI, ""
            return COKTU, str(self.surec.returncode)
        finally:
            if self.log:
                self.log.close()
