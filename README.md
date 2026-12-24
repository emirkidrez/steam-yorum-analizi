# Steam İnceleme ve Duygu Analiz Paneli

Steam mağazasındaki oyunlara ait oyuncu incelemelerini canlı olarak toplayan, istatistiksel olarak görselleştiren ve **Gemini 3.5 Flash Lite** modeliyle yorumlayan etkileşimli bir veri analizi uygulamasıdır. Amacı, bir oyunu satın almadan önce daha bilinçli karar verilmesine yardımcı olmaktır.

🔗 **Canlı sürüm:** [steam-data-analysis1.streamlit.app](https://steam-data-analysis1.streamlit.app/)

---

## 🆕 Güncel Sürümdeki Yenilikler

- **Sistem gereksinimi karşılaştırması:** “Bilgisayarım kaldırır mı?” özelliği eklendi.
- **Yenilenen arayüz:** Koyu lacivert tema; butonlar, açılır listeler, tablolar ve grafiklerde bütünlük sağlandı. Yükleme ekranı artık tüm ekranı kaplar.
- **Yorum araçları:** İncelemelerde arama, sıralama ve CSV olarak indirme imkânı eklendi.
- **Logo ve gezinme:** Sol üstteki logo, ana sayfaya dönüş bağlantısı olarak çalışır.

---

## ✨ Özellikler

### Oyun arama
Oyun adı veya AppID ile arama yapılır. Öneriler, kapak görseli ve AppID bilgisiyle Steam Store arama servisinden alınır; bu servise ulaşılamazsa Steam Community araması devreye girer.

### Analiz modları
- **Son İncelemeler (Doğal):** Güncel oyuncu yorumlarının doğal dağılımını yansıtır.
- **Dengeli (%50 / %50):** Eşit sayıda olumlu ve olumsuz yorum hedefleyerek, yüksek puanlı oyunlarda gözden kaçabilecek eleştirileri görünür kılar.
- **Acımasız (Sadece Olumsuz):** Yalnızca olumsuz incelemeleri (`review_type: 2`) toplar.

### İstatistik ve görselleştirme
- Olumlu/olumsuz dağılımı, inceleme dilleri ve ortalama oynama süresi
- Oynama süresi ile memnuniyet arasındaki **Pearson korelasyon katsayısı (r)**
- Dört süre dilimine (0–2, 2–10, 10–50, 50+ saat) göre grafik ve tablo
- Filtrelenebilir, aranabilir ve indirilebilir inceleme tablosu

### Yapay zekâ raporu
- **Doğal ve Dengeli modlar:** Oyuncu algısı, övülen ve eleştirilen yönler, hedef kitle ve benzer oyun önerileri
- **Acımasız mod:** Şikâyetler dört başlıkta toplanır: oynanış ve kontroller, grafik ve teknik sorunlar, hikâye ve içerik, fiyat/performans

### Bilgisayarım kaldırır mı?
Kullanıcı işlemci, ekran kartı, RAM, boş disk alanı ve işletim sistemi bilgisini girer. RAM ve disk alanı, Steam'de yayımlanan minimum gereksinimlerle doğrudan karşılaştırılır; işlemci ve ekran kartı Gemini tarafından değerlendirilir. Sonuç dört karardan biridir: **Rahat çalışır**, **Sınırda**, **Zorlanır** veya **Karar verilemiyor**.

> Bu değerlendirme bir tahmindir, performans garantisi vermez. Yapay zekâ modeli zaman zaman yoğun olabilir; böyle bir durumda işlemi kısa süre sonra yeniden deneyiniz.

---

## 🛠️ Kullanılan Teknolojiler

- **Arayüz ve dağıtım:** Python, Streamlit, Streamlit Community Cloud
- **Veri işleme ve görselleştirme:** Pandas, Altair
- **Veri kaynakları:** Steam inceleme, mağaza arama ve oyun detay servisleri
- **Yapay zekâ:** Google GenAI SDK (`gemini-3.5-flash-lite`)

---

## 📁 Proje Yapısı

```text
steam-yorum-analizi/
├── app.py              # Web arayüzü, veri çekimi, analiz ve yapay zekâ özellikleri
├── scraper.py          # Steam inceleme verisi toplama modülü
├── analiz.py           # Keşifçi veri analizi ve görselleştirme betiği
├── data/               # Örnek veri ve grafikler
├── logo.png            # Uygulama logosu
├── baslat.bat          # Başlatma dosyası (Windows)
├── requirements.txt    # Bağımlılıklar
└── .streamlit/
    └── config.toml     # Tema yapılandırması
```

---

## 🚀 Yerel Ortamda Çalıştırma

1. Depoyu klonlayın:
   ```bash
   git clone https://github.com/emirkidrez/steam-yorum-analizi.git
   cd steam-yorum-analizi
   ```
2. Gerekli kütüphaneleri yükleyin:
   ```bash
   pip install -r requirements.txt
   ```
3. `.streamlit/secrets.toml` dosyasını oluşturup Gemini API anahtarınızı ekleyin:
   ```toml
   GEMINI_API_KEY = "API_ANAHTARINIZ"
   ```
4. Uygulamayı başlatın:
   ```bash
   streamlit run app.py
   ```
