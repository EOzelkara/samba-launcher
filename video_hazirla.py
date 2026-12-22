"""Derleme adımı: arka plan videosunu küçültür (sessiz H.264, en çok 1080 px genişlik).

Kullanım: python video_hazirla.py [kaynak_video]
Kaynak verilmezse bu klasördeki backroundvideo.* kullanılır. Kaynak dosya değiştirilmez.
"""
import glob
import os
import subprocess
import sys

KOK = os.path.dirname(os.path.abspath(__file__))
CIKTI = os.path.join(KOK, "paket", "backroundvideo.mp4")


def kaynak_bul(arguman):
    if arguman:
        return arguman
    for ad in ("backroundvideo", "backgroundvideo"):
        for uzanti in ("mp4", "mov", "avi", "wmv", "mkv", "webm", "m4v"):
            bulunan = glob.glob(os.path.join(KOK, f"{ad}.{uzanti}"))
            if bulunan:
                return bulunan[0]
    return None


def main():
    kaynak = kaynak_bul(sys.argv[1] if len(sys.argv) > 1 else None)
    if os.path.exists(CIKTI):
        os.remove(CIKTI)
    if not kaynak:
        print("UYARI: arka plan videosu bulunamadı, video olmadan derlenecek.")
        return 0
    if not os.path.isfile(kaynak):
        print("HATA: video dosyası yok:", kaynak)
        return 1
    import imageio_ffmpeg      # yalnızca derlemede kullanılır, exe'ye girmez
    os.makedirs(os.path.dirname(CIKTI), exist_ok=True)
    komut = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-i", kaynak, "-an",
             "-vf", "scale='min(1080,iw)':-2", "-c:v", "libx264", "-preset", "slow", "-crf", "26",
             "-maxrate", "4M", "-bufsize", "8M", "-pix_fmt", "yuv420p", "-movflags", "+faststart", CIKTI]
    if subprocess.run(komut).returncode != 0:
        print("HATA: video küçültülemedi.")
        return 1
    print(f"Video hazır: {os.path.getsize(CIKTI) / 1048576:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
