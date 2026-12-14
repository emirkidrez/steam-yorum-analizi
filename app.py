import streamlit as st  # Web arayüzü oluşturma kütüphanesi (sitemizin iskeleti)
import streamlit.components.v1 as components  # Canlı tuş dinleyici JavaScript bileşeni (yazarken anında öneri için)
import requests  # İnternetten Steam API verisi çekme
import json  # Yapay zekadan gelen JSON cevabını okuma
import pandas as pd  # Tablo ve istatistik hesaplama (korelasyon ve gruplama için)
import time  # İstekler arası bekleme süresi (hata alınca biraz bekleyip tekrar denemek için)
import os  # Sistem ortam değişkenlerini okuma
import re  # Sayfa kaynağından geliştirici ve tür bilgisi ayıklama aracı
from urllib.parse import quote  # Arama kelimesindeki boşlukları ve Türkçe harfleri link formatına çevirir
from google import genai  # Gemini yapay zeka bağlantısı (yorum analizi için aldık)
from google.genai import types  # Yapay zekanın cevabını düzenli kartlara bölmek için ayar

# Tarayıcı sekmesi başlığı ve geniş ekran düzeni
st.set_page_config(page_title="Steam İnceleme Analizi", layout="wide", initial_sidebar_state="collapsed")  # Siteyi geniş ekran ve karanlık temaya uygun açar

# Arayüzün karanlık tema ve minimalist tasarımını belirleyen CSS blokları
st.markdown("""
<style>
    .stApp { background-color: #0d1117; color: #c9d1d9; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; } /* Ana sayfa koyu arka planı */
    .block-container { max-width: 1160px; padding-top: 2rem; padding-bottom: 3rem; } /* Sayfa genişliği ve kenar boşluğu */
    h1, h2, h3, h4 { color: #f0f6fc !important; font-weight: 600 !important; letter-spacing: -0.02em; } /* Başlık yazı tipi ve rengi */
    .command-title { font-size: 1.75rem; font-weight: 700; color: #f0f6fc; margin-bottom: 0.25rem; letter-spacing: -0.02em; } /* Üst ana başlık boyutu */
    .command-subtitle { font-size: 0.92rem; color: #8b949e; margin-bottom: 1.3rem; } /* Üst alt başlık rengi */
    .field-label { font-size: 0.76rem; font-weight: 600; color: #8b949e; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 6px; display: block; } /* Giriş kutusu üst etiket stili */
    .stTextInput > div > div, .stSelectbox > div > div { background-color: #161b22 !important; color: #f0f6fc !important; border: 1px solid #30363d !important; border-radius: 6px !important; height: 42px !important; box-shadow: none !important; } /* Giriş ve seçim kutuları dış çerçeve stili */
    .stTextInput > div > div > input { background-color: #161b22 !important; color: #f0f6fc !important; } /* Metin giriş kutusu iç arka planı */
    .stTextInput > div > div > input::placeholder { color: #8b949e !important; opacity: 1 !important; } /* Yer tutucu yazı rengi */
    .stTextInput > div > div:focus-within, .stSelectbox > div > div:focus-within { border-color: #58a6ff !important; } /* Odaklanınca mavi çerçeve */
    .stButton > button { background-color: #f0f6fc; color: #0d1117; border: 1px solid #f0f6fc; border-radius: 6px; font-weight: 600; height: 42px; width: 100%; } /* Ana aksiyon butonu tasarımı */
    .stButton > button:hover { background-color: #ffffff; color: #0d1117; } /* Buton üzerine gelince renk */

    /* Sol üst geri dönüş ve vitrin incele butonlarını koyu tema ile uyumlu hale getirir */
    [data-testid="stHorizontalBlock"] > div:first-child .stButton > button,
    .stButton > button[kind="secondary"] { background-color: #161b22 !important; color: #f0f6fc !important; border: 1px solid #30363d !important; font-size: 0.88rem !important; height: 38px !important; }
    [data-testid="stHorizontalBlock"] > div:first-child .stButton > button:hover,
    .stButton > button[kind="secondary"]:hover { border-color: #58a6ff !important; color: #58a6ff !important; background-color: #1c2128 !important; }

    /* Bilgi butonu (Popover) taşma önleyici ve ferah tasarım */
    [data-testid="stPopover"] > button { background-color: #161b22 !important; color: #8b949e !important; border: 1px solid #30363d !important; border-radius: 6px !important; height: 42px !important; width: 100% !important; padding: 0 8px !important; font-size: 0.85rem !important; font-weight: 600 !important; display: flex !important; align-items: center !important; justify-content: center !important; gap: 4px !important; }
    [data-testid="stPopover"] > button:hover { border-color: #58a6ff !important; color: #58a6ff !important; }
    [data-testid="stPopover"] > button svg { width: 14px !important; height: 14px !important; flex-shrink: 0 !important; }

    .steam-search-row { display: flex; align-items: center; gap: 14px; background-color: #161b22; border: 1px solid #21262d; border-radius: 6px; padding: 8px 12px; margin-bottom: 6px; height: 62px; box-sizing: border-box; } /* Steam tarzı kapaklı arama satırı */
    .steam-search-thumb { width: 120px; height: 45px; object-fit: cover; border-radius: 4px; border: 1px solid #30363d; flex-shrink: 0; } /* Arama satırı küçük kapak görseli */
    .steam-search-info { flex-grow: 1; overflow: hidden; } /* Arama satırı metin kapsayıcısı */
    .steam-search-name { font-size: 0.92rem; font-weight: 600; color: #f0f6fc; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; margin: 0; } /* Arama satırı oyun adı */
    .steam-search-meta { font-size: 0.78rem; color: #8b949e; margin: 2px 0 0 0; } /* Arama satırı fiyat ve AppID */
    .showcase-card { background-color: #161b22; border: 1px solid #21262d; border-radius: 8px; overflow: hidden; margin-bottom: 8px; transition: border-color 0.2s; } /* Vitrin oyun kartı çerçevesi */
    .showcase-card:hover { border-color: #30363d; } /* Vitrin kartı üzerine gelince kenarlık */
    .showcase-img { width: 100%; height: 105px; object-fit: cover; display: block; } /* Vitrin kartı kapak görseli */
    .showcase-body { padding: 10px 12px; } /* Vitrin kartı metin boşluğu */
    .showcase-title { font-size: 0.9rem; font-weight: 600; color: #f0f6fc; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; margin: 0; } /* Vitrin kartı oyun adı */
    .showcase-tag { font-size: 0.75rem; color: #8b949e; margin-top: 2px; } /* Vitrin kartı tür etiketi */
    .steam-hero-container { position: relative; width: 100%; height: 270px; border-radius: 10px; overflow: hidden; background-color: #161b22; border: 1px solid #30363d; margin-top: 0.8rem; margin-bottom: 1rem; } /* Üst büyük kütüphane banner alanı */
    .steam-hero-bg { width: 100%; height: 100%; object-fit: cover; object-position: center; filter: brightness(0.82); transition: filter 0.2s; } /* Büyük kapak arka plan resmi */
    .steam-hero-fallback { filter: blur(6px) brightness(0.5); transform: scale(1.05); } /* Hero yoksa bulanıklaştırılmış yedek kapak efekti */
    .steam-hero-gradient { position: absolute; inset: 0; background: linear-gradient(90deg, rgba(13,17,23,0.96) 0%, rgba(13,17,23,0.6) 50%, rgba(13,17,23,0.15) 100%); } /* Kapak üzeri karanlık geçiş efekti */
    .steam-logo-overlay { position: absolute; bottom: 26px; left: 30px; max-height: 120px; max-width: 340px; object-fit: contain; z-index: 2; } /* Şeffaf PNG oyun logosu konumu */
    .steam-fallback-title { position: absolute; bottom: 28px; left: 32px; font-size: 2.1rem; font-weight: 700; color: #f0f6fc; text-shadow: 0 2px 12px rgba(0,0,0,0.8); z-index: 2; } /* Logo yoksa yedek oyun başlığı */
    .meta-strip { display: flex; align-items: center; justify-content: space-between; background-color: #161b22; border: 1px solid #21262d; border-radius: 8px; padding: 12px 18px; margin-bottom: 1.5rem; } /* Kapak altı oyun bilgi şeridi */
    .meta-left { display: flex; align-items: center; gap: 14px; } /* Bilgi şeridi sol hizalama */
    .meta-icon { width: 64px; height: 36px; border-radius: 5px; object-fit: cover; border: 1px solid #30363d; } /* Küçük yatay oyun ikonu */
    .meta-title { font-size: 1.05rem; font-weight: 600; color: #f0f6fc; margin: 0; } /* Bilgi şeridi oyun başlığı */
    .meta-sub { font-size: 0.82rem; color: #8b949e; margin: 0; } /* Geliştirici ve AppID alt bilgisi */
    .meta-link { color: #58a6ff !important; text-decoration: none; font-size: 0.85rem; font-weight: 500; padding: 6px 12px; border: 1px solid #30363d; border-radius: 6px; background-color: #0d1117; } /* Steam mağaza sayfası link butonu */
    .ai-box { background-color: #161b22; border: 1px solid #30363d; border-left: 3px solid #58a6ff; border-radius: 8px; padding: 22px; margin-top: 1rem; margin-bottom: 1.5rem; } /* Yapay zeka analiz sonuç kutusu */
    .ai-box-acimasiz { background-color: #161b22; border: 1px solid #30363d; border-left: 3px solid #f85149; border-radius: 8px; padding: 22px; margin-top: 1rem; margin-bottom: 1.5rem; } /* Acımasız mod kırmızı vurgulu analiz kutusu */
    .ai-box-title { font-size: 1.1rem; font-weight: 600; color: #f0f6fc; margin-bottom: 14px; border-bottom: 1px solid #21262d; padding-bottom: 8px; } /* Yapay zeka kutusu ana başlığı */
    .ai-section-label { font-size: 0.85rem; font-weight: 600; color: #58a6ff; text-transform: uppercase; letter-spacing: 0.04em; margin-top: 12px; margin-bottom: 4px; } /* Yapay zeka alt kategori başlığı */
    .ai-section-label-red { font-size: 0.85rem; font-weight: 600; color: #f85149; text-transform: uppercase; letter-spacing: 0.04em; margin-top: 12px; margin-bottom: 4px; } /* Acımasız mod alt başlık rengi */
    .ai-section-text { font-size: 0.93rem; color: #c9d1d9; line-height: 1.55; margin-bottom: 8px; } /* Yapay zeka analiz açıklama metni */
    .loading-screen { display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 62vh; background-color: #161b22; border: 1px solid #21262d; border-radius: 12px; padding: 48px 24px; text-align: center; margin-top: 1.5rem; } /* Tam ekran sade yükleme kartı */
    .loading-spinner { width: 42px; height: 42px; border: 3px solid #30363d; border-top-color: #f0f6fc; border-radius: 50%; animation: spin 0.8s linear infinite; margin-bottom: 18px; } /* Dönen yükleme halkası */
    @keyframes spin { to { transform: rotate(360deg); } } /* Yükleme halkası dönüş animasyonu */
    .kor-card { background-color: #161b22; border: 1px solid #21262d; border-left: 3px solid #3fb950; border-radius: 8px; padding: 16px 20px; margin-bottom: 1rem; } /* Korelasyon özet bilgi kutusu */
    [data-testid="stMetric"] { background-color: #161b22; border: 1px solid #21262d; border-top: 2px solid #30363d; border-radius: 8px; padding: 16px 18px; } /* Özet istatistik kartı çerçevesi */
    [data-testid="stMetricLabel"] { color: #8b949e !important; font-size: 0.82rem !important; } /* İstatistik kartı etiket rengi */
    [data-testid="stMetricValue"] { color: #f0f6fc !important; font-size: 1.65rem !important; } /* İstatistik kartı büyük sayı değeri */
    div[data-testid="stRadio"] > div { background-color: #161b22; padding: 8px 14px; border-radius: 8px; border: 1px solid #21262d; display: inline-flex; gap: 16px; } /* Yorum filtreleme buton grubu kutusu */
    div[data-testid="InputInstructions"] { display: none !important; } /* "Press Enter to apply" etiketini gizler */
    iframe[height="0"] { display: none !important; } /* Görünmez yardımcı script çerçevesini gizler */
</style>
""", unsafe_allow_html=True)  # Özel CSS kurallarını arayüze uygular

