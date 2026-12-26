import html  # Burada HTML karakter çözücüyü ekledik
import json  # Burada JSON dosya işlemlerini ekledik
import re  # Burada metin arama aracını ekledik
import time  # Burada istek arası bekleme ekledik
from pathlib import Path  # Burada dosya yolu aracını ekledik

import requests  # Burada internetten veri çekmeyi ekledik

KLASOR = Path(__file__).parent / "veri"  # Burada kayıt klasörünü yanımıza kurduk
HAM = KLASOR / "ham"  # Burada oyun başına kayıt klasörü
HEDEF = 100  # Burada her duygu için yorum hedefi
SAYFA_SINIRI = 10  # Burada en fazla sayfa sayısını belirledik

OYUNLAR = {  # Burada türlere göre oyunları listeledik
    "Aksiyon/Korku": [254700, 2050650, 883710, 952060, 418370, 1196590, 21690, 221040, 1693980, 238320],  # Burada korku oyunlarını yazdık
    "FPS/Rekabetçi": [730, 440, 1172470, 359550, 578080, 581320, 594650, 2357570, 393380, 550],  # Burada rekabetçi nişancı oyunlarını yazdık
    "RYO/Açık Dünya": [292030, 489830, 1245620, 377160, 1091500, 374320, 1086940, 307690, 391540, 1671210],  # Burada rol ve açık dünya
    "Simülasyon/Çiftçilik": [413150, 1248130, 433340, 666140, 1158160, 1432860, 673950, 2142790, 1245560, 1062520],  # Burada çiftçilik oyunlarını yazdık
    "Strateji": [603850, 289070, 813780, 1142710, 394360, 1158310, 236850, 281990, 268500, 231430],  # Burada strateji oyunlarını yazdık
}  # Burada oyun listesini kapattık


def json_al(url, ayarlar):  # Burada güvenli istek fonksiyonu yazdık
    for deneme in range(3):  # Burada en fazla üç deneme
        try:  # Burada hataya karşı denemeye başladık
            cevap = requests.get(url, params=ayarlar, timeout=20)  # Burada isteği gönderip cevabı aldık
            cevap.raise_for_status()  # Burada hatalı cevap kodunu yakaladık
            return cevap.json()  # Burada cevabı sözlük olarak döndürdük
        except (requests.RequestException, ValueError) as hata:  # Burada bağlantı ve format hatası
            print("  Tekrar deneniyor:", hata)  # Burada hatayı ekrana yazdık
            time.sleep(5)  # Burada tekrar öncesi bekledik
    raise RuntimeError("Sunucuya ulaşılamadı")  # Burada üç deneme de başarısız


def sayfa_bilgisi(kimlik):  # Burada ad ve etiketleri aldık
    cerezler = {"birthtime": "0", "lastagecheckage": "1-0-1990", "wants_mature_content": "1"}  # Burada yaş doğrulama ekranını geçtik
    cevap = requests.get(f"https://store.steampowered.com/app/{kimlik}/", params={"l": "english"}, cookies=cerezler, timeout=20)  # Burada mağaza sayfasını indirdik
    cevap.raise_for_status()  # Burada hatalı cevabı yakaladık
    ad = re.search(r'apphub_AppName[^>]*>([^<]+)<', cevap.text)  # Burada sayfada oyun adını aradık
    etiketler = [html.unescape(e.strip()) for e in re.findall(r'class="app_tag"[^>]*>([^<]+)</a>', cevap.text)]  # Burada kullanıcı etiketlerini topladık
    if not ad or not etiketler:  # Burada eksik bilgi var mı
        raise RuntimeError("Mağaza sayfasından ad/etiket okunamadı")  # Burada eksik kaydı engelledik
    return html.unescape(ad.group(1).strip()), etiketler  # Burada adı ve etiketleri döndürdük


def api_al(girdi):  # Burada sitenin kullandığı API
    url = "https://api.steampowered.com/IUserReviewsService/GetAppReviews/v1/"  # Burada çalışan yorum adresini yazdık
    return json_al(url, {"input_json": json.dumps(girdi)}).get("response", {})  # Burada cevabın içini döndürdük


