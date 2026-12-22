import sys
import os
import subprocess
import time
import shutil
import json
import hashlib
import zipfile
import tempfile
import threading
import minecraft_launcher_lib
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                             QPushButton, QLineEdit, QLabel, QProgressBar, QFrame,
                             QSpacerItem, QSizePolicy, QGraphicsDropShadowEffect)
from PyQt5.QtCore import (QThread, pyqtSignal, Qt, QPoint, QUrl, QVariantAnimation,
                          QBuffer, QIODevice, QRectF)
from PyQt5.QtGui import QPixmap, QFont, QPainter, QColor, QDesktopServices, QImage
# Video için OpenCV kullanılır (Qt'nin kendi video oynatıcısı Windows'ta codec
# yüzünden sorun çıkarıyordu). Kurulu değilse launcher yine açılır, arka plan resim olur.
try:
    import cv2
    import numpy as np
except ImportError:
    cv2 = None
    np = None

# Videonun sesi için (OpenCV sadece görüntüyü okur, ses ayrı çalınır)
try:
    from PyQt5.QtMultimedia import QSoundEffect
except ImportError:
    QSoundEffect = None

# Windows'un kendi ses çalıcısı (ek kurulum gerektirmez, en sorunsuz yöntem)
try:
    import winsound
except ImportError:
    winsound = None

# psutil varsa daha hızlı çalışır (pip install psutil), yoksa netstat kullanılır
try:
    import psutil
except ImportError:
    psutil = None

SERVER_IP = "sambasmp.mcsh.io"
SERVER_PORT = "25565"
JOIN_TIMEOUT = 150      # saniye: oyun açıldıktan sonra sunucuya girilmezse kapat
LEAVE_GRACE = 0.4       # saniye: sunucu bağlantısı bu kadar süre yoksa oyunu kapat
PATCH_VERSION = "v2"    # logo yama mantığı değişirse artır


BANLIST_PATH = os.path.join(os.getenv('APPDATA'), ".sambasmp", "banlist.txt")


def res_path(name):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(sys.argv[0])))
    p = os.path.join(base, name)
    return p if os.path.exists(p) else name


# ==========================================
# ARKA PLAN VİDEOSU
# ==========================================
# Videonun adı "backroundvideo" (ya da "backgroundvideo") olmalı, uzantısı serbest
# (mp4, mov, avi, wmv, mkv, webm). En uyumlusu H.264 kodlu .mp4 dosyasıdır.
VIDEO_EXTS = (".mp4", ".mov", ".avi", ".wmv", ".mkv", ".webm", ".m4v")
VIDEO_NAMES = ("backroundvideo", "backgroundvideo")


def find_video():
    dirs = [getattr(sys, "_MEIPASS", None),
            os.path.dirname(os.path.abspath(sys.argv[0])),
            os.getcwd()]
    for d in dirs:
        if not d or not os.path.isdir(d):
            continue
        for fn in os.listdir(d):
            stem, ext = os.path.splitext(fn)
            if stem.lower() in VIDEO_NAMES and ext.lower() in VIDEO_EXTS:
                return os.path.join(d, fn)
    return None


def safe_video_path(p):
    """OpenCV, Windows'ta klasör adında Türkçe harf (ö, ı, ş...) olunca videoyu açamaz.
    Yolda ASCII olmayan karakter varsa videoyu güvenli bir klasöre kopyalar."""
    if p.isascii():
        return p
    for base in (os.environ.get("PUBLIC"), os.environ.get("SystemDrive", "C:") + "\\"):
        if not base or not base.isascii():
            continue
        try:
            d = os.path.join(base, "SambaSMP")
            os.makedirs(d, exist_ok=True)
            dst = os.path.join(d, "bgvideo" + os.path.splitext(p)[1].lower())
            if not os.path.exists(dst) or os.path.getsize(dst) != os.path.getsize(p):
                shutil.copyfile(p, dst)
            return dst
        except OSError:
            continue
    return p