# Referans vitrin oyunları için ağ engeli olsa bile hazır duran yedek geliştirici ve tür bilgileri
VITRIN_YEDEK_BILGI = {  # Yerel ağ store.steampowered.com'u engellerse buradan okur
    "254700": {"ad": "Resident Evil 4 (2014)", "gelistirici": "Capcom", "turler": ["Aksiyon", "Macera"]},  # RE4 yedek bilgisi
    "730": {"ad": "Counter-Strike 2", "gelistirici": "Valve", "turler": ["Aksiyon", "Oynaması Ücretsiz"]},  # CS2 yedek bilgisi
    "413150": {"ad": "Stardew Valley", "gelistirici": "ConcernedApe", "turler": ["Bağımsız Yapımcı", "RYO", "Simülasyon"]},  # Stardew yedek bilgisi
    "292030": {"ad": "The Witcher 3: Wild Hunt", "gelistirici": "CD PROJEKT RED", "turler": ["RYO"]},  # Witcher 3 yedek bilgisi
    "603850": {"ad": "Age of History II", "gelistirici": "Łukasz Jakowski", "turler": ["Bağımsız Yapımcı", "Strateji"]}  # Age of History II yedek bilgisi
}  # Yedek bilgi sözlüğünü kapattık

if "secili_appid" not in st.session_state:  # Hafızada seçili AppID yoksa
    st.session_state.secili_appid = "254700"  # Varsayılan olarak RE4 ID'sini atar
if "secili_oyun_adi" not in st.session_state:  # Hafızada seçili oyun adı yoksa
    st.session_state.secili_oyun_adi = ""  # Başlangıçta boş bırakır
if "sayfa_modu" not in st.session_state:  # Hafızada sayfa görünüm modu yoksa
    st.session_state.sayfa_modu = "vitrin"  # Açılışta vitrin ekranını gösterir
if "onbellek_veri" not in st.session_state:  # Hafızada çekilmiş veri önbelleği yoksa
    st.session_state.onbellek_veri = None  # Önbelleği boş olarak başlatır
if "arama_onbellegi" not in st.session_state:  # Aynı kelimeyi tekrar aramamak için önbellek yoksa
    st.session_state.arama_onbellegi = {}  # Kelime bazlı arama önbelleğini başlatır
if "arama_versiyon" not in st.session_state:  # Ana sayfaya dönünce arama kutusunu sıfırlama sayacı yoksa
    st.session_state.arama_versiyon = 0  # Başlangıç versiyonunu sıfır olarak atar
if "aktif_limit" not in st.session_state:  # Seçilen yorum sayısını hafızada tutar
    st.session_state.aktif_limit = 200  # Varsayılan 200 yorum ayarlar
if "aktif_mod" not in st.session_state:  # Seçilen örneklem modunu hafızada tutar
    st.session_state.aktif_mod = "guncel"  # Varsayılan doğal mod ayarlar

def oyun_sec(yeni_id, yeni_ad=""):  # Vitrin kartından veya aramadan oyun seçilince çalışır
    st.session_state.secili_appid = str(yeni_id)  # Seçilen oyunun ID'sini hafızaya alır
    st.session_state.secili_oyun_adi = yeni_ad  # Varsa oyunun adını yükleme ekranı için kaydeder
    st.session_state.sayfa_modu = "yukleniyor"  # Ekranı tamamen temizleyip sadece yükleme ekranını açar

def steam_oyun_ara(sorgu_metni):  # Hem Steam Store hem Steam Community üzerinden kapak görselli oyun arar
    anahtar = sorgu_metni.lower()  # Önbellek anahtarı için metni küçük harfe çevirir
    if anahtar in st.session_state.arama_onbellegi:  # Bu kelime daha önce arandıysa önbellekten döner
        return st.session_state.arama_onbellegi[anahtar]  # Anında önbellek sonucunu döndürür

    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"}  # Tarayıcı kimliği

    # 1. Yöntem: Steam Store Search API (Bulut sunucuda fiyat bilgisiyle birlikte çalışır)
    try:  # Önce resmi mağaza aramasını dener
        search_url = "https://store.steampowered.com/api/storesearch/"  # Steam resmi mağaza arama API adresi
        params = {"term": sorgu_metni, "l": "turkish", "cc": "TR"}  # Arama kelimesi ve bölge parametreleri
        res = requests.get(search_url, params=params, headers=headers, timeout=3).json()  # Steam arama sonuçlarını JSON olarak çeker
        sonuclar = []  # Döndürülecek kapaklı oyun listesi
        for item in res.get("items", [])[:6]:  # İlk 6 eşleşen oyunu döngüye alır
            oyun_id = str(item["id"])  # Oyunun benzersiz AppID numarasını alır
            fiyat_bilgi = "Ücretsiz"  # Varsayılan fiyat etiketi atar
            if "price" in item and item["price"]:  # Ücretli bir oyunsa fiyat bilgisini alır
                fiyat_bilgi = f"${item['price']['final'] / 100:.2f}"  # Cent değerini dolara çevirir
            kapak_img = item.get("tiny_image", f"https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/{oyun_id}/header.jpg")  # Steam küçük kapak görseli adresi
            sonuclar.append({"id": oyun_id, "ad": item["name"], "fiyat": fiyat_bilgi, "img": kapak_img})  # Oyun verisini listeye ekler
        if sonuclar:  # Sonuç geldiyse önbelleğe alıp döndürür
            st.session_state.arama_onbellegi[anahtar] = sonuclar  # Önbelleğe yazar
            return sonuclar  # Listeyi döndürür
    except Exception:  # Yerel ağda store.steampowered.com engelliyse yedek servise geçer
        pass  # Devam eder

    # 2. Yöntem (Yedek): Steam Community SearchApps (Yerel ağlarda ve yurt internetinde takılmadan çalışır)
    try:  # İkinci arama servisini dener
        comm_url = f"https://steamcommunity.com/actions/SearchApps/{quote(sorgu_metni)}"  # Steam Community hızlı arama adresi
        res2 = requests.get(comm_url, headers=headers, timeout=4).json()  # JSON listesini çeker
        sonuclar2 = []  # Yedek sonuç listesi
        for item in res2[:6]:  # İlk 6 oyunu döner
            oyun_id = str(item["appid"])  # Oyun ID numarası
            kapak_img = f"https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/{oyun_id}/capsule_sm_120.jpg"  # Küçük kapak adresi
            sonuclar2.append({"id": oyun_id, "ad": item["name"], "fiyat": "Steam Mağazası", "img": kapak_img})  # Listeye ekler
        if sonuclar2:  # Sonuç varsa önbelleğe alıp döndürür
            st.session_state.arama_onbellegi[anahtar] = sonuclar2  # Önbelleğe yazar
            return sonuclar2  # Listeyi döndürür
    except Exception:  # İkisi de yanıt vermezse
        pass  # Boş döner
    return []  # Sonuç yoksa boş liste döndürür

