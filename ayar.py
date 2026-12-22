"""Launcher ayarları: .sambasmp/launcher.json (sunucu adresi ve ses seçimi). Şifre burada tutulmaz."""
import json
import os

OYUN_KLASORU = os.path.join(os.getenv("APPDATA") or os.path.expanduser("~"), ".sambasmp")
AYAR_DOSYASI = os.path.join(OYUN_KLASORU, "launcher.json")


def oku(yol=None):
    try:
        with open(yol or AYAR_DOSYASI, encoding="utf-8") as f:
            veri = json.load(f)
        return veri if isinstance(veri, dict) else {}
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as e:
        print("Ayar dosyası okunamadı, varsayılanlar kullanılıyor:", e)
        return {}


def yaz(degisen, yol=None):
    """Verilen anahtarları kaydeder; değeri None olan anahtar silinir. Başarılıysa True."""
    yol = yol or AYAR_DOSYASI
    veri = oku(yol)
    for anahtar, deger in degisen.items():
        if deger is None:
            veri.pop(anahtar, None)
        else:
            veri[anahtar] = deger
    try:
        os.makedirs(os.path.dirname(yol), exist_ok=True)
        with open(yol, "w", encoding="utf-8") as f:
            json.dump(veri, f, ensure_ascii=False, indent=2)
        return True
    except OSError as e:
        print("Ayar kaydedilemedi:", e)
        return False