def extract_audio(video_path, wav_path):
    """Videodaki sesi WAV dosyasına çıkarır. imageio-ffmpeg paketi gerekir
    (pip install imageio-ffmpeg). Başarılıysa True döner."""
    try:
        import importlib
        ffmpeg = importlib.import_module("imageio_ffmpeg").get_ffmpeg_exe()
    except Exception as e:
        print("Video sesi için gerekli paket yok: pip install imageio-ffmpeg", e)
        return False
    try:
        flags = 0x08000000 if os.name == "nt" else 0    # siyah konsol penceresi açılmasın
        r = subprocess.run(
            [ffmpeg, "-y", "-i", video_path, "-vn", "-acodec", "pcm_s16le",
             "-ar", "44100", "-ac", "2", wav_path],
            capture_output=True, creationflags=flags, timeout=180)
        ok = (r.returncode == 0 and os.path.exists(wav_path)
              and os.path.getsize(wav_path) > 1000)
        if not ok:
            err = r.stderr.decode("utf-8", errors="ignore").strip().splitlines()
            print("Ses çıkarma başarısız (videoda ses kanalı olmayabilir):",
                  err[-1] if err else r.returncode)
        return ok
    except Exception as e:
        print("Ses çıkarılamadı:", e)
        return False


def find_audio(original, safe):
    """Önce videonun yanındaki hazır .wav'a bakar (exe'ye gömülü gelir),
    yoksa videodan çıkarıp saklar."""
    pre = os.path.splitext(original)[0] + ".wav"
    if os.path.exists(pre):
        return pre
    vtime = os.path.getmtime(safe)
    name = "sambasmp_" + os.path.splitext(os.path.basename(safe))[0] + ".wav"
    for d in (os.path.dirname(safe), tempfile.gettempdir()):
        wav = os.path.join(d, name)
        try:
            if os.path.exists(wav) and os.path.getmtime(wav) >= vtime:
                return wav
            if extract_audio(safe, wav):
                return wav
        except OSError:
            continue
    return None


class VideoThread(QThread):
    """Videoyu ayrı bir thread'de okur (arayüz donmaz), kareleri resim olarak gönderir.
    Video bitince başa sarar, sonsuz döngüde oynar."""
    frame_ready = pyqtSignal(QImage)
    audio_ready = pyqtSignal(str)    # ses dosyası hazır olunca yolunu gönderir
    looped = pyqtSignal()            # video başa sarınca (sesi de başa almak için)

    def __init__(self, path, size, original=None):
        super().__init__()
        self.path = path
        self.original = original or path
        self.target = size
        self.running = True

    def _prep_audio(self):
        try:
            print("Video sesi hazırlanıyor...")
            wav = find_audio(self.original, self.path)
            if wav:
                self.audio_ready.emit(wav)
            else:
                print("Ses dosyası oluşturulamadı, video sessiz oynayacak.")
        except Exception as e:
            print("Ses hazırlanamadı:", e)

    def set_target(self, w, h):
        self.target = (max(1, w), max(1, h))

    def stop(self):
        self.running = False
        self.wait(2000)

    def run(self):
        cap = cv2.VideoCapture(self.path)
        if not cap.isOpened():
            print("Video açılamadı:", self.path)
            return
        # Sesi görüntüden bağımsız hazırla (ilk seferde birkaç saniye sürebilir)
        threading.Thread(target=self._prep_audio, daemon=True).start()
        fps = cap.get(cv2.CAP_PROP_FPS)
        if not fps or fps < 1 or fps > 240:
            fps = 30.0
        skip = max(0, int(round(fps / 30.0)) - 1)    # 60 fps videoda ara kareleri atla
        delay = 1.0 / (fps / (skip + 1))
        next_t = time.time()

        while self.running:
            ok, frame = cap.read()
            if not ok:
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)     # başa sar
                self.looped.emit()
                ok, frame = cap.read()
                if not ok:
                    break
            for _ in range(skip):
                cap.grab()

            # Ekranı kaplayacak şekilde büyüt, ortadan kırp (görüntü bozulmaz)
            tw, th = self.target
            fh, fw = frame.shape[:2]
            scale = max(tw / fw, th / fh)
            nw = max(tw, int(fw * scale + 0.5))
            nh = max(th, int(fh * scale + 0.5))
            interp = cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR
            frame = cv2.resize(frame, (nw, nh), interpolation=interp)
            x0 = (nw - tw) // 2
            y0 = (nh - th) // 2
            frame = frame[y0:y0 + th, x0:x0 + tw]

            rgb = np.ascontiguousarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            img = QImage(rgb.data, tw, th, 3 * tw, QImage.Format_RGB888).copy()
            self.frame_ready.emit(img)

            next_t += delay
            wait = next_t - time.time()
            if wait > 0:
                time.sleep(wait)
            else:
                next_t = time.time()
        cap.release()