def oyun_detay_ve_gorsel_getir(app_id):  # Steam mağaza bilgilerini, geliştiriciyi ve türleri çeker
    yedek = VITRIN_YEDEK_BILGI.get(str(app_id), {})  # Vitrin oyunlarından biriyse yedek sözlüğü hazır tutar
    oyun_adi = st.session_state.secili_oyun_adi or yedek.get("ad") or f"Uygulama #{app_id}"  # Oyun adını öncelik sırasıyla alır
    gelistirici = yedek.get("gelistirici", "Belirtilmemiş")  # Yedek varsa geliştiriciyi alır
    turler = yedek.get("turler", [])  # Yedek varsa türleri alır
    header_img = f"https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/{app_id}/header.jpg"  # Standart yatay kapak görseli adresi
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"}  # Tarayıcı kimliği
    
    # 1. Yöntem: Resmi mağaza detay API'si
    try:  # Ağ veya API hatası koruması başlatır
        store_url = f"https://store.steampowered.com/api/appdetails?appids={app_id}&l=turkish"  # Steam mağaza detay API adresi
        res = requests.get(store_url, headers=headers, timeout=4).json()  # Mağaza verisini JSON olarak çeker
        if str(app_id) in res and res[str(app_id)].get("success"):  # Veri başarıyla döndüyse içeriği işler
            data = res[str(app_id)]["data"]  # Oyun veri sözlüğünü ayıklar
            oyun_adi = data.get("name", oyun_adi)  # Oyunun resmi adını alır
            gelistiriciler = data.get("developers", [])  # Geliştirici stüdyo listesini alır
            if gelistiriciler:  # Geliştirici listesi boş değilse
                gelistirici = ", ".join(gelistiriciler)  # İsimleri virgülle yan yana birleştirir
            gelen_turler = [g["description"] for g in data.get("genres", [])]  # Oyun tür etiketlerini listeye aktarır
            if gelen_turler:  # Tür listesi boş değilse
                turler = gelen_turler  # Güncel türleri atar
            header_img = data.get("header_image", header_img)  # Güncel mağaza kapak görselini alır
    except Exception:  # Yerel ağ store.steampowered.com'u engellerse yedek yönteme geçer
        try:  # Community sayfasını dener
            comm_hub = f"https://steamcommunity.com/app/{app_id}"  # Oyun topluluk sayfası adresi
            html_metin = requests.get(comm_hub, headers=headers, timeout=4).text  # Sayfa metnini çeker
            baslik_eslesme = re.search(r'<div class="apphub_AppName[^"]*">([^<]+)</div>', html_metin)  # Oyun başlığını ayıklar
            if baslik_eslesme:  # Başlık bulunduysa günceller
                oyun_adi = baslik_eslesme.group(1).strip()  # Oyun adını kaydeder
        except Exception:  # O da erişilemezse yedek bilgilerle devam eder
            pass  # Sessizce geçer

    hero_url = f"https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/{app_id}/library_hero.jpg"  # Geniş kütüphane arka plan banner adresi
    logo_url = f"https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/{app_id}/logo.png"  # Şeffaf arka planlı PNG logo adresi

    return {"ad": oyun_adi, "gelistirici": gelistirici, "turler": turler, "hero": hero_url, "logo": logo_url, "header": header_img}  # Tüm görsel ve metinleri döndürür

def canli_veri_cek(app_id, max_reviews, mod="guncel"):  # Steam inceleme API'sinden canlı yorum çeker (Doğal, Dengeli ve Hızlı Acımasız mod destekli)
    url = "https://api.steampowered.com/IUserReviewsService/GetAppReviews/v1/"  # Steam resmi inceleme servisi adresi
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0'}  # Tarayıcı kimlik başlığı bilgisi
    genel_ozet = {}  # Steam genel mağaza puanı özeti
    cursor = "*"  # İlk sayfa için başlangıç imleci

    if mod == "guncel":  # Doğal akış modu seçildiyse (hiç bozulmadan aynen çalışır)
        tum_incelemeler = []  # Çekilen yorumların toplanacağı liste
        while len(tum_incelemeler) < max_reviews:  # Hedef yorum sayısına ulaşana kadar döner
            girdi = {"appid": int(app_id), "filter": 1, "languages": ["all"], "num_per_page": 100, "cursor": cursor}  # API sorgu parametreleri
            response = requests.get(url, params={"input_json": json.dumps(girdi)}, headers=headers, timeout=10)  # Steam sunucusuna istek gönderir
            if response.status_code != 200:  # Sunucu hata döndürdüyse
                break  # Döngüyü durdurur
            sayfa = response.json().get("response", {})  # Yanıt JSON içindeki response bloğunu alır
            if not genel_ozet and "query_summary" in sayfa:  # İlk sayfadan oyunun genel özetini alır
                genel_ozet = sayfa["query_summary"]  # Genel değerlendirme özetini kaydeder
            incelemeler = sayfa.get("reviews", [])  # Sayfadaki inceleme kayıtlarını alır
            if not incelemeler:  # Sayfada inceleme kalmadıysa
                break  # Döngüden çıkar
            for rv in incelemeler:  # Her incelemeyi tek tek işler
                oynama_dk = rv.get("author", {}).get("playtime_at_review", rv.get("author", {}).get("playtime_forever", 0))  # Eksik anahtar olursa KeyError vermemesi için güvenli okuma
                tum_incelemeler.append({  # Yorum bilgilerini satır olarak ekler
                    "Dil": rv.get("language", "unknown"),  # İncelemenin yazıldığı dil
                    "Yorum Metni": rv.get("review", ""),  # Oyuncunun yazdığı yorum metni
                    "Olumlu mu?": bool(rv.get("voted_up", True)),  # Oyuncunun olumlu/olumsuz tercihi
                    "Faydalı Oyu": int(rv.get("votes_up", 0)),  # Diğer oyuncuların verdiği faydalı oyu
                    "Oynama Süresi (Saat)": round(oynama_dk / 60, 1)  # İnceleme anındaki oynama saati
                })
            yeni_cursor = sayfa.get("cursor")  # Sonraki sayfa imlecini alır
            if not yeni_cursor or yeni_cursor == cursor:  # Yeni sayfa kalmadıysa
                break  # Sayfalama döngüsünü bitirir
            cursor = yeni_cursor  # İmleci yeni sayfa değeriyle günceller
            time.sleep(0.05)  # Steam API limitine takılmamak için kısa bekler
        return tum_incelemeler[:max_reviews], genel_ozet  # İstenen sayıda doğal yorum döndürür

    elif mod == "acimasiz":  # Acımasız (Sadece Olumsuz) modu: review_type=2 ile doğrudan Steam sunucusundan saf olumsuz yorumları hızlı çeker
        olumsuzlar = []  # Sadece olumsuz yorumların toplanacağı havuz
        taranan_sayfa = 0  # Az yorumlu oyunlarda gereksiz beklemeyi önleyen sayfa sayacı
        while len(olumsuzlar) < max_reviews and taranan_sayfa < 12:  # Hedef olumsuz yorum sayısına ulaşana kadar döner
            girdi = {"appid": int(app_id), "filter": 1, "review_type": 2, "languages": ["all"], "num_per_page": 100, "cursor": cursor}  # review_type=2 Steam API'de doğrudan yalnızca olumsuz incelemeleri döndürür
            response = requests.get(url, params={"input_json": json.dumps(girdi)}, headers=headers, timeout=10)  # Steam sunucusuna istek gönderir
            if response.status_code != 200:  # Sunucu hata döndürdüyse
                break  # Döngüyü durdurur
            sayfa = response.json().get("response", {})  # Yanıt JSON içindeki response bloğunu alır
            if not genel_ozet and "query_summary" in sayfa:  # İlk sayfadan oyunun genel özetini alır
                genel_ozet = sayfa["query_summary"]  # Genel değerlendirme özetini kaydeder
            incelemeler = sayfa.get("reviews", [])  # Sayfadaki inceleme kayıtlarını alır
            if not incelemeler:  # Oyunda daha fazla olumsuz yorum kalmadıysa
                break  # Döngüden çıkar
            for rv in incelemeler:  # Gelen her yorumu kontrol edip ekler
                if bool(rv.get("voted_up", False)):  # Olumlu yorum geldiyse atla
                    continue  # Sonraki yoruma geç
                oynama_dk = rv.get("author", {}).get("playtime_at_review", rv.get("author", {}).get("playtime_forever", 0))  # Güvenli oynama süresi okuma
                olumsuzlar.append({  # Olumsuz yorum satırı ekler
                    "Dil": rv.get("language", "unknown"),  # İncelemenin yazıldığı dil
                    "Yorum Metni": rv.get("review", ""),  # Oyuncunun yazdığı eleştiri metni
                    "Olumlu mu?": False,  # Sadece olumsuz yorum olduğu için False
                    "Faydalı Oyu": int(rv.get("votes_up", 0)),  # Diğer oyuncuların verdiği faydalı oyu
                    "Oynama Süresi (Saat)": round(oynama_dk / 60, 1)  # İnceleme anındaki oynama saati
                })
            yeni_cursor = sayfa.get("cursor")  # Sonraki sayfa imlecini alır
            if not yeni_cursor or yeni_cursor == cursor:  # Yeni sayfa kalmadıysa
                break  # Sayfalama döngüsünü bitirir
            cursor = yeni_cursor  # İmleci yeni sayfa değeriyle günceller
            taranan_sayfa += 1  # Sayfa sayacını artırır
            time.sleep(0.05)  # Steam API limitine takılmamak için kısa bekler
        return olumsuzlar[:max_reviews], genel_ozet  # İstenen sayıda sadece olumsuz yorum döndürür

    else:  # Dengeli (%50 Olumlu / %50 Olumsuz) modu seçildiyse
        hedef_yarim = max_reviews // 2  # Olumlu ve olumsuz için ayrı hedef belirler
        olumlular = []  # Sadece olumlu yorumların toplanacağı havuz
        olumsuzlar = []  # Sadece olumsuz yorumların toplanacağı havuz
        taranan_sayfa = 0  # Sonsuz döngüyü önlemek için sayfa sayacı

        while (len(olumlular) < hedef_yarim or len(olumsuzlar) < hedef_yarim) and taranan_sayfa < 20:  # İki havuz dolana veya 20 sayfa taranana kadar döner
            girdi = {"appid": int(app_id), "filter": 1, "languages": ["all"], "num_per_page": 100, "cursor": cursor}  # API sorgu parametreleri
            response = requests.get(url, params={"input_json": json.dumps(girdi)}, headers=headers, timeout=10)  # Steam sunucusuna istek gönderir
            if response.status_code != 200:  # Sunucu hata döndürdüyse
                break  # Döngüyü durdurur
            sayfa = response.json().get("response", {})  # Yanıt JSON içindeki response bloğunu alır
            if not genel_ozet and "query_summary" in sayfa:  # İlk sayfadan oyunun genel özetini alır
                genel_ozet = sayfa["query_summary"]  # Genel değerlendirme özetini kaydeder
            incelemeler = sayfa.get("reviews", [])  # Sayfadaki inceleme kayıtlarını alır
            if not incelemeler:  # Sayfada inceleme kalmadıysa
                break  # Döngüden çıkar
            for rv in incelemeler:  # Gelen yorumları olumlu/olumsuz havuzlarına ayırır
                oynama_dk = rv.get("author", {}).get("playtime_at_review", rv.get("author", {}).get("playtime_forever", 0))  # KeyError önleyici güvenli oynama süresi okuma
                oy_durumu = bool(rv.get("voted_up", True))  # Olumlu mu olumsuz mu bilgisi
                kayit = {  # Standart kayıt sözlüğü oluşturur
                    "Dil": rv.get("language", "unknown"),  # İncelemenin yazıldığı dil
                    "Yorum Metni": rv.get("review", ""),  # Oyuncunun yazdığı yorum metni
                    "Olumlu mu?": oy_durumu,  # Oyuncunun olumlu/olumsuz tercihi
                    "Faydalı Oyu": int(rv.get("votes_up", 0)),  # Diğer oyuncuların verdiği faydalı oyu
                    "Oynama Süresi (Saat)": round(oynama_dk / 60, 1)  # İnceleme anındaki oynama saati
                }
                if oy_durumu and len(olumlular) < hedef_yarim:  # Olumluysa ve olumlu kotası dolmadıysa
                    olumlular.append(kayit)  # Olumlu havuzuna ekler
                elif not oy_durumu and len(olumsuzlar) < hedef_yarim:  # Olumsuzsa ve olumsuz kotası dolmadıysa
                    olumsuzlar.append(kayit)  # Olumsuz havuzuna ekler
            yeni_cursor = sayfa.get("cursor")  # Sonraki sayfa imlecini alır
            if not yeni_cursor or yeni_cursor == cursor:  # Yeni sayfa kalmadıysa
                break  # Sayfalama döngüsünü bitirir
            cursor = yeni_cursor  # İmleci yeni sayfa değeriyle günceller
            taranan_sayfa += 1  # Taranan sayfa sayacını artırır
            time.sleep(0.05)  # Steam API limitine takılmamak için kısa bekler

        return olumlular + olumsuzlar, genel_ozet  # Dengelenmiş veri setini ve özeti döndürür

