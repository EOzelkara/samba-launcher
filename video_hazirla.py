"""Derleme adımı: arka plan videosunu hazırlar (sessiz H.264, 960x544, 30 fps).

Kullanım: python video_hazirla.py [klip1 klip2 ...]
Tek klip verilirse yalnızca küçültülür. Birden çok klip verilirse sırayla bağlanır: aralara
pikselleşme geçişi konur ve son klip yine ilkine geçer, böylece döngüde dikiş görünmez.
Klip verilmezse bu klasördeki backroundvideo.* kullanılır. Kaynak dosyalar değiştirilmez.
"""
import glob
import os
import re
import subprocess
import sys

KOK = os.path.dirname(os.path.abspath(__file__))
CIKTI = os.path.join(KOK, "paket", "backroundvideo.mp4")
GEN, YUK = 960, 544         # launcher'daki video alanı
FPS = 30
GECIS = 0.8                 # saniye


def kaynak_bul(argumanlar):
    if argumanlar:
        return list(argumanlar)
    for ad in ("backroundvideo", "backgroundvideo"):
        for uzanti in ("mp4", "mov", "avi", "wmv", "mkv", "webm", "m4v"):
            bulunan = glob.glob(os.path.join(KOK, f"{ad}.{uzanti}"))
            if bulunan:
                return bulunan[:1]
    return []


def sure_oku(ffmpeg, yol):
    """Klibin süresi (saniye); ffmpeg'in bilgi çıktısından okunur."""
    cikti = subprocess.run([ffmpeg, "-hide_banner", "-i", yol], capture_output=True).stderr
    bulunan = re.search(rb"Duration: (\d+):(\d+):(\d+(?:\.\d+)?)", cikti)
    if not bulunan:
        raise ValueError(f"süre okunamadı: {yol}")
    s, d, sn = bulunan.groups()
    return int(s) * 3600 + int(d) * 60 + float(sn)


def filtre_kur(sureler):
    """Klip süreleri için ffmpeg filtre grafiği; çıkış etiketi [v]."""
    duzelt = (f"scale={GEN}:{YUK}:force_original_aspect_ratio=increase,crop={GEN}:{YUK},"
              f"fps={FPS},setsar=1,format=yuv420p,settb=AVTB")
    n = len(sureler)
    if n == 1:
        return f"[0:v]{duzelt}[v]"
    # ilk klip sona bir kez daha eklenir: döngü, ilk klibin içinde kapanır
    parcalar = [f"[{i}:v]{duzelt}[k{i}]" for i in range(n + 1)]
    onceki, uzunluk = "k0", sureler[0]
    for i in range(1, n + 1):
        kayma = uzunluk - GECIS
        parcalar.append(f"[{onceki}][k{i}]xfade=transition=pixelize:duration={GECIS}:offset={kayma:.3f}[x{i}]")
        onceki, uzunluk = f"x{i}", kayma + (sureler[i] if i < n else GECIS)
    # baştaki GECIS kadarı atılır; son kare, ilk karenin hemen öncesine denk gelir
    parcalar.append(f"[{onceki}]trim=start={GECIS}:end={uzunluk:.3f},setpts=PTS-STARTPTS[v]")
    return ";".join(parcalar)


def main():
    kaynaklar = kaynak_bul(sys.argv[1:])
    if os.path.exists(CIKTI):
        os.remove(CIKTI)
    if not kaynaklar:
        print("UYARI: arka plan videosu bulunamadı, video olmadan derlenecek.")
        return 0
    for yol in kaynaklar:
        if not os.path.isfile(yol):
            print("HATA: video dosyası yok:", yol)
            return 1
    import imageio_ffmpeg      # yalnızca derlemede kullanılır, exe'ye girmez
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    try:
        sureler = [sure_oku(ffmpeg, yol) for yol in kaynaklar]
    except ValueError as e:
        print("HATA:", e)
        return 1
    if len(kaynaklar) > 1 and min(sureler) <= 2 * GECIS:
        print(f"HATA: geçiş için her klip {2 * GECIS:.1f} saniyeden uzun olmalı.")
        return 1
    girdiler = kaynaklar + kaynaklar[:1] if len(kaynaklar) > 1 else kaynaklar
    os.makedirs(os.path.dirname(CIKTI), exist_ok=True)
    komut = [ffmpeg, "-y", "-loglevel", "error"]
    for yol in girdiler:
        komut += ["-i", yol]
    komut += ["-filter_complex", filtre_kur(sureler), "-map", "[v]", "-an", "-c:v", "libx264",
              "-preset", "slow", "-crf", "26", "-maxrate", "4M", "-bufsize", "8M",
              "-pix_fmt", "yuv420p", "-movflags", "+faststart", CIKTI]
    if subprocess.run(komut).returncode != 0:
        print("HATA: video hazırlanamadı.")
        return 1
    print(f"Video hazır: {os.path.getsize(CIKTI) / 1048576:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
