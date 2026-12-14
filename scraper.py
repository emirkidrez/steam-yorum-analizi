import requests  # İnternetten veri çekmek için gereken requests kütüphanesini ekledik.
import json  # Parametreleri JSON formatına çevirmek için json kütüphanesini ekledik.
import time  # Steam'i yormamak için istekler arasında beklemek üzere time kütüphanesini ekledik.
import os  # Klasör işlemleri için işletim sistemi modülünü ekledik.

# 1. BÖLÜM: FARKLI KATEGORİLERDEN OYUN LİSTESİ (5 Kategoriye Çıkardık)
# Hangi oyunlardan veri çekeceğimizi, isimlerini ve strateji dahil türlerini bir sözlükte tanımladık.
oyunlar_listesi = {
    "254700": {"ad": "Resident Evil 4 (2014)", "kategori": "Aksiyon/Korku"},
    "413150": {"ad": "Stardew Valley", "kategori": "Simülasyon/Çiftçilik"},
    "730": {"ad": "Counter-Strike 2", "kategori": "FPS/Rekabetçi"},
    "292030": {"ad": "The Witcher 3", "kategori": "RYO/Açık Dünya"},
    "603850": {"ad": "Age of History II", "kategori": "Strateji"}  # YENİ EKLENDİ: Farklı kategorilerden oyunlar
}

# Fonksiyonumuzu oyun ID'si, adı ve kategorisini alacak şekilde ayarladık.
def get_steam_reviews(app_id, oyun_adi, kategori, max_reviews=200):  
    url = "https://api.steampowered.com/IUserReviewsService/GetAppReviews/v1/"  # Steam'in resmi API adresi.
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0'}  # Tarayıcı taklidi yapıyoruz.
    tum_incelemeler = []  # Bu oyun için çekilen yorumların birikeceği boş liste.
    cursor = "*"  # İlk sayfa için başlangıç imleci.

    while len(tum_incelemeler) < max_reviews:  # Belirlenen sayıya (200) ulaşana kadar döngü döner.
        girdi = {  
            "appid": app_id,  
            "filter": 1,  # 1 = en yeni incelemeler.
            "languages": ["all"],  
            "num_per_page": 100,  
            "cursor": cursor,  
        }

        # İsteği parametrelerle gönderip 15 saniye zaman aşımı koyuyoruz.
        response = requests.get(url, params={"input_json": json.dumps(girdi)}, headers=headers, timeout=15)  

        if response.status_code != 200:  # Bağlantı başarısızsa hata mesajı yazdırıp döneceğiz.
            print(f"{oyun_adi} için API bağlantı hatası! Kod: {response.status_code}")  
            break  

        try:  # Gelen veriyi güvenli şekilde JSON formatına çeviriyoruz.
            sayfa = response.json()["response"]  
        except (ValueError, KeyError):  
            print(f"{oyun_adi} için Steam beklenen JSON yapısını göndermedi.")  
            break  

        incelemeler = sayfa.get("reviews", [])  # Sayfadaki yorum listesini alıyoruz.
        if not incelemeler:  # Liste boşsa döngüyü kırıyoruz.
            break  

        for rv in incelemeler:  # Gelen her yorumu tek tek ayıklıyoruz.
            tum_incelemeler.append({  
                "id": rv["recommendationid"],  
                "oyun_adi": oyun_adi,  # Hangi oyuna ait olduğunu işliyoruz.
                "kategori": kategori,  # Oyunun türünü işliyoruz.
                "dil": rv["language"],  
                "metin": rv["review"],  
                "olumlu": rv["voted_up"],  
                "oy": rv["votes_up"],  
                "oynama_dk": rv["author"]["playtime_at_review"],  
                "tarih": rv["timestamp_created"],  
            })

        yeni_cursor = sayfa.get("cursor")  # Bir sonraki sayfa imlecini alıyoruz.
        if not yeni_cursor or yeni_cursor == cursor:  # İmleç bittiyse döngüyü sonlandırıyoruz.
            break  
        cursor = yeni_cursor  
        print(f"{oyun_adi} -> {len(tum_incelemeler)} inceleme çekildi...")  
        time.sleep(1)  # Steam sunucusunu yormamak için 1 saniye bekliyoruz.

    return tum_incelemeler[:max_reviews]  


# --- ANA PROGRAM BAŞLANGICI ---
genisletilmis_veri = []  # 5 oyundan gelecek tüm verileri toplayacağımız ana sepet.

print("5 Farklı Kategoriden Veri Çekme İşlemi Başlıyor...\n" + "-"*50)

# Sözlükteki her bir oyunu döngüye sokup sırayla verilerini çekiyoruz.
for app_id, bilgiler in oyunlar_listesi.items():
    print(f"\nSıradaki Oyun: {bilgiler['ad']} ({bilgiler['kategori']})")
    
    oyun_verisi = get_steam_reviews(app_id, bilgiler["ad"], bilgiler["kategori"])
    genisletilmis_veri.extend(oyun_verisi)

if genisletilmis_veri: 
    os.makedirs("data", exist_ok=True)  # Klasör yoksa oluşturuyoruz.
    
    dosya_yolu = "data/steam_reviews_genis.json"
    
    # Tüm verileri Türkçe karakter sorunsuz şekilde JSON dosyasına kaydediyoruz.
    with open(dosya_yolu, "w", encoding="utf-8") as dosya:
        json.dump(genisletilmis_veri, dosya, ensure_ascii=False, indent=4)
        
    print("\n" + "-"*50) # 50 tane - yazacak (okunabilirliği kolaylaştırması için)
    print(f"Görev Başarılı! 5 farklı kategoriden toplam {len(genisletilmis_veri)} inceleme '{dosya_yolu}' dosyasına kaydedildi.")
    # VERİ ÇEKME KODU (5 FARKLI KATEGORİDEN OYUNLARIN VERİLERİNİ ÇEKER)