def gemini_ile_derin_analiz(df, oyun_bilgi, genel_ozet, api_key, mod="guncel"):  # Seçilen örneklem moduna göre uyarlanmış AI inceleme analizi yapar
    if not api_key:  # Geçerli bir API anahtarı yoksa
        return None  # Analiz yapmadan boş değer döndürür

    toplam_yorum = len(df)  # İncelenen toplam yorum adedi
    olumlu_orani = round((df["Olumlu mu?"].sum() / toplam_yorum) * 100, 1)  # Örneklem içindeki olumlu yüzdesi
    genel_skor = genel_ozet.get("review_score_desc", "Bilinmiyor")  # Steam mağazasındaki genel değerlendirme etiketi

    # Seçilen moda göre yapay zekaya farklı analiz perspektifi veriyoruz
    if mod == "acimasiz":  # Acımasız mod seçildiyse yalnızca olumsuz eleştirileri 4 kategoride analiz eder
        olumsuz_ornekler = [y[:420] for y in df[df["Olumlu mu?"] == False].sort_values(by="Faydalı Oyu", ascending=False)["Yorum Metni"].head(25).tolist()]  # En çok faydalı oyu alan 25 olumsuz yorumu seçer
        prompt = f"""
        Sen acımasız ve titiz bir oyun eleştirmenisin. '{oyun_bilgi['ad']}' (Geliştirici: {oyun_bilgi['gelistirici']}, Tür: {', '.join(oyun_bilgi['turler'])}) oyunu için YALNIZCA olumsuz oyuncu yorumlarını inceliyorsun ({toplam_yorum} olumsuz inceleme).
        Olumsuz Yorum Örnekleri: {json.dumps(olumsuz_ornekler, ensure_ascii=False)}

        Övgülerden bahsetme; yalnızca oyuncuların şikayet ettiği somut sorunları şu 4 kategoriye ayırarak tek bir JSON nesnesi döndür:
        1. "oynanis_ve_kontroller": Oynanış mekanikleri, kontroller, kamera, vuruş hissi veya yapay zeka ile ilgili eleştiriler (2-3 net cümle).
        2. "grafik_ve_teknik": Grafikler, optimizasyon, FPS düşüşleri, çökmeler, buglar veya eski görsellik eleştirileri (2-3 net cümle).
        3. "hikaye_ve_icerik": Hikaye anlatımı, görev tasarımı, içerik tekrarı, süre kısalığı veya atmosfer eksikleri (2-3 net cümle).
        4. "fiyat_performans": Oyunun fiyatını hak edip etmediği, DLC/mikro ödeme politikası ve genel şikayet özeti (2-3 net cümle).
        """
    else:  # Doğal veya Dengeli mod seçildiyse mevcut standart 4 başlıklı analizi yapar
        olumlu_ornekler = [y[:400] for y in df[df["Olumlu mu?"] == True].sort_values(by="Faydalı Oyu", ascending=False)["Yorum Metni"].head(15).tolist()]  # En faydalı 15 olumlu yorumu kırparak seçer
        olumsuz_ornekler = [y[:400] for y in df[df["Olumlu mu?"] == False].sort_values(by="Faydalı Oyu", ascending=False)["Yorum Metni"].head(15).tolist()]  # En faydalı 15 olumsuz yorumu kırparak seçer
        mod_notu = "Dengeli (%50 Olumlu / %50 Olumsuz) örneklem üzerinden değerlendir." if mod == "dengeli" else "Güncel doğal oyuncu akışı üzerinden değerlendir."
        prompt = f"""
        Sen kıdemli bir oyun eleştirmeni ve veri analistisin. '{oyun_bilgi['ad']}' (Geliştirici: {oyun_bilgi['gelistirici']}, Tür: {', '.join(oyun_bilgi['turler'])}) oyunu için Steam incelemelerini analiz et. {mod_notu}
        Steam Genel Etiketi: {genel_skor} | Örneklem Olumlu Oranı: %{olumlu_orani} ({toplam_yorum} yorum)
        Olumlu Örnekler: {json.dumps(olumlu_ornekler, ensure_ascii=False)}
        Olumsuz Örnekler: {json.dumps(olumsuz_ornekler, ensure_ascii=False)}
        
        Sadece yorumlardaki somut detaylara dayanarak şu 4 anahtarlı tek bir JSON nesnesi döndür:
        1. "genel_durum": Beğenilme oranı ve oyuncu algısı (2-3 cümle).
        2. "begenilen_yonler": En çok övülen somut mekanikler ve detaylar (2-3 cümle).
        3. "elestirilen_yonler": En sık şikayet edilen teknik sorunlar veya eksikler (2-3 cümle).
        4. "kitle_ve_oneriler": Hitap ettiği oyuncu profili ve 3 spesifik benzer oyun önerisi.
        """

    client = genai.Client(api_key=api_key)  # Gemini API istemcisini anahtarla başlatır
    modeller = ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite"]  # Ana model yoğun olursa geçeceği yedek model listesi
    son_hata = ""  # Son hata mesajını tutar

    for model_adi in modeller:  # Modelleri sırayla dener
        for deneme in range(2):  # Her model için 2 deneme yapar
            try:  # API çağrısı ve hata yakalama başlatır
                response = client.models.generate_content(  # Modele verileri gönderip yanıt üretir
                    model=model_adi,  # Aktif dil modeli sürümü
                    contents=prompt,  # Hazırlanan yorum ve istatistik paketi
                    config=types.GenerateContentConfig(  # Model çıktı yapılandırma ayarları
                        response_mime_type="application/json",  # Yanıtı doğrudan saf JSON formatında alır
                        temperature=0.3  # Veriye sadık kalması için düşük yaratıcılık
                    )
                )
                parsed = json.loads(response.text)  # Gelen JSON metnini Python yapısına çevirir
                if isinstance(parsed, list) and len(parsed) > 0:  # Model liste içinde nesne döndürdüyse
                    parsed = parsed[0]  # Liste içindeki sözlüğü ayıklar
                if isinstance(parsed, dict):  # Sözlük formatı doğrulandıysa
                    return parsed  # Geçerli analiz sözlüğünü döndürür
                return {"hata": "Yapay zeka yanıt formatı beklenenden farklı döndü. Lütfen tekrar deneyin."}  # Beklenmeyen tip uyarısı döndürür
            except Exception as e:  # Sunucu yoğunluğu veya bağlantı hatası olursa
                son_hata = str(e)  # Hata metnini kaydeder
                if "503" in son_hata or "UNAVAILABLE" in son_hata:  # Geçici sunucu yoğunluğu varsa
                    time.sleep(1.2)  # Kısa süre bekleyip tekrar dener
                    continue  # Sonraki denemeye geçer
                return {"hata": f"Yapay zeka analizi sırasında hata oluştu: {son_hata}"}  # Diğer hataları ekrana yazdırır

    return {"hata": "Yapay zeka sunucusu şu an geçici olarak yoğun (503). Lütfen birkaç saniye sonra tekrar deneyin."}  # Son çare uyarısı döndürür

