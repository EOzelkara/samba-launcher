"""Minecraft sunucu durum sorgusu (Server List Ping) ve adres doğrulama."""
import ipaddress
import json
import re
import socket
import struct
import threading
import time
from dataclasses import dataclass

from PyQt5.QtCore import QObject, pyqtSignal
from PyQt5.QtNetwork import QDnsLookup

VARSAYILAN_ADRES = "sambasmp.mcsh.io"
VARSAYILAN_PORT = 25565
PROTOKOL = 774          # 1.21.11
ZAMAN_ASIMI = 5.0

SORULUYOR, ACIK, KAPALI, YOK = "soruluyor", "acik", "kapali", "yok"

_ETIKET = re.compile(r"^(?!-)[A-Za-z0-9_-]{1,63}(?<!-)$")


@dataclass
class Durum:
    durum: str
    oyuncu: int = 0
    azami: int = 0
    uclar: frozenset = frozenset()      # oyunun bağlanacağı (ip, port) çiftleri


def adres_coz(metin):
    """'ad' ya da 'ad:port' -> (ad, port|None). Geçersizse Türkçe mesajlı ValueError."""
    metin = (metin or "").strip()
    if not metin:
        raise ValueError("Sunucu adresi boş olamaz.")
    ad, ayirac, port_metni = metin.partition(":")
    port = None
    if ayirac:
        if not re.fullmatch(r"[0-9]{1,5}", port_metni) or not 1 <= int(port_metni) <= 65535:
            raise ValueError("Port 1 ile 65535 arasında bir sayı olmalı.")
        port = int(port_metni)
    etiketler = ad.rstrip(".").split(".")
    if len(ad) > 253 or not all(_ETIKET.match(e) for e in etiketler):
        raise ValueError("Adres 'oyun.ornek.com' ya da 'oyun.ornek.com:25565' gibi olmalı.")
    if all(e.isdigit() for e in etiketler):
        try:
            ipaddress.IPv4Address(ad)
        except ValueError:
            raise ValueError("IP adresi geçersiz.") from None
    return ad, port


def ip_duzelt(ip):
    """'::ffff:1.2.3.4' biçimini düz IPv4'e çevirir."""
    try:
        a = ipaddress.ip_address(ip.split("%")[0])
    except ValueError:
        return ip
    return str(getattr(a, "ipv4_mapped", None) or a)


def _varint(n):
    n &= 0xFFFFFFFF
    cikti = bytearray()
    while True:
        b = n & 127
        n >>= 7
        cikti.append(b | 128 if n else b)
        if not n:
            return bytes(cikti)


class _Okuyucu:
    """Tüm sorguya tek bir süre sınırı uygular."""
    def __init__(self, soket, bitis):
        self.soket, self.bitis = soket, bitis

    def oku(self, n):
        veri = bytearray()
        while len(veri) < n:
            kalan = self.bitis - time.monotonic()
            if kalan <= 0:
                raise socket.timeout("süre doldu")
            self.soket.settimeout(kalan)
            parca = self.soket.recv(min(65536, n - len(veri)))
            if not parca:
                raise ValueError("sunucu bağlantıyı kapattı")
            veri += parca
        return bytes(veri)

    def varint(self):
        r = 0
        for i in range(5):
            b = self.oku(1)[0]
            r |= (b & 127) << 7 * i
            if b < 128:
                return r
        raise ValueError("bozuk sayı")


def _duz_metin(aciklama):
    if isinstance(aciklama, str):
        return aciklama
    if isinstance(aciklama, list):
        return "".join(_duz_metin(x) for x in aciklama)
    if isinstance(aciklama, dict):
        return str(aciklama.get("text", "")) + _duz_metin(aciklama.get("extra", []))
    return ""


def yaniti_yorumla(veri):
    """Durum cevabı (dict) -> (açık mı, oyuncu, azami)."""
    protokol = int(veri["version"]["protocol"])
    metin = re.sub("§.", "", _duz_metin(veri.get("description", "")))
    if protokol <= 0 or "server not found" in metin.lower():
        return False, 0, 0
    oyuncular = veri.get("players") or {}
    return True, int(oyuncular.get("online", 0)), int(oyuncular.get("max", 0))