def yorum_cek(kimlik, tur):  # Burada olumlu veya olumsuz çektik
    yorumlar, imlec = {}, "*"  # Burada boş kayıt ve başlangıç
    for sayfa in range(SAYFA_SINIRI):  # Burada sayfaları sırayla gezdik
        girdi = {"appid": kimlik, "filter": 1, "review_type": 1 if tur == "positive" else 2, "languages": ["english"], "num_per_page": 100, "cursor": imlec}  # Burada istek ayarlarını hazırladık
        veri = api_al(girdi)  # Burada Steam'den bir sayfa aldık
        for y in veri.get("reviews", []):  # Burada her yorumu tek gezdik
            if y["voted_up"] == (tur == "positive") and len(y["review"].split()) >= 5:  # Burada duygu ve uzunluk süzdük
                yorumlar[y["recommendationid"]] = {"id": y["recommendationid"], "metin": y["review"], "olumlu": y["voted_up"], "oynama_dk": y["author"].get("playtime_at_review", 0), "tarih": y["timestamp_created"]}  # Burada tekrarsız şekilde kaydettik
        yeni = veri.get("cursor")  # Burada sonraki sayfa imlecini aldık
        time.sleep(1)  # Burada Steam'i yormamak için bekledik
        if len(yorumlar) >= HEDEF or not yeni or yeni == imlec or not veri.get("reviews"):  # Burada durma şartlarını kontrol ettik
            break  # Burada sayfa döngüsünden çıktık
        imlec = yeni  # Burada sonraki sayfaya geçtik
    return list(yorumlar.values())[:HEDEF]  # Burada hedef kadar yorum döndürdük


def oyun_cek(kimlik, kategori):  # Burada bir oyunun verisini topladık
    ad, etiketler = sayfa_bilgisi(kimlik)  # Burada ad ve etiketleri aldık
    ozet = api_al({"appid": kimlik, "filter": 1, "languages": ["all"], "num_per_page": 1, "cursor": "*"}).get("query_summary", {})  # Burada gerçek puan özetini aldık
    if "total_positive" not in ozet:  # Burada puan bilgisi geldi mi
        print("  Uyarı: puan özeti eksik:", ozet)  # Burada eksikliği ekrana yazdık
    toplam = ozet.get("total_reviews", 0)  # Burada toplam yorum sayısını aldık
    oran = round(100 * ozet["total_positive"] / toplam, 1) if toplam and "total_positive" in ozet else None  # Burada olumlu yüzdesini hesapladık
    oyun = {"appid": kimlik, "ad": ad, "kategori": kategori, "etiketler": etiketler, "olumlu_orani": oran, "toplam_yorum": toplam}  # Burada oyun bilgisini birleştirdik
    yorumlar = yorum_cek(kimlik, "positive") + yorum_cek(kimlik, "negative")  # Burada iki duyguyu ayrı çektik
    for y in yorumlar:  # Burada her yoruma bilgi ekledik
        y.update({"appid": kimlik, "oyun_adi": oyun["ad"], "kategori": kategori})  # Burada oyun adı ve tür
    return {"oyun": oyun, "yorumlar": yorumlar}  # Burada ikisini birlikte döndürdük


def kaydet(yol, veri):  # Burada dosyaya yazma fonksiyonu kurduk
    yol.write_text(json.dumps(veri, ensure_ascii=False, indent=1), encoding="utf-8")  # Burada Türkçe karakterli JSON yazdık


def main():  # Burada ana programı başlattık
    HAM.mkdir(parents=True, exist_ok=True)  # Burada kayıt klasörlerini oluşturduk
    oyunlar, yorumlar, hatalar = [], [], []  # Burada toplama listelerini açtık
    for kategori, kimlikler in OYUNLAR.items():  # Burada türleri sırayla gezdik
        for kimlik in kimlikler:  # Burada oyunları sırayla gezdik
            yol = HAM / f"{kimlik}.json"  # Burada oyunun dosya yolunu kurduk
            try:  # Burada tek oyun hatasını yakaladık
                if yol.exists():  # Burada daha önce indi mi
                    paket = json.loads(yol.read_text(encoding="utf-8"))  # Burada hazır kaydı tekrar okuduk
                else:  # Burada ilk kez indirilecek durum
                    paket = oyun_cek(kimlik, kategori)  # Burada oyunun verisini indirdik
                    kaydet(yol, paket)  # Burada hemen diske kaydettik
            except Exception as hata:  # Burada beklenmeyen hatayı yakaladık
                hatalar.append(kimlik)  # Burada sorunlu oyunu not aldık
                print(f"HATA {kimlik}: {hata}")  # Burada sorunu ekrana yazdık
                continue  # Burada sıradaki oyuna geçtik
            oyunlar.append(paket["oyun"])  # Burada oyun bilgisini listeye ekledik
            yorumlar.extend(paket["yorumlar"])  # Burada yorumları listeye ekledik
            olumsuz = sum(not y["olumlu"] for y in paket["yorumlar"])  # Burada olumsuz yorumları saydık
            print(f"{paket['oyun']['ad']} [{kategori}]: {len(paket['yorumlar'])} yorum, {olumsuz} olumsuz")  # Burada oyun özetini yazdık
    kaydet(KLASOR / "oyunlar.json", oyunlar)  # Burada tüm oyunları kaydettik
    kaydet(KLASOR / "yorumlar.json", yorumlar)  # Burada tüm yorumları kaydettik
    print(f"BİTTİ: {len(oyunlar)} oyun, {len(yorumlar)} yorum, hatalı: {hatalar}")  # Burada genel sonucu yazdırdık


if __name__ == "__main__":  # Burada doğrudan çalıştırılınca başlattık
    main()  # Burada ana programı çağırdık