gemini_api_key = os.environ.get("GEMINI_API_KEY", "")  # Sistem ortam değişkeninden API anahtarını okur
try:  # Gizli kasa dosyasını okuma denemesi başlatır
    if not gemini_api_key and "GEMINI_API_KEY" in st.secrets:  # Streamlit Secrets içinde anahtar kayıtlıysa
        gemini_api_key = st.secrets["GEMINI_API_KEY"]  # Anahtarı arka planda gizlice yükler
except Exception:  # Gizli dosya henüz oluşturulmadıysa
    pass  # Hata vermeden sessizce devam eder

# =====================================================================
# 1. EKRAN MODU: TAM EKRAN YÜKLEME GEÇİŞİ (ARAMA VE VİTRİN TAMAMEN KAPALI)
# =====================================================================
if st.session_state.sayfa_modu == "yukleniyor":  # Yükleme aşamasında ekranda sadece bu kart çizilir
    temiz_id = st.session_state.secili_appid  # Seçili AppID
    aktif_mod = st.session_state.aktif_mod  # Seçili mod
    baslik_metni = st.session_state.secili_oyun_adi or f"AppID #{temiz_id}"  # Yükleme ekranında görünecek oyun adı
    alt_not = "Yalnızca olumsuz eleştiriler toplanıyor ve kategori bazlı şikayet analizi hazırlanıyor (bu işlem birkaç saniye daha uzun sürebilir)..." if aktif_mod == "acimasiz" else "Steam verileri çekiliyor, oynanış süresi korelasyonu hesaplanıyor ve yapay zeka yorumları değerlendiriyor..."

    st.markdown(f"""
    <div class="loading-screen"> <!-- Tam ekran sade yükleme kartı -->
        <div class="loading-spinner"></div> <!-- Dönen yükleme halkası -->
        <div style="font-size: 1.25rem; font-weight: 600; color: #f0f6fc; margin-bottom: 8px;">{baslik_metni} analiz ediliyor...</div> <!-- Analiz edilen oyun başlığı -->
        <div style="font-size: 0.9rem; color: #8b949e; max-width: 480px;">{alt_not}</div> <!-- Bekleme açıklama yazısı -->
    </div>
    """, unsafe_allow_html=True)  # Tam ekran yükleme kartını ekrana basar

    oyun_bilgi = oyun_detay_ve_gorsel_getir(temiz_id)  # Oyunun adını, geliştiricisini, türünü ve görsellerini çeker
    ham_veri, genel_ozet = canli_veri_cek(temiz_id, st.session_state.aktif_limit, aktif_mod)  # Seçili moda göre inceleme verilerini çeker
    df_gecici = pd.DataFrame(ham_veri) if ham_veri else pd.DataFrame()  # AI analizi için geçici tablo oluşturur
    ai_sonuc = gemini_ile_derin_analiz(df_gecici, oyun_bilgi, genel_ozet, gemini_api_key, aktif_mod) if not df_gecici.empty else None  # Seçili moda göre Gemini analizi üretir
    st.session_state.onbellek_veri = {"oyun_bilgi": oyun_bilgi, "ham_veri": ham_veri, "genel_ozet": genel_ozet, "ai_sonuc": ai_sonuc, "mod": aktif_mod}  # Tüm verileri oturum önbelleğine kaydeder
    st.session_state.sayfa_modu = "analiz"  # İşlem bitince sonuç ekranı moduna geçer
    st.rerun()  # Ekranı tertemiz sonuç görünümüyle yeniden çizer

