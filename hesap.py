"""Web sitesi hesabıyla giriş (Supabase). Şifre ve jeton hiçbir yere yazılmaz."""
import http.client
import json
import re
import urllib.error
import urllib.request

SUPABASE_URL = "https://wpuztiowkulquwyilysa.supabase.co"
# Herkese açık (publishable) anahtar; sitedekiyle aynı. Gizli anahtar buraya konmaz.
ANAHTAR = "sb_publishable_BHoDumtLY3kHP6xMKkEaLw_L7fN_Drc"
AD_DESENI = re.compile(r"[A-Za-z0-9_]{3,16}")
ZAMAN_ASIMI = 12

YANLIS = "Kullanıcı adı veya şifre yanlış."
COK_DENEME = "Çok fazla deneme yapıldı. Birkaç dakika bekleyip tekrar dene."
SUNUCU_HATASI = "Hesap sunucusu şu an yanıt vermiyor (HTTP {kod}). Biraz sonra tekrar dene."
AG_HATASI = "Hesap sunucusuna ulaşılamadı. İnternet bağlantını kontrol edip tekrar dene."
BOZUK = "Hesap sunucusundan anlaşılmayan bir cevap geldi. Biraz sonra tekrar dene."
AD_YOK = "Hesabına bağlı oyuncu adı bulunamadı. Siteden hesabını kontrol et."


class GirisHatasi(Exception):
    pass


def eposta(ad):
    return f"{ad.lower()}@oyuncu.sambasmp.invalid"


def _istek(url, anahtar, jeton=None, govde=None, yontem="GET"):
    basliklar = {"apikey": anahtar}
    if jeton:
        basliklar["Authorization"] = "Bearer " + jeton
    veri = None
    if govde is not None:
        basliklar["Content-Type"] = "application/json"
        veri = json.dumps(govde).encode("utf-8")
    istek = urllib.request.Request(url, data=veri, headers=basliklar, method=yontem)
    with urllib.request.urlopen(istek, timeout=ZAMAN_ASIMI) as yanit:
        ham = yanit.read(1_000_000)
    return json.loads(ham) if ham else None


def giris(ad, sifre, url=None, anahtar=ANAHTAR):
    """Doğruysa hesabın oyuncu adını döner, sonra oturumu kapatır. Yanlışsa GirisHatasi."""
    url = url or SUPABASE_URL
    if not AD_DESENI.fullmatch(ad) or not sifre:
        raise GirisHatasi(YANLIS)
    jeton = None
    # Hata nesneleri (istek gövdesini ya da jetonu taşıyabilir) mesaja ve zincire alınmaz.
    try:
        oturum = _istek(f"{url}/auth/v1/token?grant_type=password", anahtar,
                        govde={"email": eposta(ad), "password": sifre}, yontem="POST")
        jeton = oturum["access_token"]
        kimlik = oturum["user"]["id"]
        if not re.fullmatch(r"[0-9a-fA-F-]{36}", kimlik):
            raise GirisHatasi(BOZUK)
        # Ad, kullanıcının değiştirebildiği user_metadata'dan değil tablodan okunur (RLS: kendi satırı)
        satirlar = _istek(f"{url}/rest/v1/oyuncular?select=ad&id=eq.{kimlik}", anahtar, jeton=jeton)
        if not satirlar:
            raise GirisHatasi(AD_YOK)
        oyuncu = satirlar[0]["ad"]
        if not AD_DESENI.fullmatch(oyuncu):
            raise GirisHatasi(BOZUK)
        return oyuncu
    except urllib.error.HTTPError as e:
        if e.code == 429:
            raise GirisHatasi(COK_DENEME) from None
        if e.code == 400 and jeton is None:
            raise GirisHatasi(YANLIS) from None
        raise GirisHatasi(SUNUCU_HATASI.format(kod=e.code)) from None
    except (OSError, http.client.HTTPException):
        raise GirisHatasi(AG_HATASI) from None
    except (ValueError, KeyError, TypeError, IndexError):
        raise GirisHatasi(BOZUK) from None
    finally:
        if jeton:
            try:
                _istek(f"{url}/auth/v1/logout?scope=local", anahtar, jeton=jeton, yontem="POST")
            except (OSError, ValueError, http.client.HTTPException) as e:
                print("Oturum kapatılamadı:", type(e).__name__)
