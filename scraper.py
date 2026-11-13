import requests  # İnternetten veri çekmek için gereken requests kütüphanesini ekledik.
import json  # Parametreleri JSON formatına çevirmek için json kütüphanesini ekledik.
import time  # Steam'i yormamak için istekler arasında beklemek üzere time kütüphanesini ekledik.
import os  # Klasör işlemleri için işletim sistemi modülünü ekledik.

# 1. BÖLÜM: FARKLI KATEGORİLERDEN OYUN LİSTESİ (Hocanın İstediği Çeşitlilik)
# Hangi oyunlardan veri çekeceğimizi ve türlerini bir sözlükte (dictionary) tanımladık.
oyunlar_listesi = {
    "254700": {"ad": "Resident Evil 4 (2014)", "kategori": "Aksiyon/Korku"},
    "413150": {"ad": "Stardew Valley", "kategori": "Simülasyon/Çiftçilik"},
    "730": {"ad": "Counter-Strike 2", "kategori": "FPS/Rekabetçi"},
    "292030": {"ad": "The Witcher 3", "kategori": "RYO/Açık Dünya"}
}

# Fonksiyonumuzu artık sadece ID değil; oyun adı ve kategori de alacak şekilde güncelledik.
def get_steam_reviews(app_id, oyun_adi, kategori, max_reviews=200):  
    url = "https://api.steampowered.com/IUserReviewsService/GetAppReviews/v1/"  # Steam'in yeni resmi API adresini koruduk.
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0'}  # Tarayıcı taklidi yapmaya devam.
    tum_incelemeler = []  # Bu oyun için çektiğimiz incelemeleri biriktireceğimiz boş listeyi oluşturduk.
    cursor = "*"  # İlk sayfa için başlangıç imlecini "*" olarak ayarladık.

    while len(tum_incelemeler) < max_reviews:  # İstediğimiz sayıya ulaşana kadar sayfa sayfa çekiyoruz.
        girdi = {  # Yeni API parametreleri input_json içinde gönderildiği için sözlüğümüzü hazırladık.
            "appid": app_id,  
            "filter": 1,  # 1 = en yeni incelemeler.
            "languages": ["all"],  
            "num_per_page": 100,  
            "cursor": cursor,  
        }

        # İsteği parametrelerle gönderdik, 15 saniye sınırını koruduk.
        response = requests.get(url, params={"input_json": json.dumps(girdi)}, headers=headers, timeout=15)  

        if response.status_code != 200:  # Cevap başarılı değilse hata durumunu kontrol ettik.
            print(f"{oyun_adi} için API bağlantı hatası! Kod: {response.status_code}")  
            break  

        try:  # Gelen JSON'u güvenli şekilde açmayı denedik.
            sayfa = response.json()["response"]  
        except (ValueError, KeyError):  
            print(f"{oyun_adi} için Steam beklenen JSON yapısını göndermedi.")  
            break  

        incelemeler = sayfa.get("reviews", [])  # Bu sayfadaki inceleme listesini aldık.
        if not incelemeler:  # Liste boşsa çekecek bir şey kalmamıştır, döngüyü kır.
            break  

        for rv in incelemeler:  # Sayfadaki her incelemeyi tek tek dolaştık.
            tum_incelemeler.append({  
                "id": rv["recommendationid"],  
                "oyun_adi": oyun_adi,  # YENİ EKLENDİ: Hangi oyun olduğunu veriye işledik.
                "kategori": kategori,  # YENİ EKLENDİ: Oyunun türünü veriye işledik.
                "dil": rv["language"],  
                "metin": rv["review"],  
                "olumlu": rv["voted_up"],  
                "oy": rv["votes_up"],  
                "oynama_dk": rv["author"]["playtime_at_review"],  
                "tarih": rv["timestamp_created"],  
            })

        yeni_cursor = sayfa.get("cursor")  # Steam'in bir sonraki sayfa için verdiği imleci aldık.
        if not yeni_cursor or yeni_cursor == cursor:  # İmleç bittiyse sayfalar bitmiş demektir.
            break  
        cursor = yeni_cursor  # Bir sonraki turda kaldığımız yerden devam etmek için güncelledik.
        print(f"{oyun_adi} -> {len(tum_incelemeler)} inceleme çekildi...")  # İlerlemeyi ekrana yazdırdık.
        time.sleep(1)  # Ban yememek için her sayfadan sonra 1 saniye mola verdik.

    return tum_incelemeler[:max_reviews]  # İstediğimiz sayıdan fazlasını kesip listeyi döndürdük.


# --- ANA PROGRAM BAŞLANGICI ---
genisletilmis_veri = []  # 4 oyundan gelen tüm verileri birleştireceğimiz ana sepeti oluşturduk.

print("Çoklu Kategori Veri Çekme İşlemi Başlıyor...\n" + "-"*50)

# Yukarıda tanımladığımız oyunlar listesindeki her bir oyunu tek tek dolaşıyoruz.
for app_id, bilgiler in oyunlar_listesi.items():
    print(f"\nSıradaki Oyun: {bilgiler['ad']} ({bilgiler['kategori']})")
    
    # Kendi yazdığımız fonksiyonu çalıştırıp o sıradaki oyunun verilerini çektik.
    oyun_verisi = get_steam_reviews(app_id, bilgiler["ad"], bilgiler["kategori"])
    
    # Çekilen bu veriyi ana sepetimizin içine kattık (extend metodu listeleri birbirine katar).
    genisletilmis_veri.extend(oyun_verisi)

if genisletilmis_veri: # Eğer sepetimizde veri varsa kaydetme aşamasına geçiyoruz.
    os.makedirs("data", exist_ok=True)  # Klasör yoksa oluşturduk.
    
    # YENİ DOSYA ADI: Eskisiyle karışmasın diye adını "steam_reviews_genis.json" yaptık.
    dosya_yolu = "data/steam_reviews_genis.json"
    
    # Veriyi Türkçe karakterleri bozmadan JSON olarak kalıcı şekilde kaydettik.
    with open(dosya_yolu, "w", encoding="utf-8") as dosya:
        json.dump(genisletilmis_veri, dosya, ensure_ascii=False, indent=4)
        
    print("\n" + "-"*50)
    print(f"Görev Başarılı! 4 farklı kategoriden toplam {len(genisletilmis_veri)} inceleme '{dosya_yolu}' dosyasına kaydedildi.")