# =====================================================================
# 2. EKRAN MODU: ANA VİTRİN VE CANLI ARAMA
# =====================================================================
elif st.session_state.sayfa_modu == "vitrin":  # Sayfa vitrin modundaysa arama ve vitrin gösterilir
    nav_col1, nav_col2, nav_col3 = st.columns([1.6, 5.4, 3.0])  # Üst çubuğu 3 sütuna böler
    with nav_col1:  # Sol üst marka rozeti
        st.markdown('<div style="display:inline-block; padding:6px 12px; background:#161b22; border:1px solid #30363d; border-radius:6px; font-size:0.82rem; font-weight:600; color:#8b949e;">STEAM ANALİZ</div>', unsafe_allow_html=True)  # Minimalist üst rozet

    if not gemini_api_key:  # Arka planda kayıtlı anahtar yoksa kutu gösterir
        with nav_col3:  # Sağ üst köşe sütunu
            gemini_api_key = st.text_input("Gemini API Key", type="password", label_visibility="collapsed", placeholder="Gemini API Anahtarı Giriniz")  # Yedek şifreli anahtar giriş kutusu

    # Üst sayfa başlığı ve açıklama metni
    st.markdown("""
    <div class="command-header" style="margin-top: 0.8rem;">
        <div class="command-title">Steam İnceleme Analiz Paneli</div> <!-- Uygulamanın ana sayfa başlığı -->
        <div class="command-subtitle">Oyun adı yazarken canlı önerilerden seçin veya doğrudan mağaza kimliği (AppID) girerek analiz başlatın.</div> <!-- Uygulamanın kısa açıklama alt başlığı -->
    </div>
    """, unsafe_allow_html=True)  # Başlık bloğunu ekrana basar

    # Tek satırlık yatay arama ve kontrol şeridi (Bilgi butonu genişletildi)
    cmd_col1, cmd_col2, cmd_col3, cmd_col4, cmd_col5 = st.columns([2.7, 1.45, 2.25, 0.72, 1.3])  # Kontrol çubuğunu 5 sütuna böler

    with cmd_col1:  # 1. sütun: Oyun adı veya AppID giriş kutusu
        st.markdown('<span class="field-label">Oyun Adı veya AppID</span>', unsafe_allow_html=True)  # Kutu üstü açıklayıcı başlık
        arama_girdisi = st.text_input("Oyun Adı veya AppID", placeholder="Oyun adı veya AppID", label_visibility="collapsed", key=f"canli_oyun_kutusu_{st.session_state.arama_versiyon}")  # Oyun adı veya AppID giriş kutusu

    with cmd_col2:  # 2. sütun: Veri Miktarı seçimi
        st.markdown('<span class="field-label">Veri Miktarı</span>', unsafe_allow_html=True)  # Kutu üstü veri miktarı etiketi
        yorum_limiti = st.selectbox("Veri Miktarı", options=[100, 200, 300, 500], index=1, format_func=lambda x: f"{x} İnceleme", label_visibility="collapsed")  # Çekilecek yorum sayısı açılır menüsü
        st.session_state.aktif_limit = yorum_limiti  # Seçilen yorum limitini hafızaya kaydeder

    with cmd_col3:  # 3. sütun: Örneklem Modu seçimi (Acımasız mod eklendi)
        st.markdown('<span class="field-label">Örneklem Modu</span>', unsafe_allow_html=True)  # Kutu üstü örneklem modu etiketi
        mod_etiketleri = {  # Ekranda görünecek mod isimleri
            "guncel": "Son İncelemeler (Doğal)",
            "dengeli": "Dengeli (%50 Olumlu / %50 Olumsuz)",
            "acimasiz": "Acımasız (Sadece Olumsuz)"
        }
        cekme_modu = st.selectbox("Örneklem Modu", options=["guncel", "dengeli", "acimasiz"], format_func=lambda x: mod_etiketleri[x], label_visibility="collapsed")  # 3 modlu örneklem seçici
        st.session_state.aktif_mod = cekme_modu  # Seçilen örneklem modunu hafızaya kaydeder

    with cmd_col4:  # 4. sütun: Mod seçimi kullanıcı dostu bilgi butonu
        st.markdown('<span class="field-label">&nbsp;</span>', unsafe_allow_html=True)  # Hizalama için boş üst etiket
        with st.popover("Bilgi"):  # Sıkışmayan, okunaklı bilgi penceresi butonu
            st.markdown("""
            **Örneklem Modları Nedir?**
            
            * **Son İncelemeler (Doğal):** Oyunun Steam'deki gerçek ve filtrelenmemiş güncel beğeni oranını yansıtır.
            * **Dengeli (%50 Olumlu / %50 Olumsuz):** Eşit sayıda olumlu ve olumsuz yorum toplar. Gizli kalmış teknik sorunları yakalamak için idealdir.
            * **Acımasız (Sadece Olumsuz):** Yalnızca olumsuz yorumları toplayarak oyuncuların kontroller, grafikler, hikaye ve fiyat/performans gibi hangi özelliklerden daha çok şikayetçi olduğunu kategorilere ayırarak analiz eder.
            """)  # 3 modun farkını açıklayan rehber metni

    with cmd_col5:  # 5. sütun: Analiz başlatma butonu
        st.markdown('<span class="field-label">&nbsp;</span>', unsafe_allow_html=True)  # Hizalama için boş üst etiket
        buton_tiklandi = st.button("Analiz Et")  # Ana aksiyon butonuna basılma durumu

    temiz_girdi = (arama_girdisi or "").strip()  # Kullanıcının kutuya yazdığı metnin kenar boşluklarını temizler

    if buton_tiklandi:  # Doğrudan Analiz Et butonuna basıldıysa
        if temiz_girdi.isdigit():  # Kutuda rakam (AppID) varsa
            oyun_sec(temiz_girdi)  # Doğrudan o ID ile analizi başlatır
            st.rerun()  # Ekranı hemen yükleme moduna geçirir
        elif len(temiz_girdi) >= 2:  # Oyun adı yazılıp doğrudan Analiz Et'e basıldıysa ilk sonucu alır
            ilk_liste = steam_oyun_ara(temiz_girdi)  # Steam'de aratır
            if ilk_liste:  # Oyun bulunduysa
                oyun_sec(ilk_liste[0]["id"], ilk_liste[0]["ad"])  # İlk eşleşen oyunu başlatır
                st.rerun()  # Ekranı hemen yükleme moduna geçirir

    # --- CANLI ARAMA SONUÇLARI (DOKUNULMADI - AYNEN KORUNDU) ---
    if temiz_girdi and not temiz_girdi.isdigit() and len(temiz_girdi) >= 2:  # En az 2 harf yazıldıysa canlı sonuçları gösterir
        canli_sonuclar = steam_oyun_ara(temiz_girdi)  # Steam kataloğundan eşleşen oyunları çeker
        if canli_sonuclar:  # Eşleşen oyun bulunduysa kapaklı satırları çizer
            st.markdown("##### Eşleşen Steam Oyunları")  # Arama sonuçları alt başlığı
            for item in canli_sonuclar:  # Bulunan her oyun için kapaklı satır çizer
                s_col1, s_col2 = st.columns([5.5, 1.2])  # Sol tarafta kapak+bilgi, sağ tarafta seç butonu açar
                with s_col1:  # Sol sütun: Steam mağaza satırı görünümü
                    st.markdown(f"""
                    <div class="steam-search-row"> <!-- Tek satırlık Steam arama kartı -->
                        <img class="steam-search-thumb" src="{item['img']}" onerror="this.style.display='none';"> <!-- Oyunun yatay küçük kapak fotoğrafı -->
                        <div class="steam-search-info"> <!-- Oyun adı ve fiyat/ID bilgisi -->
                            <p class="steam-search-name">{item['ad']}</p> <!-- Oyunun resmi adı -->
                            <p class="steam-search-meta">{item['fiyat']} &nbsp;&bull;&nbsp; AppID: {item['id']}</p> <!-- Fiyat etiketi ve AppID numarası -->
                        </div>
                    </div>
                    """, unsafe_allow_html=True)  # Kapaklı arama satırını ekrana çizer
                with s_col2:  # Sağ sütun: Analizi başlatma butonu
                    st.button("Analiz Et", key=f"live_pick_{item['id']}", on_click=oyun_sec, args=(item["id"], item["ad"]))  # Seçilen oyunu doğrudan yükleme ekranına gönderir

    with st.expander("Aramada oyun çıkmazsa AppID nasıl bulunur?"):  # Açılır kapanır bilgi rehberi sekmesi
        st.markdown("""
        Oyun adını yazarken altta canlı açılan listeden seçim yapabilir veya doğrudan **AppID** rakamını yazıp **Analiz Et** butonuna basabilirsiniz:
        * **Mağaza Bağlantısından:** Oyunun Steam mağaza sayfasındaki web adresinde `/app/` ifadesinden hemen sonra gelen sayı AppID değeridir (Örnek: `store.steampowered.com/app/`**`254700`**`/Resident_Evil_4/`).
        * **Veritabanı Aramasıyla:** Tüm Steam oyunlarının kimlik numaralarını [SteamDB Veritabanı](https://steamdb.info/) üzerinden oyun adıyla aratarak doğrudan kopyalayabilirsiniz.
        """)  # AppID bulma adımlarını ve linki yazdırır

    st.markdown("<br>", unsafe_allow_html=True)  # Bölümler arası dikey boşluk ekler

    st.markdown("#### Referans Oyun Vitrini")  # Vitrin bölümü alt başlığı
    st.caption("Hızlı analiz başlatmak için aşağıdaki kategorilerden bir oyun seçebilir veya yukarıdaki kutuya oyun adı yazmaya başlayabilirsiniz.")  # Vitrin kullanımı açıklama metni
    
    vitrin_oyunlari = [  # 5 farklı kategoriden örnek oyun listesi
        {"id": "254700", "ad": "Resident Evil 4 (2014)", "tur": "Aksiyon / Korku"},  # 1. referans oyun
        {"id": "730", "ad": "Counter-Strike 2", "tur": "FPS / Rekabetçi"},  # 2. referans oyun
        {"id": "413150", "ad": "Stardew Valley", "tur": "Simülasyon"},  # 3. referans oyun
        {"id": "292030", "ad": "The Witcher 3", "tur": "RYO / Açık Dünya"},  # 4. referans oyun
        {"id": "603850", "ad": "Age of History II", "tur": "Strateji"}  # 5. referans oyun
    ]
    
    kart_sutunlari = st.columns(5)  # 5 oyun kartı için 5 sütun oluşturur
    for idx, oyun in enumerate(vitrin_oyunlari):  # Listedeki her oyunu sırayla döngüye alır
        with kart_sutunlari[idx]:  # İlgili sütunun içine yerleşir
            kapak_url = f"https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/{oyun['id']}/header.jpg"  # Oyunun yatay kapak resmi adresi
            st.markdown(f"""
            <div class="showcase-card"> <!-- Oyun vitrin kartı dış çerçevesi -->
                <img class="showcase-img" src="{kapak_url}"> <!-- Oyunun kapak fotoğrafı -->
                <div class="showcase-body"> <!-- Kart altındaki bilgi alanı -->
                    <div class="showcase-title">{oyun['ad']}</div> <!-- Oyunun resmi adı -->
                    <div class="showcase-tag">{oyun['tur']} &bull; {oyun['id']}</div> <!-- Oyunun türü ve AppID numarası -->
                </div>
            </div>
            """, unsafe_allow_html=True)  # Vitrin kartını HTML olarak çizer
            st.button("İncele", key=f"btn_{oyun['id']}", type="secondary", on_click=oyun_sec, args=(oyun["id"], oyun["ad"]))  # Koyu temalı hızlı analiz butonu ekler

    # --- REACT INPUT TETİKLEYİCİ (DOKUNULMADI - CANLI ÖNERİ AYNEN KORUNDU) ---
    components.html("""
    <script>
    (function() {
        const doc = window.parent.document; // Ana Streamlit belgesine erişir
        let timer = null; // Yazma gecikme sayacını tutar

        function bagla() {
            const input = doc.querySelector('input[placeholder="Oyun adı veya AppID"]'); // Arama giriş kutusunu seçer
            if (!input || input.dataset.canliAktif === "1") return; // Kutu yoksa veya zaten bağlıysa çıkar
            input.dataset.canliAktif = "1"; // Tekrar bağlanmayı önlemek için işaretler

            input.addEventListener('input', function() { // Kutuya her veri girişinde tetiklenir
                clearTimeout(timer); // Önceki bekleme sayacını sıfırlar
                const val = input.value; // Girilen güncel metni alır
                const pos = input.selectionStart; // İmlecin metin içindeki konumunu kaydeder

                timer = setTimeout(function() { // Kullanıcı yazmayı 350 ms durdurduğunda çalışır
                    if (val.trim().length >= 2 || val.trim().length === 0) { // En az 2 karakter varsa veya kutu boşaltıldıysa
                        input.blur(); // Odağı kısa süreliğine kaldırarak Streamlit'in değeri okumasını tetikler
                        setTimeout(function() { // Sayfa yenilendikten 90 ms sonra çalışır
                            const yeniInput = doc.querySelector('input[placeholder="Oyun adı veya AppID"]'); // Yenilenen arama kutusunu bulur
                            if (yeniInput) { // Kutu bulunduysa
                                yeniInput.focus(); // İmleci tekrar kutunun içine odaklar
                                try { yeniInput.setSelectionRange(pos, pos); } catch(e) {} // İmleci kaldığı harf konumuna geri yerleştirir
                            }
                        }, 90);
                    }
                }, 350);
            });
        }

        bagla(); // İlk yüklemede dinleyiciyi bağlar
        new MutationObserver(bagla).observe(doc.body, { childList: true, subtree: true }); // Sayfa güncellendikçe dinleyiciyi yeniden bağlar
    })();
    </script>
    """, height=0)  # Görünümü değiştirmeden arama kutusuna canlı öneri algılama ekler