def internet_var_mi():
    for hedef in (("wpuztiowkulquwyilysa.supabase.co", 443), ("1.1.1.1", 443)):
        try:
            socket.create_connection(hedef, 3).close()
            return True
        except OSError:
            continue
    return False


def ping(ad, port, zaman_asimi=ZAMAN_ASIMI, internet=internet_var_mi):
    """Engelleyen sorgu. Arayüz iş parçacığından çağırma."""
    bitis = time.monotonic() + zaman_asimi
    uclar = set()
    try:
        adresler = socket.getaddrinfo(ad, port, type=socket.SOCK_STREAM)
        uclar = {(ip_duzelt(a[4][0]), port) for a in adresler}
        soket = None
        son_hata = OSError("adres bulunamadı")
        for aile, tur, proto, _, hedef in adresler:
            try:
                soket = socket.socket(aile, tur, proto)
                soket.settimeout(max(0.1, bitis - time.monotonic()))
                soket.connect(hedef)
                break
            except OSError as e:
                son_hata = e
                soket.close()
                soket = None
        if soket is None:
            raise son_hata
        with soket:
            ad_b = ad.encode("idna")
            el = b"\x00" + _varint(PROTOKOL) + _varint(len(ad_b)) + ad_b + struct.pack(">H", port) + b"\x01"
            soket.sendall(_varint(len(el)) + el + b"\x01\x00")
            okuyucu = _Okuyucu(soket, bitis)
            okuyucu.varint()                        # paket uzunluğu
            if okuyucu.varint() != 0:
                raise ValueError("beklenmeyen paket")
            uzunluk = okuyucu.varint()
            if not 0 < uzunluk < 2_000_000:
                raise ValueError("beklenmeyen uzunluk")
            veri = json.loads(okuyucu.oku(uzunluk).decode("utf-8"))
        acik, oyuncu, azami = yaniti_yorumla(veri)
        return Durum(ACIK if acik else KAPALI, oyuncu, azami, frozenset(uclar))
    except OSError as e:
        yerel = any(ipaddress.ip_address(ip).is_loopback for ip, _ in uclar)
        print("Sunucuya ulaşılamadı:", e)
        if not yerel and not internet():
            return Durum(YOK)
        return Durum(KAPALI, uclar=frozenset(uclar))
    except (ValueError, KeyError, TypeError, AttributeError, UnicodeError) as e:
        print("Sunucu cevabı anlaşılamadı:", e)
        return Durum(KAPALI, uclar=frozenset(uclar))


class Sorgu(QObject):
    """Arayüzü dondurmadan sorar. Port yazılmamışsa önce SRV kaydına bakar.
    Yalnızca en son istenen sorgunun sonucu bildirilir."""
    bitti = pyqtSignal(object)
    _ham = pyqtSignal(int, object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.no = 0
        self._dns = None
        self._ham.connect(self._al)

    def sor(self, ad, port):
        self.no += 1
        no = self.no
        if port is not None or ad == "localhost" or ad.replace(".", "").isdigit():
            self._pingle(no, ad, port or VARSAYILAN_PORT)
            return
        dns = QDnsLookup(QDnsLookup.SRV, "_minecraft._tcp." + ad, self)
        self._dns = dns

        def cozuldu():
            kayitlar = dns.serviceRecords() if dns.error() == QDnsLookup.NoError else []
            dns.deleteLater()
            if no != self.no:
                return
            if kayitlar:
                self._pingle(no, kayitlar[0].target().rstrip("."), kayitlar[0].port())
            else:
                self._pingle(no, ad, VARSAYILAN_PORT)

        dns.finished.connect(cozuldu)
        dns.lookup()

    def _pingle(self, no, ad, port):
        def calis():
            sonuc = ping(ad, port)
            try:
                self._ham.emit(no, sonuc)
            except RuntimeError as e:       # pencere kapanmış
                print("Sorgu sonucu atıldı:", e)
        threading.Thread(target=calis, daemon=True).start()

    def _al(self, no, sonuc):
        if no == self.no:
            self.bitti.emit(sonuc)
