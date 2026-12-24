import streamlit as st
import streamlit.components.v1 as components
import requests
import json
import pandas as pd
import time
import os
import re
from urllib.parse import quote
from google import genai
from google.genai import types

st.set_page_config(page_title="Steam İnceleme Analizi", layout="wide", initial_sidebar_state="collapsed")

# 2026 Modern Editoryal Karanlık Tema (AI Slop karşıtı, Linear/Vercel/Steam çizgisinde)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    /* Temel Sayfa ve Tipografi */
    .stApp {
        background-color: #090b0f;
        color: #e6edf3;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }
    .block-container {
        max-width: 1180px;
        padding-top: 2.5rem;
        padding-bottom: 4rem;
    }
    h1, h2, h3, h4, h5 {
        color: #f4f7fb !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 600 !important;
        letter-spacing: -0.025em;
    }

    /* Üst Marka Şeridi */
    .topbar-brand {
        display: inline-flex;
        align-items: center;
        gap: 9px;
        font-size: 0.8rem;
        font-weight: 600;
        color: #9ba3b0;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        padding: 4px 0;
    }
    .topbar-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background-color: #3b82f6;
        display: inline-block;
    }

    /* Ana Başlık Alanı */
    .hero-header {
        margin-top: 1.8rem;
        margin-bottom: 1.6rem;
    }
    .hero-title {
        font-size: 2.25rem;
        font-weight: 700;
        color: #f4f7fb;
        letter-spacing: -0.035em;
        line-height: 1.15;
        margin-bottom: 0.5rem;
    }
    .hero-subtitle {
        font-size: 0.98rem;
        color: #8b949e;
        font-weight: 400;
        max-width: 660px;
        line-height: 1.5;
    }

    /* Tek Parça Komut Paneli (Arama + Kontroller) */
    .command-shell {
        background-color: #101319;
        border: 1px solid #1f2530;
        border-radius: 14px;
        padding: 18px 20px 14px 20px;
        margin-bottom: 0.75rem;
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.35);
    }
    .field-label {
        font-size: 0.72rem;
        font-weight: 600;
        color: #7d8590;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 7px;
        display: block;
    }

    /* Input ve Selectbox Modernizasyonu */
    .stTextInput > div > div,
    .stSelectbox > div > div {
        background-color: #0b0d12 !important;
        color: #f4f7fb !important;
        border: 1px solid #262d3a !important;
        border-radius: 9px !important;
        height: 44px !important;
        box-shadow: none !important;
        transition: border-color 0.15s ease, background-color 0.15s ease !important;
    }
    .stTextInput > div > div > input {
        background-color: transparent !important;
        color: #f4f7fb !important;
        font-size: 0.92rem !important;
    }
    .stTextInput > div > div > input::placeholder {
        color: #5c6573 !important;
        opacity: 1 !important;
    }
    .stTextInput > div > div:hover,
    .stSelectbox > div > div:hover {
        border-color: #3a4559 !important;
    }
    .stTextInput > div > div:focus-within,
    .stSelectbox > div > div:focus-within {
        border-color: #3b82f6 !important;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.15) !important;
    }

    /* Birincil Aksiyon Butonu (Analiz Et) */
    .stButton > button {
        background-color: #f4f7fb;
        color: #090b0f;
        border: 1px solid #f4f7fb;
        border-radius: 9px;
        font-family: 'Inter', sans-serif;
        font-size: 0.9rem;
        font-weight: 600;
        height: 44px;
        width: 100%;
        letter-spacing: -0.01em;
        transition: all 0.18s ease;
    }
    .stButton > button:hover {
        background-color: #ffffff;
        border-color: #ffffff;
        color: #090b0f;
        transform: translateY(-1px);
        box-shadow: 0 6px 18px rgba(255, 255, 255, 0.12);
    }
    .stButton > button:active {
        transform: translateY(0);
    }

    /* İkincil Butonlar (Vitrin İncele & Geri Dön) */
    .stButton > button[kind="secondary"] {
        background-color: #141922 !important;
        color: #e6edf3 !important;
        border: 1px solid #262d3a !important;
        border-radius: 8px !important;
        font-size: 0.85rem !important;
        font-weight: 500 !important;
        height: 38px !important;
        width: 100% !important;
        transition: all 0.18s ease !important;
    }
    .stButton > button[kind="secondary"]:hover {
        background-color: #1d2432 !important;
        border-color: #3b82f6 !important;
        color: #ffffff !important;
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25) !important;
    }

    /* Bilgi Butonu (Popover) */
    [data-testid="stPopover"] > button {
        background-color: #0b0d12 !important;
        color: #9ba3b0 !important;
        border: 1px solid #262d3a !important;
        border-radius: 9px !important;
        height: 44px !important;
        width: 100% !important;
        padding: 0 10px !important;
        font-size: 0.85rem !important;
        font-weight: 500 !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 5px !important;
        transition: all 0.15s ease !important;
    }
    [data-testid="stPopover"] > button:hover {
        border-color: #3b82f6 !important;
        color: #f4f7fb !important;
        background-color: #141922 !important;
    }
    [data-testid="stPopover"] > button svg {
        width: 14px !important;
        height: 14px !important;
        flex-shrink: 0 !important;
    }

    /* Sadeleştirilmiş Expander */
    [data-testid="stExpander"] {
        background-color: transparent !important;
        border: none !important;
        box-shadow: none !important;
    }
    [data-testid="stExpander"] details summary {
        background-color: transparent !important;
        border: 1px solid #1c222d !important;
        border-radius: 9px !important;
        padding: 10px 14px !important;
        color: #8b949e !important;
        font-size: 0.84rem !important;
        font-weight: 500 !important;
        transition: border-color 0.15s ease, color 0.15s ease !important;
    }
    [data-testid="stExpander"] details summary:hover {
        border-color: #2f3848 !important;
        color: #e6edf3 !important;
    }
    [data-testid="stExpander"] details[open] > div {
        background-color: #101319 !important;
        border: 1px solid #1f2530 !important;
        border-radius: 9px !important;
        margin-top: 6px !important;
        padding: 14px 16px !important;
    }

    /* Canlı Arama Satırları */
    .steam-search-row {
        display: flex;
        align-items: center;
        gap: 14px;
        background-color: #101319;
        border: 1px solid #1f2530;
        border-radius: 10px;
        padding: 8px 12px;
        margin-bottom: 6px;
        height: 62px;
        box-sizing: border-box;
        transition: border-color 0.15s ease, background-color 0.15s ease;
    }
    .steam-search-row:hover {
        border-color: #323c4d;
        background-color: #141922;
    }
    .steam-search-thumb {
        width: 112px;
        height: 44px;
        object-fit: cover;
        border-radius: 6px;
        border: 1px solid #262d3a;
        flex-shrink: 0;
    }
    .steam-search-info { flex-grow: 1; overflow: hidden; }
    .steam-search-name {
        font-size: 0.92rem;
        font-weight: 600;
        color: #f4f7fb;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        margin: 0;
    }
    .steam-search-meta {
        font-size: 0.78rem;
        color: #7d8590;
        margin: 2px 0 0 0;
    }

    /* Bölüm Başlığı (Vitrin) */
    .section-heading {
        font-size: 1.15rem;
        font-weight: 600;
        color: #f4f7fb;
        letter-spacing: -0.02em;
        margin-top: 2rem;
        margin-bottom: 0.25rem;
    }
    .section-sub {
        font-size: 0.87rem;
        color: #7d8590;
        margin-bottom: 1.1rem;
    }

    /* Modern Vitrin Oyun Kartları */
    .showcase-card {
        background-color: #101319;
        border: 1px solid #1f2530;
        border-radius: 12px;
        overflow: hidden;
        margin-bottom: 8px;
        transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
    }
    .showcase-card:hover {
        transform: translateY(-3px);
        border-color: #354052;
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.4);
    }
    .showcase-img-wrap {
        overflow: hidden;
        width: 100%;
        height: 112px;
        background-color: #0b0d12;
    }
    .showcase-img {
        width: 100%;
        height: 100%;
        object-fit: cover;
        display: block;
        transition: transform 0.35s ease;
    }
    .showcase-card:hover .showcase-img {
        transform: scale(1.04);
    }
    .showcase-body {
        padding: 12px 13px 13px 13px;
    }
    .showcase-title {
        font-size: 0.9rem;
        font-weight: 600;
        color: #f4f7fb;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        margin: 0 0 4px 0;
    }
    .showcase-tag {
        font-size: 0.75rem;
        color: #7d8590;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    /* Analiz Sonuç Sayfası - Hero Banner */
    .steam-hero-container {
        position: relative;
        width: 100%;
        height: 270px;
        border-radius: 14px;
        overflow: hidden;
        background-color: #101319;
        border: 1px solid #1f2530;
        margin-top: 0.9rem;
        margin-bottom: 1rem;
    }
    .steam-hero-bg {
        width: 100%;
        height: 100%;
        object-fit: cover;
        object-position: center;
        filter: brightness(0.8);
    }
    .steam-hero-fallback { filter: blur(6px) brightness(0.5); transform: scale(1.05); }
    .steam-hero-gradient {
        position: absolute;
        inset: 0;
        background: linear-gradient(90deg, rgba(9,11,15,0.96) 0%, rgba(9,11,15,0.58) 52%, rgba(9,11,15,0.12) 100%);
    }
    .steam-logo-overlay {
        position: absolute;
        bottom: 26px;
        left: 30px;
        max-height: 118px;
        max-width: 340px;
        object-fit: contain;
        z-index: 2;
    }
    .steam-fallback-title {
        position: absolute;
        bottom: 28px;
        left: 32px;
        font-size: 2.1rem;
        font-weight: 700;
        color: #f4f7fb;
        text-shadow: 0 2px 12px rgba(0,0,0,0.8);
        z-index: 2;
    }

    /* Meta Bilgi Şeridi */
    .meta-strip {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background-color: #101319;
        border: 1px solid #1f2530;
        border-radius: 12px;
        padding: 13px 18px;
        margin-bottom: 1.5rem;
    }
    .meta-left { display: flex; align-items: center; gap: 14px; }
    .meta-icon {
        width: 68px;
        height: 36px;
        border-radius: 6px;
        object-fit: cover;
        border: 1px solid #262d3a;
    }
    .meta-title { font-size: 1.02rem; font-weight: 600; color: #f4f7fb; margin: 0; }
    .meta-sub { font-size: 0.81rem; color: #7d8590; margin: 2px 0 0 0; }
    .meta-link {
        color: #e6edf3 !important;
        text-decoration: none;
        font-size: 0.83rem;
        font-weight: 500;
        padding: 7px 14px;
        border: 1px solid #262d3a;
        border-radius: 8px;
        background-color: #141922;
        transition: all 0.15s ease;
    }
    .meta-link:hover {
        border-color: #3b82f6;
        color: #ffffff !important;
    }

    /* AI Analiz ve Korelasyon Kartları */
    .ai-box {
        background-color: #101319;
        border: 1px solid #1f2530;
        border-left: 3px solid #3b82f6;
        border-radius: 12px;
        padding: 24px;
        margin-top: 1.2rem;
        margin-bottom: 1.5rem;
    }
    .ai-box-acimasiz {
        background-color: #101319;
        border: 1px solid #1f2530;
        border-left: 3px solid #ef4444;
        border-radius: 12px;
        padding: 24px;
        margin-top: 1.2rem;
        margin-bottom: 1.5rem;
    }
    .ai-box-title {
        font-size: 1.08rem;
        font-weight: 600;
        color: #f4f7fb;
        margin-bottom: 14px;
        border-bottom: 1px solid #1f2530;
        padding-bottom: 10px;
    }
    .ai-section-label {
        font-size: 0.76rem;
        font-weight: 600;
        color: #60a5fa;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-top: 14px;
        margin-bottom: 4px;
    }
    .ai-section-label-red {
        font-size: 0.76rem;
        font-weight: 600;
        color: #f87171;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-top: 14px;
        margin-bottom: 4px;
    }
    .ai-section-text { font-size: 0.92rem; color: #c9d1d9; line-height: 1.6; margin-bottom: 6px; }
    .kor-card {
        background-color: #101319;
        border: 1px solid #1f2530;
        border-left: 3px solid #22c55e;
        border-radius: 10px;
        padding: 16px 20px;
        margin-bottom: 1rem;
    }

    /* Metrik Kartları */
    [data-testid="stMetric"] {
        background-color: #101319;
        border: 1px solid #1f2530;
        border-radius: 12px;
        padding: 18px 20px;
    }
    [data-testid="stMetricLabel"] { color: #7d8590 !important; font-size: 0.78rem !important; font-weight: 500 !important; }
    [data-testid="stMetricValue"] { color: #f4f7fb !important; font-size: 1.65rem !important; font-weight: 700 !important; letter-spacing: -0.02em; }

    /* Yükleme Ekranı */
    .loading-screen {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        min-height: 62vh;
        background-color: #101319;
        border: 1px solid #1f2530;
        border-radius: 16px;
        padding: 48px 24px;
        text-align: center;
        margin-top: 1.5rem;
    }
    .loading-spinner {
        width: 40px;
        height: 40px;
        border: 3px solid #1f2530;
        border-top-color: #f4f7fb;
        border-radius: 50%;
        animation: spin 0.75s linear infinite;
        margin-bottom: 18px;
    }
    @keyframes spin { to { transform: rotate(360deg); } }

    div[data-testid="stRadio"] > div {
        background-color: #101319;
        padding: 7px 14px;
        border-radius: 9px;
        border: 1px solid #1f2530;
        display: inline-flex;
        gap: 16px;
    }
    div[data-testid="InputInstructions"] { display: none !important; }
    iframe[height="0"] { display: none !important; }
</style>
""", unsafe_allow_html=True)

VITRIN_YEDEK_BILGI = {
    "254700": {"ad": "Resident Evil 4 (2014)", "gelistirici": "Capcom", "turler": ["Aksiyon", "Macera"]},
    "730": {"ad": "Counter-Strike 2", "gelistirici": "Valve", "turler": ["Aksiyon", "Oynaması Ücretsiz"]},
    "413150": {"ad": "Stardew Valley", "gelistirici": "ConcernedApe", "turler": ["Bağımsız Yapımcı", "RYO", "Simülasyon"]},
    "292030": {"ad": "The Witcher 3: Wild Hunt", "gelistirici": "CD PROJEKT RED", "turler": ["RYO"]},
    "603850": {"ad": "Age of History II", "gelistirici": "Łukasz Jakowski", "turler": ["Bağımsız Yapımcı", "Strateji"]}
}

if "secili_appid" not in st.session_state:
    st.session_state.secili_appid = "254700"
if "secili_oyun_adi" not in st.session_state:
    st.session_state.secili_oyun_adi = ""
if "sayfa_modu" not in st.session_state:
    st.session_state.sayfa_modu = "vitrin"
if "onbellek_veri" not in st.session_state:
    st.session_state.onbellek_veri = None
if "arama_onbellegi" not in st.session_state:
    st.session_state.arama_onbellegi = {}
if "arama_versiyon" not in st.session_state:
    st.session_state.arama_versiyon = 0
if "aktif_limit" not in st.session_state:
    st.session_state.aktif_limit = 200
if "aktif_mod" not in st.session_state:
    st.session_state.aktif_mod = "guncel"

def oyun_sec(yeni_id, yeni_ad=""):
    st.session_state.secili_appid = str(yeni_id)
    st.session_state.secili_oyun_adi = yeni_ad
    st.session_state.sayfa_modu = "yukleniyor"

def steam_oyun_ara(sorgu_metni):
    anahtar = sorgu_metni.lower()
    if anahtar in st.session_state.arama_onbellegi:
        return st.session_state.arama_onbellegi[anahtar]
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"}
    try:
        search_url = "https://store.steampowered.com/api/storesearch/"
        params = {"term": sorgu_metni, "l": "turkish", "cc": "TR"}
        res = requests.get(search_url, params=params, headers=headers, timeout=3).json()
        sonuclar = []
        for item in res.get("items", [])[:6]:
            oyun_id = str(item["id"])
            fiyat_bilgi = "Ücretsiz"
            if "price" in item and item["price"]:
                fiyat_bilgi = f"${item['price']['final'] / 100:.2f}"
            kapak_img = item.get("tiny_image", f"https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/{oyun_id}/header.jpg")
            sonuclar.append({"id": oyun_id, "ad": item["name"], "fiyat": fiyat_bilgi, "img": kapak_img})
        if sonuclar:
            st.session_state.arama_onbellegi[anahtar] = sonuclar
            return sonuclar
    except Exception:
        pass
    try:
        comm_url = f"https://steamcommunity.com/actions/SearchApps/{quote(sorgu_metni)}"
        res2 = requests.get(comm_url, headers=headers, timeout=4).json()
        sonuclar2 = []
        for item in res2[:6]:
            oyun_id = str(item["appid"])
            kapak_img = f"https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/{oyun_id}/capsule_sm_120.jpg"
            sonuclar2.append({"id": oyun_id, "ad": item["name"], "fiyat": "Steam Mağazası", "img": kapak_img})
        if sonuclar2:
            st.session_state.arama_onbellegi[anahtar] = sonuclar2
            return sonuclar2
    except Exception:
        pass
    return []

def oyun_detay_ve_gorsel_getir(app_id):
    yedek = VITRIN_YEDEK_BILGI.get(str(app_id), {})
    oyun_adi = st.session_state.secili_oyun_adi or yedek.get("ad") or f"Uygulama #{app_id}"
    gelistirici = yedek.get("gelistirici", "Belirtilmemiş")
    turler = yedek.get("turler", [])
    header_img = f"https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/{app_id}/header.jpg"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"}
    try:
        store_url = f"https://store.steampowered.com/api/appdetails?appids={app_id}&l=turkish"
        res = requests.get(store_url, headers=headers, timeout=4).json()
        if str(app_id) in res and res[str(app_id)].get("success"):
            data = res[str(app_id)]["data"]
            oyun_adi = data.get("name", oyun_adi)
            gelistiriciler = data.get("developers", [])
            if gelistiriciler:
                gelistirici = ", ".join(gelistiriciler)
            gelen_turler = [g["description"] for g in data.get("genres", [])]
            if gelen_turler:
                turler = gelen_turler
            header_img = data.get("header_image", header_img)
    except Exception:
        try:
            comm_hub = f"https://steamcommunity.com/app/{app_id}"
            html_metin = requests.get(comm_hub, headers=headers, timeout=4).text
            baslik_eslesme = re.search(r'<div class="apphub_AppName[^"]*">([^<]+)</div>', html_metin)
            if baslik_eslesme:
                oyun_adi = baslik_eslesme.group(1).strip()
        except Exception:
            pass
    hero_url = f"https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/{app_id}/library_hero.jpg"
    logo_url = f"https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/{app_id}/logo.png"
    return {"ad": oyun_adi, "gelistirici": gelistirici, "turler": turler, "hero": hero_url, "logo": logo_url, "header": header_img}

def canli_veri_cek(app_id, max_reviews, mod="guncel"):
    url = "https://api.steampowered.com/IUserReviewsService/GetAppReviews/v1/"
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0'}
    genel_ozet = {}
    cursor = "*"

    if mod == "guncel":
        tum_incelemeler = []
        while len(tum_incelemeler) < max_reviews:
            girdi = {"appid": int(app_id), "filter": 1, "languages": ["all"], "num_per_page": 100, "cursor": cursor}
            response = requests.get(url, params={"input_json": json.dumps(girdi)}, headers=headers, timeout=10)
            if response.status_code != 200:
                break
            sayfa = response.json().get("response", {})
            if not genel_ozet and "query_summary" in sayfa:
                genel_ozet = sayfa["query_summary"]
            incelemeler = sayfa.get("reviews", [])
            if not incelemeler:
                break
            for rv in incelemeler:
                oynama_dk = rv.get("author", {}).get("playtime_at_review", rv.get("author", {}).get("playtime_forever", 0))
                tum_incelemeler.append({
                    "Dil": rv.get("language", "unknown"),
                    "Yorum Metni": rv.get("review", ""),
                    "Olumlu mu?": bool(rv.get("voted_up", True)),
                    "Faydalı Oyu": int(rv.get("votes_up", 0)),
                    "Oynama Süresi (Saat)": round(oynama_dk / 60, 1)
                })
            yeni_cursor = sayfa.get("cursor")
            if not yeni_cursor or yeni_cursor == cursor:
                break
            cursor = yeni_cursor
            time.sleep(0.05)
        return tum_incelemeler[:max_reviews], genel_ozet

    elif mod == "acimasiz":
        olumsuzlar = []
        taranan_sayfa = 0
        while len(olumsuzlar) < max_reviews and taranan_sayfa < 12:
            girdi = {"appid": int(app_id), "filter": 1, "review_type": 2, "languages": ["all"], "num_per_page": 100, "cursor": cursor}
            response = requests.get(url, params={"input_json": json.dumps(girdi)}, headers=headers, timeout=10)
            if response.status_code != 200:
                break
            sayfa = response.json().get("response", {})
            if not genel_ozet and "query_summary" in sayfa:
                genel_ozet = sayfa["query_summary"]
            incelemeler = sayfa.get("reviews", [])
            if not incelemeler:
                break
            for rv in incelemeler:
                if bool(rv.get("voted_up", False)):
                    continue
                oynama_dk = rv.get("author", {}).get("playtime_at_review", rv.get("author", {}).get("playtime_forever", 0))
                olumsuzlar.append({
                    "Dil": rv.get("language", "unknown"),
                    "Yorum Metni": rv.get("review", ""),
                    "Olumlu mu?": False,
                    "Faydalı Oyu": int(rv.get("votes_up", 0)),
                    "Oynama Süresi (Saat)": round(oynama_dk / 60, 1)
                })
            yeni_cursor = sayfa.get("cursor")
            if not yeni_cursor or yeni_cursor == cursor:
                break
            cursor = yeni_cursor
            taranan_sayfa += 1
            time.sleep(0.05)
        return olumsuzlar[:max_reviews], genel_ozet

    else:
        hedef_yarim = max_reviews // 2
        olumlular = []
        olumsuzlar = []
        taranan_sayfa = 0
        while (len(olumlular) < hedef_yarim or len(olumsuzlar) < hedef_yarim) and taranan_sayfa < 20:
            girdi = {"appid": int(app_id), "filter": 1, "languages": ["all"], "num_per_page": 100, "cursor": cursor}
            response = requests.get(url, params={"input_json": json.dumps(girdi)}, headers=headers, timeout=10)
            if response.status_code != 200:
                break
            sayfa = response.json().get("response", {})
            if not genel_ozet and "query_summary" in sayfa:
                genel_ozet = sayfa["query_summary"]
            incelemeler = sayfa.get("reviews", [])
            if not incelemeler:
                break
            for rv in incelemeler:
                oynama_dk = rv.get("author", {}).get("playtime_at_review", rv.get("author", {}).get("playtime_forever", 0))
                oy_durumu = bool(rv.get("voted_up", True))
                kayit = {
                    "Dil": rv.get("language", "unknown"),
                    "Yorum Metni": rv.get("review", ""),
                    "Olumlu mu?": oy_durumu,
                    "Faydalı Oyu": int(rv.get("votes_up", 0)),
                    "Oynama Süresi (Saat)": round(oynama_dk / 60, 1)
                }
                if oy_durumu and len(olumlular) < hedef_yarim:
                    olumlular.append(kayit)
                elif not oy_durumu and len(olumsuzlar) < hedef_yarim:
                    olumsuzlar.append(kayit)
            yeni_cursor = sayfa.get("cursor")
            if not yeni_cursor or yeni_cursor == cursor:
                break
            cursor = yeni_cursor
            taranan_sayfa += 1
            time.sleep(0.05)
        return olumlular + olumsuzlar, genel_ozet

def gemini_ile_derin_analiz(df, oyun_bilgi, genel_ozet, api_key, mod="guncel"):
    if not api_key:
        return None
    toplam_yorum = len(df)
    olumlu_orani = round((df["Olumlu mu?"].sum() / toplam_yorum) * 100, 1)
    genel_skor = genel_ozet.get("review_score_desc", "Bilinmiyor")

    if mod == "acimasiz":
        olumsuz_ornekler = [y[:420] for y in df[df["Olumlu mu?"] == False].sort_values(by="Faydalı Oyu", ascending=False)["Yorum Metni"].head(25).tolist()]
        prompt = f"""
        Sen acımasız ve titiz bir oyun eleştirmenisin. '{oyun_bilgi['ad']}' (Geliştirici: {oyun_bilgi['gelistirici']}, Tür: {', '.join(oyun_bilgi['turler'])}) oyunu için YALNIZCA olumsuz oyuncu yorumlarını inceliyorsun ({toplam_yorum} olumsuz inceleme).
        Olumsuz Yorum Örnekleri: {json.dumps(olumsuz_ornekler, ensure_ascii=False)}

        Övgülerden bahsetme; yalnızca oyuncuların şikayet ettiği somut sorunları şu 4 kategoriye ayırarak tek bir JSON nesnesi döndür:
        1. "oynanis_ve_kontroller": Oynanış mekanikleri, kontroller, kamera, vuruş hissi veya yapay zeka ile ilgili eleştiriler (2-3 net cümle).
        2. "grafik_ve_teknik": Grafikler, optimizasyon, FPS düşüşleri, çökmeler, buglar veya eski görsellik eleştirileri (2-3 net cümle).
        3. "hikaye_ve_icerik": Hikaye anlatımı, görev tasarımı, içerik tekrarı, süre kısalığı veya atmosfer eksikleri (2-3 net cümle).
        4. "fiyat_performans": Oyunun fiyatını hak edip etmediği, DLC/mikro ödeme politikası ve genel şikayet özeti (2-3 net cümle).
        """
    else:
        olumlu_ornekler = [y[:400] for y in df[df["Olumlu mu?"] == True].sort_values(by="Faydalı Oyu", ascending=False)["Yorum Metni"].head(15).tolist()]
        olumsuz_ornekler = [y[:400] for y in df[df["Olumlu mu?"] == False].sort_values(by="Faydalı Oyu", ascending=False)["Yorum Metni"].head(15).tolist()]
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

    client = genai.Client(api_key=api_key)
    modeller = ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite"]
    son_hata = ""
    for model_adi in modeller:
        for deneme in range(2):
            try:
                response = client.models.generate_content(
                    model=model_adi,
                    contents=prompt,
                    config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0.3)
                )
                parsed = json.loads(response.text)
                if isinstance(parsed, list) and len(parsed) > 0:
                    parsed = parsed[0]
                if isinstance(parsed, dict):
                    return parsed
                return {"hata": "Yapay zeka yanıt formatı beklenenden farklı döndü. Lütfen tekrar deneyin."}
            except Exception as e:
                son_hata = str(e)
                if "503" in son_hata or "UNAVAILABLE" in son_hata:
                    time.sleep(1.2)
                    continue
                return {"hata": f"Yapay zeka analizi sırasında hata oluştu: {son_hata}"}
    return {"hata": "Yapay zeka sunucusu şu an geçici olarak yoğun (503). Lütfen birkaç saniye sonra tekrar deneyin."}

gemini_api_key = os.environ.get("GEMINI_API_KEY", "")
try:
    if not gemini_api_key and "GEMINI_API_KEY" in st.secrets:
        gemini_api_key = st.secrets["GEMINI_API_KEY"]
except Exception:
    pass

# =====================================================================
# 1. EKRAN MODU: TAM EKRAN YÜKLEME
# =====================================================================
if st.session_state.sayfa_modu == "yukleniyor":
    temiz_id = st.session_state.secili_appid
    aktif_mod = st.session_state.aktif_mod
    baslik_metni = st.session_state.secili_oyun_adi or f"AppID #{temiz_id}"
    alt_not = "Yalnızca olumsuz eleştiriler toplanıyor ve kategori bazlı şikayet analizi hazırlanıyor (bu işlem birkaç saniye daha uzun sürebilir)..." if aktif_mod == "acimasiz" else "Steam verileri çekiliyor, oynanış süresi korelasyonu hesaplanıyor ve yapay zeka yorumları değerlendiriyor..."

    st.markdown(f"""
    <div class="loading-screen">
        <div class="loading-spinner"></div>
        <div style="font-size: 1.25rem; font-weight: 600; color: #f4f7fb; margin-bottom: 8px;">{baslik_metni} analiz ediliyor...</div>
        <div style="font-size: 0.9rem; color: #7d8590; max-width: 480px;">{alt_not}</div>
    </div>
    """, unsafe_allow_html=True)

    oyun_bilgi = oyun_detay_ve_gorsel_getir(temiz_id)
    ham_veri, genel_ozet = canli_veri_cek(temiz_id, st.session_state.aktif_limit, aktif_mod)
    df_gecici = pd.DataFrame(ham_veri) if ham_veri else pd.DataFrame()
    ai_sonuc = gemini_ile_derin_analiz(df_gecici, oyun_bilgi, genel_ozet, gemini_api_key, aktif_mod) if not df_gecici.empty else None
    st.session_state.onbellek_veri = {"oyun_bilgi": oyun_bilgi, "ham_veri": ham_veri, "genel_ozet": genel_ozet, "ai_sonuc": ai_sonuc, "mod": aktif_mod}
    st.session_state.sayfa_modu = "analiz"
    st.rerun()

# =====================================================================
# 2. EKRAN MODU: MODERN ANA VİTRİN VE CANLI ARAMA
# =====================================================================
elif st.session_state.sayfa_modu == "vitrin":
    nav_col1, nav_col2, nav_col3 = st.columns([2.0, 5.0, 3.0])
    with nav_col1:
        st.markdown('<div class="topbar-brand"><span class="topbar-dot"></span>Steam Analiz Paneli</div>', unsafe_allow_html=True)
    if not gemini_api_key:
        with nav_col3:
            gemini_api_key = st.text_input("Gemini API Key", type="password", label_visibility="collapsed", placeholder="Gemini API Anahtarı Giriniz")

    st.markdown("""
    <div class="hero-header">
        <div class="hero-title">Steam İnceleme Analiz Paneli</div>
        <div class="hero-subtitle">Oyuncu yorumlarını canlı olarak çekin, oynanış süresi ile memnuniyet korelasyonunu ölçün ve yapay zeka destekli özet raporları saniyeler içinde oluşturun.</div>
    </div>
    """, unsafe_allow_html=True)

    # Komut Paneli (Tek parça yüzey görünümü)
    st.markdown('<div class="command-shell">', unsafe_allow_html=True)
    cmd_col1, cmd_col2, cmd_col3, cmd_col4, cmd_col5 = st.columns([2.8, 1.4, 2.25, 0.78, 1.3])

    with cmd_col1:
        st.markdown('<span class="field-label">Oyun Adı veya AppID</span>', unsafe_allow_html=True)
        arama_girdisi = st.text_input("Oyun Adı veya AppID", placeholder="Örn. Stardew Valley, Witcher 3 veya 254700", label_visibility="collapsed", key=f"canli_oyun_kutusu_{st.session_state.arama_versiyon}")

    with cmd_col2:
        st.markdown('<span class="field-label">Veri Miktarı</span>', unsafe_allow_html=True)
        yorum_limiti = st.selectbox("Veri Miktarı", options=[100, 200, 300, 500], index=1, format_func=lambda x: f"{x} İnceleme", label_visibility="collapsed")
        st.session_state.aktif_limit = yorum_limiti

    with cmd_col3:
        st.markdown('<span class="field-label">Örneklem Modu</span>', unsafe_allow_html=True)
        mod_etiketleri = {
            "guncel": "Son İncelemeler (Doğal)",
            "dengeli": "Dengeli (%50 Olumlu / %50 Olumsuz)",
            "acimasiz": "Acımasız (Sadece Olumsuz)"
        }
        cekme_modu = st.selectbox("Örneklem Modu", options=["guncel", "dengeli", "acimasiz"], format_func=lambda x: mod_etiketleri[x], label_visibility="collapsed")
        st.session_state.aktif_mod = cekme_modu

    with cmd_col4:
        st.markdown('<span class="field-label">&nbsp;</span>', unsafe_allow_html=True)
        with st.popover("Bilgi"):
            st.markdown("""
            **Örneklem Modları Nedir?**
            
            * **Son İncelemeler (Doğal):** Oyunun Steam'deki gerçek ve filtrelenmemiş güncel beğeni oranını yansıtır.
            * **Dengeli (%50 Olumlu / %50 Olumsuz):** Eşit sayıda olumlu ve olumsuz yorum toplar. Gizli kalmış teknik sorunları yakalamak için idealdir.
            * **Acımasız (Sadece Olumsuz):** Yalnızca olumsuz yorumları toplayarak oyuncuların kontroller, grafikler, hikaye ve fiyat/performans gibi hangi özelliklerden daha çok şikayetçi olduğunu kategorilere ayırarak analiz eder.
            """)

    with cmd_col5:
        st.markdown('<span class="field-label">&nbsp;</span>', unsafe_allow_html=True)
        buton_tiklandi = st.button("Analiz Et")
    st.markdown('</div>', unsafe_allow_html=True)

    temiz_girdi = (arama_girdisi or "").strip()

    if buton_tiklandi:
        if temiz_girdi.isdigit():
            oyun_sec(temiz_girdi)
            st.rerun()
        elif len(temiz_girdi) >= 2:
            ilk_liste = steam_oyun_ara(temiz_girdi)
            if ilk_liste:
                oyun_sec(ilk_liste[0]["id"], ilk_liste[0]["ad"])
                st.rerun()

    if temiz_girdi and not temiz_girdi.isdigit() and len(temiz_girdi) >= 2:
        canli_sonuclar = steam_oyun_ara(temiz_girdi)
        if canli_sonuclar:
            st.markdown("##### Eşleşen Steam Oyunları")
            for item in canli_sonuclar:
                s_col1, s_col2 = st.columns([5.5, 1.2])
                with s_col1:
                    st.markdown(f"""
                    <div class="steam-search-row">
                        <img class="steam-search-thumb" src="{item['img']}" onerror="this.style.display='none';">
                        <div class="steam-search-info">
                            <p class="steam-search-name">{item['ad']}</p>
                            <p class="steam-search-meta">{item['fiyat']} &nbsp;&bull;&nbsp; AppID: {item['id']}</p>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                with s_col2:
                    st.button("Analiz Et", key=f"live_pick_{item['id']}", on_click=oyun_sec, args=(item["id"], item["ad"]))

    with st.expander("Aramada oyun çıkmazsa AppID nasıl bulunur?"):
        st.markdown("""
        Oyun adını yazarken altta canlı açılan listeden seçim yapabilir veya doğrudan **AppID** rakamını yazıp **Analiz Et** butonuna basabilirsiniz:
        * **Mağaza Bağlantısından:** Oyunun Steam mağaza sayfasındaki web adresinde `/app/` ifadesinden hemen sonra gelen sayı AppID değeridir (Örnek: `store.steampowered.com/app/`**`254700`**`/Resident_Evil_4/`).
        * **Veritabanı Aramasıyla:** Tüm Steam oyunlarının kimlik numaralarını [SteamDB Veritabanı](https://steamdb.info/) üzerinden oyun adıyla aratarak doğrudan kopyalayabilirsiniz.
        """)

    st.markdown("""
    <div class="section-heading">Referans Oyun Vitrini</div>
    <div class="section-sub">Hızlı analiz başlatmak için aşağıdaki kategorilerden bir oyun seçin veya yukarıdaki kutudan arama yapın.</div>
    """, unsafe_allow_html=True)

    vitrin_oyunlari = [
        {"id": "254700", "ad": "Resident Evil 4 (2014)", "tur": "Aksiyon / Korku"},
        {"id": "730", "ad": "Counter-Strike 2", "tur": "FPS / Rekabetçi"},
        {"id": "413150", "ad": "Stardew Valley", "tur": "Simülasyon"},
        {"id": "292030", "ad": "The Witcher 3", "tur": "RYO / Açık Dünya"},
        {"id": "603850", "ad": "Age of History II", "tur": "Strateji"}
    ]

    kart_sutunlari = st.columns(5)
    for idx, oyun in enumerate(vitrin_oyunlari):
        with kart_sutunlari[idx]:
            kapak_url = f"https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/{oyun['id']}/header.jpg"
            st.markdown(f"""
            <div class="showcase-card">
                <div class="showcase-img-wrap">
                    <img class="showcase-img" src="{kapak_url}">
                </div>
                <div class="showcase-body">
                    <div class="showcase-title">{oyun['ad']}</div>
                    <div class="showcase-tag">{oyun['tur']} &bull; {oyun['id']}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            st.button("İncele", key=f"btn_{oyun['id']}", type="secondary", on_click=oyun_sec, args=(oyun["id"], oyun["ad"]))

    components.html("""
    <script>
    (function() {
        const doc = window.parent.document;
        let timer = null;
        function bagla() {
            const input = doc.querySelector('input[placeholder*="Stardew Valley"]');
            if (!input || input.dataset.canliAktif === "1") return;
            input.dataset.canliAktif = "1";
            input.addEventListener('input', function() {
                clearTimeout(timer);
                const val = input.value;
                const pos = input.selectionStart;
                timer = setTimeout(function() {
                    if (val.trim().length >= 2 || val.trim().length === 0) {
                        input.blur();
                        setTimeout(function() {
                            const yeniInput = doc.querySelector('input[placeholder*="Stardew Valley"]');
                            if (yeniInput) {
                                yeniInput.focus();
                                try { yeniInput.setSelectionRange(pos, pos); } catch(e) {}
                            }
                        }, 90);
                    }
                }, 350);
            });
        }
        bagla();
        new MutationObserver(bagla).observe(doc.body, { childList: true, subtree: true });
    })();
    </script>
    """, height=0)

# =====================================================================
# 3. EKRAN MODU: ANALİZ SONUÇ EKRANI
# =====================================================================
elif st.session_state.sayfa_modu == "analiz":
    temiz_id = st.session_state.secili_appid
    yorum_limiti = st.session_state.aktif_limit
    cekme_modu = st.session_state.aktif_mod

    top_c1, top_c2, top_c3, top_c4 = st.columns([1.9, 3.1, 1.6, 2.2])
    with top_c1:
        if st.button("← Yeni Arama / Vitrin", key="home_logo_btn", type="secondary"):
            st.session_state.sayfa_modu = "vitrin"
            st.session_state.onbellek_veri = None
            st.session_state.arama_versiyon += 1
            st.rerun()
    with top_c3:
        yeni_limit = st.selectbox("Limit", options=[100, 200, 300, 500], index=[100, 200, 300, 500].index(yorum_limiti), format_func=lambda x: f"{x} İnceleme", label_visibility="collapsed", key="sonuc_limit")
        if yeni_limit != yorum_limiti:
            st.session_state.aktif_limit = yeni_limit
            st.session_state.sayfa_modu = "yukleniyor"
            st.rerun()
    with top_c4:
        sonuc_mod_etiketleri = {
            "guncel": "Son İncelemeler (Doğal)",
            "dengeli": "Dengeli (%50 / %50)",
            "acimasiz": "Acımasız (Sadece Olumsuz)"
        }
        mod_listesi = ["guncel", "dengeli", "acimasiz"]
        yeni_mod = st.selectbox("Mod", options=mod_listesi, index=mod_listesi.index(cekme_modu), format_func=lambda x: sonuc_mod_etiketleri[x], label_visibility="collapsed", key="sonuc_mod")
        if yeni_mod != cekme_modu:
            st.session_state.aktif_mod = yeni_mod
            st.session_state.sayfa_modu = "yukleniyor"
            st.rerun()

    if not temiz_id.isdigit() or st.session_state.onbellek_veri is None:
        st.error("Geçersiz format veya veri bulunamadı. Lütfen yeni bir arama yapın.")
    else:
        oyun_bilgi = st.session_state.onbellek_veri["oyun_bilgi"]
        ham_veri = st.session_state.onbellek_veri["ham_veri"]
        genel_ozet = st.session_state.onbellek_veri["genel_ozet"]
        ai_sonuc = st.session_state.onbellek_veri["ai_sonuc"]
        analiz_modu = st.session_state.onbellek_veri.get("mod", cekme_modu)

        if isinstance(ai_sonuc, list) and len(ai_sonuc) > 0:
            ai_sonuc = ai_sonuc[0]
        if not ham_veri:
            st.warning("Bu AppID için inceleme verisi bulunamadı. Numarayı kontrol edip tekrar deneyiniz.")
        else:
            df = pd.DataFrame(ham_veri)

            st.markdown(f"""
            <div class="steam-hero-container">
                <img class="steam-hero-bg" src="{oyun_bilgi['hero']}" onerror="this.onerror=null; this.src='{oyun_bilgi['header']}'; this.classList.add('steam-hero-fallback');">
                <div class="steam-hero-gradient"></div>
                <img class="steam-logo-overlay" src="{oyun_bilgi['logo']}" onerror="this.style.display='none'; document.getElementById('fallback-title-{temiz_id}').style.display='block';">
                <div id="fallback-title-{temiz_id}" class="steam-fallback-title" style="display:none;">{oyun_bilgi['ad']}</div>
            </div>
            <div class="meta-strip">
                <div class="meta-left">
                    <img class="meta-icon" src="{oyun_bilgi['header']}" onerror="this.style.display='none';">
                    <div>
                        <p class="meta-title">{oyun_bilgi['ad']}</p>
                        <p class="meta-sub">Geliştirici: {oyun_bilgi['gelistirici']} &nbsp;&bull;&nbsp; Tür: {', '.join(oyun_bilgi['turler']) if oyun_bilgi['turler'] else 'Belirtilmemiş'} &nbsp;&bull;&nbsp; AppID: {temiz_id}</p>
                    </div>
                </div>
                <a class="meta-link" href="https://store.steampowered.com/app/{temiz_id}/" target="_blank">Steam Mağazasında Aç</a>
            </div>
            """, unsafe_allow_html=True)

            col1, col2, col3, col4 = st.columns(4)
            toplam_yorum = len(df)
            olumlu_sayisi = df["Olumlu mu?"].sum()
            olumsuz_sayisi = toplam_yorum - olumlu_sayisi
            olumlu_orani = round((olumlu_sayisi / toplam_yorum) * 100, 1)
            ort_saat = round(df["Oynama Süresi (Saat)"].mean(), 1)

            col1.metric("İncelenen Örneklem", f"{toplam_yorum} Yorum")
            col2.metric("Örneklem Olumlu Oranı", f"%{olumlu_orani}")
            col3.metric("Olumsuz Değerlendirme", f"{olumsuz_sayisi} Yorum")
            col4.metric("Ort. Oynama Süresi", f"{ort_saat} Saat")

            st.markdown("<br>", unsafe_allow_html=True)

            grafik_col1, grafik_col2 = st.columns(2)
            with grafik_col1:
                st.markdown("#### Değerlendirme Dağılımı")
                duygu_sayilari = df["Olumlu mu?"].value_counts()
                duygu_sayilari.index = duygu_sayilari.index.map({True: "Olumlu", False: "Olumsuz"})
                st.bar_chart(duygu_sayilari, color="#3b82f6")
            with grafik_col2:
                st.markdown("#### İnceleme Dili Dağılımı (İlk 5)")
                dil_sayilari = df["Dil"].value_counts().head(5)
                st.bar_chart(dil_sayilari, color="#22c55e")

            st.markdown("#### Oynanış Süresine Göre Memnuniyet Analizi (Korelasyon)")
            korelasyon_r = df["Oynama Süresi (Saat)"].corr(df["Olumlu mu?"].astype(int))
            korelasyon_r = 0.0 if pd.isna(korelasyon_r) else round(korelasyon_r, 3)

            if analiz_modu == "acimasiz":
                kor_aciklama = "Acımasız (Sadece Olumsuz) mod aktif — tüm örneklem eleştirilerden oluştuğu için aşağıdaki tablo eleştiri yapan oyuncuların oynanış süresi dağılımını gösterir."
            elif abs(korelasyon_r) < 0.1:
                kor_aciklama = "Çok zayıf / nötr ilişki — oynama süresi arttıkça memnuniyet oranında belirgin bir değişim görülmüyor."
            elif korelasyon_r >= 0.1:
                kor_aciklama = "Pozitif ilişki — oyunu daha uzun süre oynayan oyuncuların memnuniyet oranı daha yüksek."
            else:
                kor_aciklama = "Negatif ilişki — oynama süresi uzadıkça olumsuz eleştiri oranı artış gösteriyor."

            st.markdown(f"""
            <div class="kor-card">
                <span style="font-size:0.78rem; font-weight:600; color:#22c55e; text-transform:uppercase; letter-spacing:0.05em;">Pearson Korelasyon Katsayısı (r = {korelasyon_r})</span><br>
                <span style="font-size:0.92rem; color:#c9d1d9;">{kor_aciklama}</span>
            </div>
            """, unsafe_allow_html=True)

            df_sure = df.copy()
            sinirlar = [-1, 2, 10, 50, float("inf")]
            etiketler = ["0-2 Saat (İlk İzlenim)", "2-10 Saat (Erken Aşama)", "10-50 Saat (Orta Düzey)", "50+ Saat (Kemik Kitle)"]
            df_sure["Süre Dilimi"] = pd.cut(df_sure["Oynama Süresi (Saat)"], bins=sinirlar, labels=etiketler)
            dilim_tablo = df_sure.groupby("Süre Dilimi", observed=False).agg(
                İnceleme_Sayısı=("Olumlu mu?", "count"),
                Olumlu_Oran=("Olumlu mu?", lambda x: round(x.mean() * 100, 1) if len(x) > 0 else 0.0)
            ).reset_index()

            kor_col1, kor_col2 = st.columns([1.4, 1])
            with kor_col1:
                grafik_sutun = "İnceleme_Sayısı" if analiz_modu == "acimasiz" else "Olumlu_Oran"
                st.bar_chart(dilim_tablo.set_index("Süre Dilimi")[grafik_sutun], color="#8b5cf6", height=250)
            with kor_col2:
                st.dataframe(dilim_tablo, use_container_width=True, hide_index=True)

            if ai_sonuc is None:
                st.info("Bağlamsal AI İnceleme Analizi için API anahtarınızı Secrets ayarlarına ekleyiniz.")
            elif not isinstance(ai_sonuc, dict):
                st.error("Yapay zeka analizi işlenirken beklenmeyen bir format oluştu. Lütfen tekrar deneyiniz.")
            elif "hata" in ai_sonuc:
                st.error(ai_sonuc['hata'])
            elif analiz_modu == "acimasiz":
                st.markdown(f"""
                <div class="ai-box-acimasiz">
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
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="ai-box">
                    <div class="ai-box-title">AI Bağlamsal İnceleme Analizi — {oyun_bilgi['ad']}</div>
                    <div class="ai-section-label">Genel Değerlendirme ve Oyuncu Algısı</div>
                    <div class="ai-section-text">{ai_sonuc.get('genel_durum', '')}</div>
                    <div class="ai-section-label">Öne Çıkan ve En Çok Övülen Yönler</div>
                    <div class="ai-section-text">{ai_sonuc.get('begenilen_yonler', '')}</div>
                    <div class="ai-section-label">Eleştiri Alan Noktalar ve Eksikler</div>
                    <div class="ai-section-text">{ai_sonuc.get('elestirilen_yonler', '')}</div>
                    <div class="ai-section-label">Hedef Kitle Profili ve Benzer Oyun Önerileri</div>
                    <div class="ai-section-text">{ai_sonuc.get('kitle_ve_oneriler', '')}</div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("#### İnceleme Kayıtları")
            yorum_filtresi = st.radio("Yorum Filtresi", options=["YORUMLAR", "Olumlu Yorumlar", "Olumsuz Yorumlar"], horizontal=True, label_visibility="collapsed")
            if yorum_filtresi == "Olumlu Yorumlar":
                filtrelenmis_df = df[df["Olumlu mu?"] == True]
            elif yorum_filtresi == "Olumsuz Yorumlar":
                filtrelenmis_df = df[df["Olumlu mu?"] == False]
            else:
                filtrelenmis_df = df

            st.caption(f"Gösterilen kayıt sayısı: {len(filtrelenmis_df)} / {toplam_yorum}")
            st.dataframe(filtrelenmis_df, use_container_width=True)