# =====================================================================
# 3. EKRAN MODU: ANALİZ SONUÇ EKRANI
# =====================================================================
elif st.session_state.sayfa_modu == "analiz":  # Yükleme bitince bu tertemiz sonuç ekranı açılır
    temiz_id = st.session_state.secili_appid  # Hafızadaki güncel AppID numarasını alır
    yorum_limiti = st.session_state.aktif_limit  # Seçilen yorum sayısını alır
    cekme_modu = st.session_state.aktif_mod  # Seçilen örneklem modunu alır

    # Üstte koyu temalı geri dönüş ve hızlı mod/miktar güncelleme çubuğu
    top_c1, top_c2, top_c3, top_c4 = st.columns([1.8, 3.2, 1.6, 2.2])  # Kompakt üst çubuk sütunları
    with top_c1:  # Sol üst koyu tema geri dönüş butonu
        if st.button("← Yeni Arama / Vitrin", key="home_logo_btn", type="secondary"):  # Koyu temalı ana vitrine dönüş butonu
            st.session_state.sayfa_modu = "vitrin"  # Ekranı ana vitrin moduna döndürür
            st.session_state.onbellek_veri = None  # Önceki analiz verisini temizler
            st.session_state.arama_versiyon += 1  # Arama kutusunu sıfırlar
            st.rerun()  # Sayfayı anında tertemiz ana vitrine döndürür
    with top_c3:  # Sonuç ekranındayken yorum sayısını değiştirme
        yeni_limit = st.selectbox("Limit", options=[100, 200, 300, 500], index=[100, 200, 300, 500].index(yorum_limiti), format_func=lambda x: f"{x} İnceleme", label_visibility="collapsed", key="sonuc_limit")  # Yorum sayısı seçici
        if yeni_limit != yorum_limiti:  # Değer değiştiyse veriyi yeniler
            st.session_state.aktif_limit = yeni_limit  # Yeni limiti kaydeder
            st.session_state.sayfa_modu = "yukleniyor"  # Yükleme ekranıyla yeniler
            st.rerun()  # Ekranı yeniler
    with top_c4:  # Sonuç ekranındayken örneklem modunu değiştirme (Acımasız mod dahil)
        sonuc_mod_etiketleri = {
            "guncel": "Son İncelemeler (Doğal)",
            "dengeli": "Dengeli (%50 / %50)",
            "acimasiz": "Acımasız (Sadece Olumsuz)"
        }
        mod_listesi = ["guncel", "dengeli", "acimasiz"]
        yeni_mod = st.selectbox("Mod", options=mod_listesi, index=mod_listesi.index(cekme_modu), format_func=lambda x: sonuc_mod_etiketleri[x], label_visibility="collapsed", key="sonuc_mod")  # Örneklem modu seçici
        if yeni_mod != cekme_modu:  # Mod değiştiyse veriyi yeniler
            st.session_state.aktif_mod = yeni_mod  # Yeni modu kaydeder
            st.session_state.sayfa_modu = "yukleniyor"  # Yükleme ekranıyla yeniler
            st.rerun()  # Ekranı yeniler

    if not temiz_id.isdigit() or st.session_state.onbellek_veri is None:  # Geçersiz ID veya boş veri durumu
        st.error("Geçersiz format veya veri bulunamadı. Lütfen yeni bir arama yapın.")  # Hata mesajı verir
    else:  # Veriler hazırsa ekrana çizer
        oyun_bilgi = st.session_state.onbellek_veri["oyun_bilgi"]  # Önbellekten oyun detaylarını okur
        ham_veri = st.session_state.onbellek_veri["ham_veri"]  # Önbellekten inceleme listesini okur
        genel_ozet = st.session_state.onbellek_veri["genel_ozet"]  # Önbellekten genel mağaza özetini okur
        ai_sonuc = st.session_state.onbellek_veri["ai_sonuc"]  # Önbellekten yapay zeka analizini okur
        analiz_modu = st.session_state.onbellek_veri.get("mod", cekme_modu)  # Verinin çekildiği modu alır

        if isinstance(ai_sonuc, list) and len(ai_sonuc) > 0:  # Önbellekte liste olarak kaldıysa
            ai_sonuc = ai_sonuc[0]  # Liste içindeki ilk nesneyi alır
            
        if not ham_veri:  # İnceleme verisi boş döndüyse
            st.warning("Bu AppID için inceleme verisi bulunamadı. Numarayı kontrol edip tekrar deneyiniz.")  # Veri bulunamadı uyarısı gösterir
        else:  # Veriler başarıyla geldiyse sonuçları çizer
            df = pd.DataFrame(ham_veri)  # Yorum listesini Pandas tablosuna dönüştürür
            
            # Steam kütüphane tarzı geniş kapak banner, şeffaf PNG logo ve alt bilgi şeridi
            st.markdown(f"""
            <div class="steam-hero-container"> <!-- Geniş arka plan kapak kutusu -->
                <img class="steam-hero-bg" src="{oyun_bilgi['hero']}" onerror="this.onerror=null; this.src='{oyun_bilgi['header']}'; this.classList.add('steam-hero-fallback');"> <!-- Büyük kapak görseli (yoksa bulanık header kullanır) -->
                <div class="steam-hero-gradient"></div> <!-- Sol tarafa doğru karartma gradyanı -->
                <img class="steam-logo-overlay" src="{oyun_bilgi['logo']}" onerror="this.style.display='none'; document.getElementById('fallback-title-{temiz_id}').style.display='block';"> <!-- Sol altta şeffaf PNG oyun logosu -->
                <div id="fallback-title-{temiz_id}" class="steam-fallback-title" style="display:none;">{oyun_bilgi['ad']}</div> <!-- Logo dosyası yoksa metin başlık gösterir -->
            </div>
            
            <div class="meta-strip"> <!-- Kapak altındaki bilgi ve link şeridi -->
                <div class="meta-left"> <!-- İkon ve başlık sol kapsayıcısı -->
                    <img class="meta-icon" src="{oyun_bilgi['header']}" onerror="this.style.display='none';"> <!-- Sol taraftaki küçük oyun kapağı -->
                    <div> <!-- Oyun adı ve geliştirici metinleri -->
                        <p class="meta-title">{oyun_bilgi['ad']}</p> <!-- Oyunun resmi mağaza adı -->
                        <p class="meta-sub">Geliştirici: {oyun_bilgi['gelistirici']} &nbsp;&bull;&nbsp; Tür: {', '.join(oyun_bilgi['turler']) if oyun_bilgi['turler'] else 'Belirtilmemiş'} &nbsp;&bull;&nbsp; AppID: {temiz_id}</p> <!-- Geliştirici stüdyo, türler ve AppID -->
                    </div>
                </div>
                <a class="meta-link" href="https://store.steampowered.com/app/{temiz_id}/" target="_blank">Steam Mağazasında Aç</a> <!-- Resmi Steam mağaza sayfasına bağlantı -->
            </div>
            """, unsafe_allow_html=True)  # Görsel vitrin bloğunu ekrana basar
            
            col1, col2, col3, col4 = st.columns(4)  # Özet metrik kartları için 4 sütun açar
            
            toplam_yorum = len(df)  # İncelenen toplam yorum sayısı
            olumlu_sayisi = df["Olumlu mu?"].sum()  # Olumlu oy verilen inceleme sayısı
            olumsuz_sayisi = toplam_yorum - olumlu_sayisi  # Olumsuz oy verilen inceleme sayısı
            olumlu_orani = round((olumlu_sayisi / toplam_yorum) * 100, 1)  # Olumlu değerlendirme yüzdesi
            ort_saat = round(df["Oynama Süresi (Saat)"].mean(), 1)  # Oyuncuların ortalama oynama süresi
            
            col1.metric("İncelenen Örneklem", f"{toplam_yorum} Yorum")  # 1. kutu: Toplam örneklem hacmi
            col2.metric("Örneklem Olumlu Oranı", f"%{olumlu_orani}")  # 2. kutu: Olumlu değerlendirme yüzdesi
            col3.metric("Olumsuz Değerlendirme", f"{olumsuz_sayisi} Yorum")  # 3. kutu: Olumsuz inceleme adedi
            col4.metric("Ort. Oynama Süresi", f"{ort_saat} Saat")  # 4. kutu: Ortalama oynama saati
            
            st.markdown("<br>", unsafe_allow_html=True)  # Metrikler ile grafikler arasına boşluk koyar
            
            grafik_col1, grafik_col2 = st.columns(2)  # Grafikleri yan yana dizmek için 2 sütun açar
            
            with grafik_col1:  # Sol grafik sütunu
                st.markdown("#### Değerlendirme Dağılımı")  # Sol grafik başlığı
                duygu_sayilari = df["Olumlu mu?"].value_counts()  # Olumlu ve olumsuz sayılarını gruplar
                duygu_sayilari.index = duygu_sayilari.index.map({True: "Olumlu", False: "Olumsuz"})  # True/False değerlerini Türkçeye çevirir
                st.bar_chart(duygu_sayilari, color="#58a6ff")  # Mavi çubuk grafik olarak çizer
                
            with grafik_col2:  # Sağ grafik sütunu
                st.markdown("#### İnceleme Dili Dağılımı (İlk 5)")  # Sağ grafik başlığı
                dil_sayilari = df["Dil"].value_counts().head(5)  # En sık yorum yapılan ilk 5 dili alır
                st.bar_chart(dil_sayilari, color="#3fb950")  # Yeşil çubuk grafik olarak çizer

            # --- OYNANIŞ SÜRESİNE GÖRE MEMNUNİYET KORELASYONU ---
            st.markdown("#### Oynanış Süresine Göre Memnuniyet Analizi (Korelasyon)")  # Korelasyon bölümü başlığı
            korelasyon_r = df["Oynama Süresi (Saat)"].corr(df["Olumlu mu?"].astype(int))  # Oynama süresi ile memnuniyet arasındaki Pearson korelasyonu
            korelasyon_r = 0.0 if pd.isna(korelasyon_r) else round(korelasyon_r, 3)  # NaN oluşursa güvenli şekilde sıfır yapar

            if analiz_modu == "acimasiz":  # Acımasız modda tüm yorumlar olumsuz olduğu için bilgi notu verir
                kor_aciklama = "Acımasız (Sadece Olumsuz) mod aktif — tüm örneklem eleştirilerden oluştuğu için aşağıdaki tablo eleştiri yapan oyuncuların oynanış süresi dağılımını gösterir."
            elif abs(korelasyon_r) < 0.1:  # Korelasyon katsayısını anlaşılır Türkçe yoruma çevirir
                kor_aciklama = "Çok zayıf / nötr ilişki — oynama süresi arttıkça memnuniyet oranında belirgin bir değişim görülmüyor."  # Nötr ilişki yorumu
            elif korelasyon_r >= 0.1:  # Pozitif ilişki varsa
                kor_aciklama = "Pozitif ilişki — oyunu daha uzun süre oynayan oyuncuların memnuniyet oranı daha yüksek."  # Pozitif ilişki yorumu
            else:  # Negatif ilişki varsa
                kor_aciklama = "Negatif ilişki — oynama süresi uzadıkça olumsuz eleştiri oranı artış gösteriyor."  # Negatif ilişki yorumu

            st.markdown(f"""
            <div class="kor-card"> <!-- Korelasyon katsayısı özet kartı -->
                <span style="font-size:0.82rem; font-weight:600; color:#3fb950; text-transform:uppercase;">Pearson Korelasyon Katsayısı (r = {korelasyon_r})</span><br> <!-- Hesaplanan r değeri -->
                <span style="font-size:0.92rem; color:#c9d1d9;">{kor_aciklama}</span> <!-- Katsayının istatistiksel yorumu -->
            </div>
            """, unsafe_allow_html=True)  # Korelasyon özet kartını ekrana çizer

            df_sure = df.copy()  # Orijinal tabloyu bozmamak için kopya oluşturur
            sinirlar = [-1, 2, 10, 50, float("inf")]  # Oyuncuları böleceğimiz saat dilimi sınırları
            etiketler = ["0-2 Saat (İlk İzlenim)", "2-10 Saat (Erken Aşama)", "10-50 Saat (Orta Düzey)", "50+ Saat (Kemik Kitle)"]  # Saat dilimi etiketleri
            df_sure["Süre Dilimi"] = pd.cut(df_sure["Oynama Süresi (Saat)"], bins=sinirlar, labels=etiketler)  # Her incelemeyi saat aralığına yerleştirir

            dilim_tablo = df_sure.groupby("Süre Dilimi", observed=False).agg(  # Dilim bazında özet tablo hesaplar
                İnceleme_Sayısı=("Olumlu mu?", "count"),  # Gruptaki toplam yorum sayısı
                Olumlu_Oran=("Olumlu mu?", lambda x: round(x.mean() * 100, 1) if len(x) > 0 else 0.0)  # Gruptaki olumlu oy yüzdesi
            ).reset_index()  # İndeksi normal sütuna çevirir

            kor_col1, kor_col2 = st.columns([1.4, 1])  # Solda grafik sağda tablo olacak şekilde 2 sütun açar
            with kor_col1:  # Sol grafik sütunu
                grafik_sutun = "İnceleme_Sayısı" if analiz_modu == "acimasiz" else "Olumlu_Oran"  # Acımasız modda eleştirilerin saat dağılımını çizer
                st.bar_chart(dilim_tablo.set_index("Süre Dilimi")[grafik_sutun], color="#a371f7", height=250)  # Saat dilimi grafiği
            with kor_col2:  # Sağ özet tablo sütunu
                st.dataframe(dilim_tablo, use_container_width=True, hide_index=True)  # Dilim sayı ve oran tablosu
                
            if ai_sonuc is None:  # API anahtarı girilmemişse bilgilendirme kutusu gösterir
                st.info("Bağlamsal AI İnceleme Analizi için API anahtarınızı Secrets ayarlarına ekleyiniz.")  # Eksik anahtar bilgilendirmesi
            elif not isinstance(ai_sonuc, dict):  # Beklenmeyen veri tipi gelirse
                st.error("Yapay zeka analizi işlenirken beklenmeyen bir format oluştu. Lütfen tekrar deneyiniz.")  # Güvenli hata mesajı
            elif "hata" in ai_sonuc:  # Gemini API çağrısında hata oluştuysa
                st.error(ai_sonuc['hata'])  # Hata detayını ekrana yazdırır
            elif analiz_modu == "acimasiz":  # Acımasız mod seçildiyse kategorik eleştiri kartını gösterir
                st.markdown(f"""
                <div class="ai-box-acimasiz"> <!-- Acımasız mod kırmızı şeritli analiz kutusu -->
                    <div class="ai-box-title">AI Acımasız Eleştiri Analizi (Kategori Bazlı Şikayetler) — {oyun_bilgi['ad']}</div>
                    <div class="ai-section-label-red">Oynanış ve Kontroller Eleştirileri</div>
                    <div class="ai-section-text">{ai_sonuc.get('oynanis_ve_kontroller', '')}</div>
                    <div class="ai-section-label-red">Grafik, Atmosfer ve Teknik Sorunlar</div>
                    <div class="ai-section-text">{ai_sonuc.get('grafik_ve_teknik', '')}</div>
                    <div class="ai-section-label-red">Hikaye, İçerik ve Tekrar Hissi</div>
                    <div class="ai-section-text">{ai_sonuc.get('hikaye_ve_icerik', '')}</div>
                    <div class="ai-section-label-red">Fiyat / Performans ve Genel Şikayet Özeti</div>
                    <div class="ai-section-text">{ai_sonuc.get('fiyat_performans', '')}</div>
                </div>
                """, unsafe_allow_html=True)  # Acımasız mod analiz kartını ekrana basar
            else:  # Doğal veya Dengeli mod seçildiyse standart analiz kartını gösterir
                st.markdown(f"""
                <div class="ai-box"> <!-- Yapay zeka analiz sonuç kartı -->
                    <div class="ai-box-title">AI Bağlamsal İnceleme Analizi — {oyun_bilgi['ad']}</div> <!-- Analiz kartı ana başlığı -->
                    <div class="ai-section-label">Genel Değerlendirme ve Oyuncu Algısı</div> <!-- 1. bölüm başlığı -->
                    <div class="ai-section-text">{ai_sonuc.get('genel_durum', '')}</div> <!-- Genel beğeni ve algı yorumu -->
                    <div class="ai-section-label">Öne Çıkan ve En Çok Övülen Yönler</div> <!-- 2. bölüm başlığı -->
                    <div class="ai-section-text">{ai_sonuc.get('begenilen_yonler', '')}</div> <!-- Oyuncuların övdüğü somut detaylar -->
                    <div class="ai-section-label">Eleştiri Alan Noktalar ve Eksikler</div> <!-- 3. bölüm başlığı -->
                    <div class="ai-section-text">{ai_sonuc.get('elestirilen_yonler', '')}</div> <!-- Eleştirilen noktalar ve eksikler -->
                    <div class="ai-section-label">Hedef Kitle Profili ve Benzer Oyun Önerileri</div> <!-- 4. bölüm başlığı -->
                    <div class="ai-section-text">{ai_sonuc.get('kitle_ve_oneriler', '')}</div> <!-- Hitap edilen kitle ve oyun önerileri -->
                </div>
                """, unsafe_allow_html=True)  # AI analiz kartını HTML olarak çizer
            
            st.markdown("#### İnceleme Kayıtları")  # İnceleme tablosu ana başlığı
            
            yorum_filtresi = st.radio(  # Yatay filtre seçenekleri çubuğu
                "Yorum Filtresi",  # Ekran okuyucu erişilebilirlik etiketi
                options=["YORUMLAR", "Olumlu Yorumlar", "Olumsuz Yorumlar"],  # Kullanıcının seçebileceği 3 filtre modu
                horizontal=True,  # Seçenekleri yan yana yatay hizalar
                label_visibility="collapsed"  # Üstteki etiket yazısını gizler
            )
            
            if yorum_filtresi == "Olumlu Yorumlar":  # Sadece olumlu yorumlar seçildiyse
                filtrelenmis_df = df[df["Olumlu mu?"] == True]  # Tabloyu olumlu kayıtlara göre süzer
            elif yorum_filtresi == "Olumsuz Yorumlar":  # Sadece olumsuz yorumlar seçildiyse
                filtrelenmis_df = df[df["Olumlu mu?"] == False]  # Tabloyu olumsuz kayıtlara göre süzer
            else:  # YORUMLAR (tümü) seçiliyse
                filtrelenmis_df = df  # Filtre uygulamadan tüm kayıtları alır
                
            st.caption(f"Gösterilen kayıt sayısı: {len(filtrelenmis_df)} / {toplam_yorum}")  # Filtrelenen kayıt sayısını altta gösterir
            st.dataframe(filtrelenmis_df, use_container_width=True)  # Süzülmüş veri tablosunu tam genişlikte çizer