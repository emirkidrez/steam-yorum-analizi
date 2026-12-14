# Steam İnceleme ve Duygu Analiz Paneli

Steam mağazasındaki oyunlara ait gerçek oyuncu incelemelerini canlı olarak çeken, istatistiksel olarak görselleştiren ve **Gemini 3.5 Flash Lite** yapay zeka modeli ile bağlamsal analizini çıkaran etkileşimli veri analizi ve yapay zeka uygulamasıdır.

🔗 **Uygulamanın canlı sürümü:** [steam-data-analysis1.streamlit.app](https://steam-data-analysis1.streamlit.app/)

---

## ✨ Öne Çıkan Özellikler

- **Canlı Steam Katalog Araması:** Oyun adı yazılırken Steam Store Search API (ve kısıtlı ağlar için Steam Community SearchApps yedek servisi) üzerinden anlık kapak görselli ve AppID bilgili otomatik öneriler sunar.
- **Esnek Örneklem Modları:**
  - *Son İncelemeler (Doğal):* Oyunun mağazadaki güncel ve filtrelenmemiş gerçek memnuniyet oranını yansıtır.
  - *Dengeli (%50 Olumlu / %50 Olumsuz):* Yüksek puanlı oyunlarda bile gizli kalmış teknik sorunları ve eleştirileri yakalamak için eşit dağılımlı veri toplar.
  - *Acımasız (Sadece Olumsuz):* Doğrudan olumsuz incelemeleri (`review_type: 2`) çekerek oyuncuların en çok hangi yönlerden şikayetçi olduğunu derinlemesine inceler.
- **Oynanış Süresine Göre Memnuniyet Korelasyonu:** Oyuncuların toplam oynama süresi ile olumlu/olumsuz değerlendirmeleri arasındaki **Pearson Korelasyon Katsayısını ($r$)** hesaplar; incelemeleri 4 farklı saat dilimine (*0–2 Saat*, *2–10 Saat*, *10–50 Saat*, *50+ Saat*) bölerek memnuniyet değişimini grafik ve tablo halinde sunar.
- **Moda Duyarlı Yapay Zeka Bağlamsal Analizi:**
  - *Doğal / Dengeli Modda:* Oyunun genel algısını, en çok övülen mekaniklerini, eleştirilen yönlerini ve benzer oyun önerilerini yapılandırılmış JSON çıktısıyla özetler.
  - *Acımasız Modda:* Olumsuz yorumları **Oynanış ve Kontroller**, **Grafik ve Teknik Sorunlar**, **Hikaye ve İçerik** ile **Fiyat / Performans** olmak üzere 4 ana şikayet kategorisine ayırarak raporlar.
- **Keşifçi Veri Analizi (EDA) ve Görselleştirme:** Olumlu/olumsuz dağılım grafikleri, inceleme dili kırılımları, ortalama oynama süresi metrikleri ve filtrelenebilir inceleme tablosu sunar.

---

## 🛠️ Kullanılan Teknolojiler

- **Arayüz & Dağıtım:** Python, Streamlit, Streamlit Community Cloud
- **Veri İşleme & Görselleştirme:** Pandas, Steam Web API (`GetAppReviews`, `storesearch`, `appdetails`, `SearchApps`)
- **Yapay Zeka (LLM):** Google GenAI SDK (`gemini-3.5-flash-lite`)

---

## 📁 Proje Yapısı

```text
steam-yorum-analizi/
├── app.py              # Ana Streamlit web arayüzü, canlı veri çekimi, korelasyon ve AI analiz paneli
├── scraper.py          # Steam inceleme verisi toplama modülü
├── analiz.py           # Keşifçi veri analizi ve görselleştirme betiği
├── requirements.txt    # Bulut ve yerel ortam bağımlılıkları
└── .streamlit/
    └── config.toml     # Karanlık tema yapılandırması
```
## 🚀 Yerel Ortamda Çalıştırma

1. Depoyu bilgisayarınıza klonlayın:
   ```bash
   git clone [https://github.com/emirkidrez/steam-yorum-analizi.git](https://github.com/emirkidrez/steam-yorum-analizi.git)
   cd steam-yorum-analizi
   ```
2. Gerekli kütüphaneleri yükleyin:
   ```bash
   pip install -r requirements.txt
   ```
3. Proje ana dizininde `.streamlit/secrets.toml` dosyası oluşturup Gemini API anahtarınızı ekleyin:
   ```toml
   GEMINI_API_KEY = "API_ANAHTARINIZ"
   ```
4. Uygulamayı başlatın:
   ```bash
   streamlit run app.py
   ```