# ==========================================
# 0. ANİMASYONLU BUTON SINIFI
# ==========================================
class AnimatedButton(QPushButton):
    def __init__(self, text, bg_color, hover_color):
        super().__init__(text)
        self.bg_color = QColor(bg_color)
        self.hover_color = QColor(hover_color)
        self.current_color = self.bg_color
        self.setCursor(Qt.PointingHandCursor)

        self.anim = QVariantAnimation(self)
        self.anim.setDuration(250)
        self.anim.valueChanged.connect(self.update_color)

        self.setStyleSheet(self.get_style(self.current_color.name()))

    def enterEvent(self, event):
        self.anim.setStartValue(self.current_color)
        self.anim.setEndValue(self.hover_color)
        self.anim.start()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.anim.setStartValue(self.current_color)
        self.anim.setEndValue(self.bg_color)
        self.anim.start()
        super().leaveEvent(event)

    def update_color(self, color):
        self.current_color = color
        self.setStyleSheet(self.get_style(color.name()))

    def get_style(self, color):
        return f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: 2px solid transparent;
                border-radius: 6px;
                padding: 13px;
                font-size: 16px;
                font-weight: bold;
                letter-spacing: 1px;
            }}
            QPushButton:focus {{ border: 2px solid #ffffff; }}
        """

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            self.click()
        else:
            super().keyPressEvent(event)


# ==========================================
# 1. OYUN BAŞLATMA MOTORU
# ==========================================
class LauncherThread(QThread):
    status_signal = pyqtSignal(str)
    progress_signal = pyqtSignal(int)
    max_signal = pyqtSignal(int)
    launch_signal = pyqtSignal(list)

    def __init__(self, username, version):
        super().__init__()
        self.username = username
        self.version = version
        self.server_ip = SERVER_IP
        self.minecraft_directory = os.path.join(os.getenv('APPDATA'), ".sambasmp")

    def run(self):
        callback = {
            "setStatus": lambda text: self.status_signal.emit(text),
            "setProgress": lambda value: self.progress_signal.emit(value),
            "setMax": lambda value: self.max_signal.emit(value)
        }

        self.status_signal.emit("Oyun dosyaları kontrol ediliyor...")

        try:
            minecraft_launcher_lib.install.install_minecraft_version(
                self.version, self.minecraft_directory, callback=callback)
        except Exception as e:
            self.status_signal.emit(f"Hata! İnternet bağlantınızı veya sürümü kontrol edin. ({e})")
            return

        # Mojang logosunu SambaSMP logosuyla değiştirilmiş özel sürümü hazırla
        launch_version = self.version
        try:
            self.status_signal.emit("SambaSMP yükleme ekranı hazırlanıyor...")
            launch_version = self.build_custom_version()
        except Exception as e:
            print("Logo yaması başarısız:", e)
            launch_version = self.version

        try:
            self.prepare_options()

            options = {
                "username": self.username,
                "uuid": "",
                "token": "",
                "jvmArguments": ["-Xmx4G", "-Xms4G"],
                "server": self.server_ip,
                "port": SERVER_PORT,
                "quickPlayMultiplayer": self.server_ip,
                "customLaunchArgs": ["--server", self.server_ip, "--port", SERVER_PORT]
            }

            self.status_signal.emit(f"{self.server_ip} adresine bağlanılıyor...")
            minecraft_command = minecraft_launcher_lib.command.get_minecraft_command(
                launch_version, self.minecraft_directory, options)
            self.launch_signal.emit(minecraft_command)
        except Exception as e:
            self.status_signal.emit(f"Hata! Oyun başlatılamadı. ({e})")

    # ---------- MOJANG LOGOSUNU DEĞİŞTİRME ----------
    # Mojang yükleme ekranı resource pack'ten DEĞİL, doğrudan oyunun .jar dosyasından
    # okunur. Bu yüzden resource pack çalışmıyordu. Burada orijinal sürümü kopyalayıp
    # kopyanın jar'ındaki logoyu değiştiriyoruz (orijinal sürüm bozulmaz).
    def build_logo_texture(self, logo_path):
        img = QImage(logo_path)
        if img.isNull():
            raise RuntimeError("samba.png okunamadı")

        # Yükleme ekranı logoyu 2 yarım olarak çizer: üst yarı = sol taraf, alt yarı = sağ taraf.
        wide = QImage(1024, 256, QImage.Format_ARGB32)
        wide.fill(Qt.transparent)
        scaled = img.scaled(1024, 256, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        p = QPainter(wide)
        p.drawImage((1024 - scaled.width()) // 2, (256 - scaled.height()) // 2, scaled)
        p.end()

        out = QImage(512, 512, QImage.Format_ARGB32)
        out.fill(Qt.transparent)
        p = QPainter(out)
        p.drawImage(0, 0, wide, 0, 0, 512, 256)       # sol yarı -> üst
        p.drawImage(0, 256, wide, 512, 0, 512, 256)   # sağ yarı -> alt
        p.end()

        buf = QBuffer()
        buf.open(QIODevice.WriteOnly)
        out.save(buf, "PNG")
        return bytes(buf.data())

    def build_custom_version(self):
        logo_path = res_path("samba.png")
        if not os.path.exists(logo_path):
            return self.version

        new_id = f"samba-{self.version}"
        src_dir = os.path.join(self.minecraft_directory, "versions", self.version)
        dst_dir = os.path.join(self.minecraft_directory, "versions", new_id)
        os.makedirs(dst_dir, exist_ok=True)

        src_jar = os.path.join(src_dir, f"{self.version}.jar")
        src_json = os.path.join(src_dir, f"{self.version}.json")
        dst_jar = os.path.join(dst_dir, f"{new_id}.jar")
        dst_json = os.path.join(dst_dir, f"{new_id}.json")
        marker = os.path.join(dst_dir, ".samba_sig")

        with open(logo_path, "rb") as f:
            sig = hashlib.sha1(f.read() + PATCH_VERSION.encode()).hexdigest()

        if os.path.exists(dst_jar) and os.path.exists(dst_json) and os.path.exists(marker):
            with open(marker, "r") as f:
                if f.read().strip() == sig:
                    return new_id   # zaten hazır

        texture = self.build_logo_texture(logo_path)
        entry_name = "assets/minecraft/textures/gui/title/mojangstudios.png"
        tmp_jar = dst_jar + ".tmp"

        with zipfile.ZipFile(src_jar, "r") as zin, zipfile.ZipFile(tmp_jar, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                if item.filename == entry_name:
                    continue
                zout.writestr(item, zin.read(item.filename))
            zout.writestr(entry_name, texture)
        os.replace(tmp_jar, dst_jar)

        with open(src_json, "r", encoding="utf-8") as f:
            data = json.load(f)
        data["id"] = new_id
        with open(dst_json, "w", encoding="utf-8") as f:
            json.dump(data, f)

        with open(marker, "w") as f:
            f.write(sig)
        return new_id

    # ---------- options.txt AYARLARI ----------
    def prepare_options(self):
        # Eski denemeden kalan işe yaramaz resource pack'i temizle
        shutil.rmtree(os.path.join(self.minecraft_directory, "resourcepacks", "SambaUI"),
                      ignore_errors=True)

        wanted = {
            # Kırmızı yerine koyu arka plan: logo daha güzel görünür
            "darkMojangStudiosBackground": "true",
        }

        options_path = os.path.join(self.minecraft_directory, "options.txt")
        lines = []
        if os.path.exists(options_path):
            with open(options_path, "r", encoding="utf-8") as f:
                lines = f.read().splitlines()

        found = set()
        new_lines = []
        for line in lines:
            key = line.split(":", 1)[0]
            if key in wanted:
                new_lines.append(f"{key}:{wanted[key]}")
                found.add(key)
            elif key == "resourcePacks" and "SambaUI" in line:
                new_lines.append('resourcePacks:["vanilla"]')
            else:
                new_lines.append(line)
        for key, val in wanted.items():
            if key not in found:
                new_lines.append(f"{key}:{val}")

        with open(options_path, "w", encoding="utf-8") as f:
            f.write("\n".join(new_lines) + "\n")


# ==========================================
# 2. SUNUCU BEKÇİSİ (KICK / BAN / ÇIKIŞ / TEK KİŞİLİK OYUN ENGELLEYİCİ)
# ==========================================
# Mantık:
#  - Oyunun internet bağlantılarına bakar (log kelimelerine güvenmez).
#  - Oyuncu sunucuya girince "girdi" olarak işaretlenir.
#  - Sonrasında sunucu bağlantısı koparsa (ESC->Çık, kick, ban, internet gidince)
#    oyun ANA MENÜYE DÜŞMEDEN kapatılır.
#  - Hiç sunucuya girmezse JOIN_TIMEOUT sonra kapatılır.
#  - Ek olarak tek kişilik dünya (integrated server) başlarsa anında kapatılır.
class GuardThread(QThread):
    game_closed = pyqtSignal()

    def __init__(self, process, log_path):
        super().__init__()
        self.process = process
        self.log_path = log_path
        self.started_at = time.time()
        self.log_file = None

    # --- sunucuya bağlı mı? ---
    def remote_connections(self):
        pid = self.process.pid
        result = []
        if psutil is not None:
            try:
                p = psutil.Process(pid)
                procs = [p] + p.children(recursive=True)
            except psutil.Error:
                return result
            for pr in procs:
                try:
                    fn = getattr(pr, "net_connections", None) or pr.connections
                    for c in fn(kind="tcp"):
                        if c.status == psutil.CONN_ESTABLISHED and c.raddr:
                            result.append((c.raddr.ip, c.raddr.port))
                except psutil.Error:
                    continue
        else:
            try:
                out = subprocess.check_output(
                    ["netstat", "-ano", "-p", "TCP"], text=True, errors="ignore",
                    creationflags=0x08000000)  # CREATE_NO_WINDOW
            except Exception:
                return result
            for line in out.splitlines():
                parts = line.split()
                if (len(parts) >= 5 and parts[0] == "TCP"
                        and parts[3] == "ESTABLISHED" and parts[4] == str(pid)):
                    ip, _, port = parts[2].rpartition(":")
                    try:
                        result.append((ip.strip("[]"), int(port)))
                    except ValueError:
                        pass
        return result

    def is_connected_to_server(self):
        for ip, port in self.remote_connections():
            if ip in ("127.0.0.1", "::1"):
                continue
            if port in (80, 443, 53):   # Mojang/Microsoft web istekleri, sunucu değil
                continue
            return True
        return False

    # --- tek kişilik dünya başladı mı? ---
    def singleplayer_started(self):
        if self.log_file is None:
            try:
                if (os.path.exists(self.log_path)
                        and os.path.getmtime(self.log_path) >= self.started_at - 2):
                    self.log_file = open(self.log_path, "r", encoding="utf-8", errors="ignore")
                else:
                    return False
            except OSError:
                return False
        for _ in range(300):
            line = self.log_file.readline()
            if not line:
                break
            low = line.lower()
            if "[chat]" in low:
                continue
            if "starting integrated minecraft server" in low:
                return True
        return False

    def kill_game(self):
        try:
            self.process.kill()
        except Exception:
            pass

    def run(self):
        joined = False
        lost_since = None

        try:
            while self.process.poll() is None:
                now = time.time()

                if self.singleplayer_started():
                    self.kill_game()
                    break

                if self.is_connected_to_server():
                    joined = True
                    lost_since = None
                elif joined:
                    # Sunucuya girmişti ama bağlantı koptu -> kapat
                    if lost_since is None:
                        lost_since = now
                    elif now - lost_since >= LEAVE_GRACE:
                        self.kill_game()
                        break
                elif now - self.started_at > JOIN_TIMEOUT:
                    # Hiç sunucuya girmedi -> kapat
                    self.kill_game()
                    break

                time.sleep(0.1)
        finally:
            # hata çıksa da latest.log açık kalmasın
            if self.log_file:
                self.log_file.close()
        self.game_closed.emit()


# ==========================================
# 3. PROFESYONEL ARAYÜZ VE BAN KONTROLÜ
# ==========================================
class SambaLauncher(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self.resize(1000, 650)
        self.oldPos = self.pos()

        # Arka plan: video varsa video, yoksa (varsa) resim, o da yoksa koyu renk
        self.current_frame = None
        self.video_thread = None
        self.sound = None
        self.audio_path = None
        self.muted = False
        self.bg_fallback = QPixmap(res_path("arkaplan.jpg"))
        try:
            self.setup_video_background()
        except Exception as e:
            print("Video arka plan başlatılamadı:", e)
            self.video_thread = None

        os.makedirs(os.path.dirname(BANLIST_PATH), exist_ok=True)
        if not os.path.exists(BANLIST_PATH):
            with open(BANLIST_PATH, "w", encoding="utf-8") as f:
                f.write("hileci_oyuncu1\n")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ÜST BAR
        top_bar = QFrame()
        top_bar.setFixedHeight(42)
        top_bar.setStyleSheet("background: rgba(0, 0, 0, 100);")
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(0, 5, 10, 5)
        top_layout.setSpacing(5)

        top_layout.addSpacerItem(QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))

        btn_style = """
            QPushButton { background: transparent; color: #a0a0a0; border: 1px solid rgba(255,255,255,40); border-radius: 4px; font-size: 12px; }
            QPushButton:hover { background: rgba(255, 255, 255, 30); color: white; border: 1px solid rgba(255,255,255,80);}
            QPushButton:focus { color: white; border: 1px solid #ffffff; }
        """

        self.btn_mute = QPushButton("Ses: Açık")
        self.btn_mute.setFixedSize(80, 32)
        self.btn_mute.setStyleSheet(btn_style)
        self.btn_mute.setCursor(Qt.PointingHandCursor)
        self.btn_mute.clicked.connect(self.toggle_mute)
        top_layout.addWidget(self.btn_mute)

        self.btn_min = QPushButton("—")
        self.btn_min.setFixedSize(44, 32)
        self.btn_min.setStyleSheet(btn_style)
        self.btn_min.clicked.connect(self.showMinimized)

        self.btn_close = QPushButton("X")
        self.btn_close.setFixedSize(44, 32)
        self.btn_close.setStyleSheet(btn_style.replace("rgba(255, 255, 255, 30)", "#e74c3c"))
        self.btn_close.clicked.connect(self.close)

        top_layout.addWidget(self.btn_min)
        top_layout.addWidget(self.btn_close)
        for button, name in ((self.btn_mute, "Sesi aç/kapat"), (self.btn_min, "Küçült"), (self.btn_close, "Kapat")):
            button.setAccessibleName(name)
            button.setToolTip(name)
        main_layout.addWidget(top_bar)

        # ORTA ALAN
        center_layout = QVBoxLayout()
        center_layout.setAlignment(Qt.AlignCenter)
        center_layout.setSpacing(5)

        self.logo_label = QLabel()
        self.logo_label.setAlignment(Qt.AlignCenter)
        self.logo_label.setStyleSheet("background: transparent; margin-bottom: 5px;")

        pixmap = QPixmap(res_path("samba.png"))
        if not pixmap.isNull():
            self.logo_label.setPixmap(pixmap.scaledToWidth(380, Qt.SmoothTransformation))
        else:
            self.logo_label.setText("SAMBA LAUNCHER")
            self.logo_label.setStyleSheet("color: white; font-size: 45px; font-weight: bold; background: transparent;")
        self.add_shadow(self.logo_label)
        center_layout.addWidget(self.logo_label)

        title = QLabel("Samba Launcher'a Hoş Geldiniz!")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #ffffff; font-size: 16px; font-weight: bold; background: transparent;")
        self.add_shadow(title)
        center_layout.addWidget(title)

        subtitle = QLabel("Başlamak için giriş yapın:")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #e2e8f0; font-size: 14px; background: transparent; margin-bottom: 15px;")
        self.add_shadow(subtitle)
        center_layout.addWidget(subtitle)

        form_frame = QFrame()
        form_frame.setFixedWidth(420)
        form_frame.setStyleSheet("""
            QFrame { background: rgba(15, 20, 35, 180); border-radius: 10px; border: 1px solid rgba(255, 255, 255, 20); }
        """)

        form_shadow = QGraphicsDropShadowEffect()
        form_shadow.setBlurRadius(20)
        form_shadow.setColor(QColor(0, 0, 0, 200))
        form_shadow.setOffset(0, 5)
        form_frame.setGraphicsEffect(form_shadow)

        form_layout = QVBoxLayout(form_frame)
        form_layout.setContentsMargins(30, 16, 30, 15)
        form_layout.setSpacing(10)

        self.input_style = input_style = """
            QLineEdit {
                background-color: rgba(30, 35, 55, 200); color: #ffffff; border: 1px solid rgba(80, 90, 120, 150);
                border-radius: 6px; padding: 14px 15px; font-size: 15px;
            }
            QLineEdit:focus { border: 1px solid #3e63dd; background-color: rgba(40, 45, 70, 220); }
        """

        label_style = "color: #e2e8f0; font-size: 13px; font-weight: bold; background: transparent; border: none;"
        username_label = QLabel("Kullanıcı Adı")
        username_label.setStyleSheet(label_style)
        form_layout.addWidget(username_label)

        self.username_input = QLineEdit()
        username_label.setBuddy(self.username_input)
        self.username_input.textChanged.connect(lambda: self.username_input.setStyleSheet(self.input_style))
        self.username_input.setPlaceholderText("Kullanıcı Adı")
        self.username_input.setStyleSheet(input_style)
        form_layout.addWidget(self.username_input)

        password_label = QLabel("Şifre")
        password_label.setStyleSheet(label_style)
        form_layout.addWidget(password_label)

        self.password_input = QLineEdit()
        password_label.setBuddy(self.password_input)
        self.password_input.setPlaceholderText("Şifre")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setStyleSheet(input_style)
        form_layout.addWidget(self.password_input)

        self.play_button = AnimatedButton("GİRİŞ YAP", "#3e63dd", "#5a82f5")
        self.play_button.clicked.connect(self.start_game)
        # click() devre dışı düğmede bir şey yapmaz: iş sürerken Enter ikinci kez başlatmaz
        self.username_input.returnPressed.connect(self.play_button.click)
        self.password_input.returnPressed.connect(self.play_button.click)
        form_layout.addWidget(self.play_button)

        self.register_btn = QPushButton("HESAP OLUŞTUR (WEB SİTESİ)")
        self.register_btn.setCursor(Qt.PointingHandCursor)
        self.register_btn.setStyleSheet("""
            QPushButton { background: transparent; color: #60a5fa; border: 1px solid transparent; border-radius: 4px; padding: 4px 8px; font-size: 13px; font-weight: bold; margin-top: 5px; }
            QPushButton:hover { text-decoration: underline; color: #93c5fd; }
            QPushButton:focus { border: 1px solid #93c5fd; }
        """)
        self.register_btn.clicked.connect(lambda: QDesktopServices.openUrl(QUrl("https://zingy-sable-6a955f.netlify.app/#contact")))
        form_layout.addWidget(self.register_btn, alignment=Qt.AlignCenter)

        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setWordWrap(True)
        self.status_label.setStyleSheet("color: #cbd5e1; font-size: 12px; background: transparent; margin-top: 5px;")
        form_layout.addWidget(self.status_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(5)
        self.progress_bar.setStyleSheet("""
            QProgressBar { border: none; background-color: rgba(255,255,255,20); border-radius: 2px;}
            QProgressBar::chunk { background-color: #3e63dd; border-radius: 2px; }
        """)
        self.progress_bar.setVisible(False)     # iş başlayana kadar gizli
        form_layout.addWidget(self.progress_bar)

        center_layout.addWidget(form_frame, alignment=Qt.AlignCenter)
        main_layout.addLayout(center_layout)

        # ALT BİLGİ
        main_layout.addSpacerItem(QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding))

        footer = QLabel("Hesabınız yok mu? Web sitemizden ücretsiz hesap oluşturabilirsiniz.")
        footer.setAlignment(Qt.AlignCenter)
        footer.setStyleSheet("color: #e2e8f0; font-size: 13px; background: transparent; margin-bottom: 25px;")
        self.add_shadow(footer)
        main_layout.addWidget(footer)

        order = (self.username_input, self.password_input, self.play_button, self.register_btn,
                 self.btn_mute, self.btn_min, self.btn_close)
        for first, second in zip(order, order[1:]):
            QWidget.setTabOrder(first, second)
        self.username_input.setFocus()

    def add_shadow(self, widget):
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(8)
        shadow.setColor(QColor(0, 0, 0, 200))
        shadow.setOffset(1, 2)
        widget.setGraphicsEffect(shadow)

    def setup_video_background(self):
        if cv2 is None:
            print("opencv-python yüklü değil, video oynatılamıyor (pip install opencv-python)")
            return
        video_path = find_video()
        if not video_path:
            return
        safe = safe_video_path(video_path)
        self.video_thread = VideoThread(safe, (self.width(), self.height()), original=video_path)
        self.video_thread.frame_ready.connect(self.on_video_frame)
        self.video_thread.audio_ready.connect(self.on_audio_ready)
        self.video_thread.looped.connect(self.on_video_loop)
        self.video_thread.start()

    def stop_video(self):
        self.stop_audio()
        if self.video_thread is not None:
            self.video_thread.stop()
            self.video_thread = None

    # ---------- SES ----------
    def play_audio(self):
        """Sesi baştan çalar (Windows'ta winsound, yoksa Qt ile). Sonsuz döngüde."""
        if self.muted or not self.audio_path:
            return
        if winsound is not None:
            try:
                winsound.PlaySound(self.audio_path,
                                   winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP)
                return
            except Exception as e:
                print("winsound ile ses çalınamadı:", e)
        if QSoundEffect is not None:
            if self.sound is None:
                self.sound = QSoundEffect(self)
                self.sound.setSource(QUrl.fromLocalFile(self.audio_path))
                self.sound.setLoopCount(QSoundEffect.Infinite)
                self.sound.setVolume(0.7)
            self.sound.stop()
            self.sound.play()
        else:
            print("Ses çalıcı bulunamadı, video sessiz.")

    def stop_audio(self):
        if winsound is not None:
            try:
                winsound.PlaySound(None, winsound.SND_PURGE)
            except Exception:
                pass
        if self.sound is not None:
            self.sound.stop()

    def on_audio_ready(self, path):
        if self.video_thread is None or self.audio_path:
            return
        self.audio_path = path
        print("Ses dosyası hazır, çalınıyor:", path)
        self.play_audio()

    def on_video_loop(self):
        # Video başa sarınca ses de baştan çalınır, böylece kaymaz
        self.play_audio()

    def toggle_mute(self):
        self.muted = not self.muted
        if self.muted:
            self.stop_audio()
        else:
            self.play_audio()
        self.btn_mute.setText("Ses: Kapalı" if self.muted else "Ses: Açık")

    def on_video_frame(self, img):
        self.current_frame = img
        self.update()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.video_thread is not None:
            self.video_thread.set_target(self.width(), self.height())

    def closeEvent(self, event):
        self.stop_video()
        super().closeEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        r = self.rect()
        if self.current_frame is not None:
            painter.drawImage(r, self.current_frame)
        elif not self.bg_fallback.isNull():
            painter.drawPixmap(r, self.bg_fallback.scaled(self.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation))
        else:
            painter.fillRect(r, QColor("#0d0d12"))

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.oldPos = event.globalPos()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton:
            delta = QPoint(event.globalPos() - self.oldPos)
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self.oldPos = event.globalPos()

    # BAN KONTROL SİSTEMİ
    def check_if_banned(self, username):
        if os.path.exists(BANLIST_PATH):
            with open(BANLIST_PATH, "r", encoding="utf-8") as file:
                banned_players = file.read().lower().splitlines()
            if username.lower() in banned_players:
                return True
        return False

    def mark_username_error(self):
        self.username_input.setStyleSheet(self.input_style + "QLineEdit, QLineEdit:focus { border: 1px solid #ef4444; }")
        self.username_input.setFocus()

    def start_game(self):
        username = self.username_input.text().strip()

        if len(username) < 3:
            self.status_label.setText("Lütfen geçerli bir kullanıcı adı girin.")
            self.status_label.setStyleSheet("color: #ef4444; font-size: 13px; font-weight: bold; background: transparent;")
            self.mark_username_error()
            return

        if self.check_if_banned(username):
            self.status_label.setText("⛔ BU HESAP SUNUCUDAN UZAKLAŞTIRILDI!")
            self.status_label.setStyleSheet("color: #ef4444; font-size: 14px; font-weight: bold; background: transparent;")
            self.mark_username_error()
            return

        self.play_button.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.play_button.setText("BAĞLANILIYOR...")
        self.play_button.setStyleSheet("QPushButton { background-color: #475569; color: white; border-radius: 6px; padding: 15px; font-size: 16px; font-weight: bold; }")

        self.status_label.setText("SambaSMP ayarlanıyor, lütfen bekleyin...")
        self.status_label.setStyleSheet("color: #cbd5e1; font-size: 12px; background: transparent;")

        self.thread = LauncherThread(username, "1.21.11")
        self.thread.status_signal.connect(self.status_label.setText)
        self.thread.max_signal.connect(self.progress_bar.setMaximum)
        self.thread.progress_signal.connect(self.progress_bar.setValue)
        self.thread.launch_signal.connect(self.launch_minecraft)
        self.thread.start()

    def launch_minecraft(self, command):
        self.status_label.setText("Oyun başlatılıyor!")
        self.hide()
        self.stop_video()    # oyun açılırken video bilgisayarı yormasın

        process = subprocess.Popen(command)

        appdata = os.getenv('APPDATA')
        log_path = os.path.join(appdata, ".sambasmp", "logs", "latest.log")

        self.guard = GuardThread(process, log_path)
        self.guard.game_closed.connect(QApplication.quit)
        self.guard.start()


if __name__ == "__main__":
    # build.bat bu seçenekle videonun sesini önceden .wav'a çıkarır (exe'ye gömmek için)
    if "--extract-audio" in sys.argv:
        v = find_video()
        if not v:
            print("Video bulunamadı, ses çıkarılmadı.")
        else:
            sv = safe_video_path(v)
            tmp_wav = os.path.splitext(sv)[0] + "_tmp.wav"
            if extract_audio(sv, tmp_wav):
                shutil.copyfile(tmp_wav, os.path.splitext(v)[0] + ".wav")
                os.remove(tmp_wav)
                print("Ses çıkarıldı:", os.path.splitext(v)[0] + ".wav")
            else:
                print("Videoda ses yok ya da imageio-ffmpeg kurulu değil, sessiz derlenecek.")
        sys.exit(0)

    app = QApplication(sys.argv)
    launcher = SambaLauncher()
    launcher.show()
    sys.exit(app.exec_())