import re  # Burada metin değiştirme aracını ekledik
import streamlit as st  # Burada arayüz kütüphanesini ekledik

# Burada her satır: Türkçe|İngilizce sözlüğü (metnin içine yorum yazılamaz)
SOZLUK = r"""Steam İnceleme Analizi|Steam Review Analysis
Araştırma Raporu|Research Report
Nasıl çalışır?|How it works
Gemini API Anahtarı Giriniz|Enter your Gemini API key
Oyuncu yorumlarının arkasındaki gerçeği görün.|See the truth behind player reviews.
Steam mağazasındaki herhangi bir oyunu arayın; oynanış süresi ile memnuniyet korelasyonunu ölçün, yalnızca olumsuz eleştirileri ayrıştırın ve net bir rapor alın.|Search any game on Steam, measure how playtime relates to satisfaction, isolate negative feedback and get a clear report.
Oyun Adı veya AppID|Game name or AppID
Stardew Valley, Witcher 3 veya 254700...|Stardew Valley, Witcher 3 or 254700...
Örneklem|Sample
Veri Miktarı|Sample size
Analiz Modu|Analysis mode
İnceleme|Reviews
Son İncelemeler (Doğal)|Recent reviews (natural)
Dengeli (%50 Olumlu / %50 Olumsuz)|Balanced (50% / 50%)
Dengeli (%50 / %50)|Balanced (50 / 50)
Acımasız (Sadece Olumsuz)|Brutal (negative only)
Analiz Et|Analyze
Eşleşen Steam Oyunları|Matching Steam games
Ücretsiz|Free
Steam Mağazası|Steam Store
Aramada oyun çıkmazsa AppID nasıl bulunur?|Game not listed? How to find its AppID
Hızlı Başlangıç Vitrini|Quick start
Tek tıkla analiz başlatabileceğiniz seçili oyunlar|Selected games you can analyze in one click
İncelemeleri Analiz Et|Analyze reviews
İncele|Analyze
Aksiyon / Korku|Action / Horror
FPS / Rekabetçi|FPS / Competitive
RYO / Açık Dünya|RPG / Open World
Aksiyon|Action
Macera|Adventure
Oynaması Ücretsiz|Free to Play
Bağımsız Yapımcı|Indie
Simülasyon|Simulation
Strateji|Strategy
RYO|RPG
analiz ediliyor...|is being analyzed...
Yalnızca olumsuz eleştiriler toplanıyor ve kategori bazlı şikayet analizi hazırlanıyor...|Collecting negative reviews and building a complaint analysis...
Steam verileri çekiliyor, oynanış süresi korelasyonu hesaplanıyor ve Gemini 3.5 Flash Lite yorumları değerlendiriyor...|Fetching Steam data, computing the playtime correlation and letting Gemini 3.5 Flash Lite read the reviews...
← Yeni Arama / Vitrin|← New search
Geçersiz format veya veri bulunamadı. Lütfen yeni bir arama yapın.|No data found. Please start a new search.
Bu AppID için inceleme verisi bulunamadı. Numarayı kontrol edip tekrar deneyiniz.|No reviews found for this AppID. Check the number and try again.
Geliştirici:|Developer:
Tür:|Genre:
Belirtilmemiş|Not specified
Steam Mağazasında Aç|Open in Steam Store
Bilgisayarım kaldırır mı?|Can my PC run it?
İncelenen Örneklem|Reviews analyzed
Örneklem Olumlu Oranı|Positive share
Olumsuz Değerlendirme|Negative reviews
Ort. Oynama Süresi|Avg. playtime
Yorum|Reviews
Saat|Hours
Değerlendirme Dağılımı|Rating distribution
İnceleme Dili Dağılımı (İlk 5)|Review languages (top 5)
Oynanış Süresine Göre Memnuniyet Analizi (Korelasyon)|Satisfaction by playtime (correlation)
Pearson Korelasyon Katsayısı|Pearson correlation coefficient
Acımasız (Sadece Olumsuz) mod aktif — tüm örneklem eleştirilerden oluştuğu için aşağıdaki tablo eleştiri yapan oyuncuların oynanış süresi dağılımını gösterir.|Brutal mode: all reviews are negative, so the table shows the playtime of critical players.
Çok zayıf / nötr ilişki — oynama süresi arttıkça memnuniyet oranında belirgin bir değişim görülmüyor.|Very weak link: satisfaction barely changes with playtime.
Pozitif ilişki — oyunu daha uzun süre oynayan oyuncuların memnuniyet oranı daha yüksek.|Positive link: longer-playing players are more satisfied.
Negatif ilişki — oynama süresi uzadıkça olumsuz eleştiri oranı artış gösteriyor.|Negative link: criticism rises with playtime.
0-2 Saat (İlk İzlenim)|0-2 h (first look)
2-10 Saat (Erken Aşama)|2-10 h (early)
10-50 Saat (Orta Düzey)|10-50 h (mid)
50+ Saat (Kemik Kitle)|50+ h (core)
Süre Dilimi|Playtime band
Olumlu (%)|Positive (%)
Bağlamsal AI İnceleme Analizi için API anahtarınızı Secrets ayarlarına ekleyiniz.|Add your API key to Secrets to enable the AI analysis.
Yapay zeka analizi işlenirken beklenmeyen bir format oluştu. Lütfen tekrar deneyiniz.|The AI answer had an unexpected format. Please try again.
Yapay zeka yanıt formatı beklenenden farklı döndü. Lütfen tekrar deneyin.|The AI answer had an unexpected format. Please try again.
Yapay zeka sunucusu şu an geçici olarak yoğun (503). Lütfen birkaç saniye sonra tekrar deneyin.|The AI server is busy (503). Please retry in a few seconds.
Yapay zeka analizi sırasında hata oluştu:|AI analysis error:
AI Acımasız Eleştiri Analizi (Kategori Bazlı Şikayetler)|AI brutal critique (complaints by category)
Oynanış ve Kontroller Eleştirileri|Gameplay and controls
Grafik, Atmosfer ve Teknik Sorunlar|Graphics, atmosphere and technical issues
Hikaye, İçerik ve Tekrar Hissi|Story, content and repetition
Fiyat / Performans ve Genel Şikayet Özeti|Value for money and overall complaints
AI Bağlamsal İnceleme Analizi|AI review analysis
Genel Değerlendirme ve Oyuncu Algısı|Overall view and player perception
Öne Çıkan ve En Çok Övülen Yönler|Most praised aspects
Eleştiri Alan Noktalar ve Eksikler|Criticisms and shortcomings
Hedef Kitle Profili ve Benzer Oyun Önerileri|Audience and similar games
İnceleme Kayıtları|Review records
Tümü|All
Olumlu Yorumlar|Positive reviews
Olumsuz Yorumlar|Negative reviews
Yorumlarda ara|Search reviews
Varsayılan sıra|Default order
En faydalı|Most helpful
En uzun oynama|Longest playtime
Gösterilen kayıt sayısı:|Records shown:
CSV olarak indir|Download CSV
Dil|Language
Yorum Metni|Review text
Olumlu mu?|Positive?
Faydalı Oyu|Helpful votes
Oynama Süresi (Saat)|Playtime (hours)
Olumlu|Positive
Olumsuz|Negative
Ctrl + Shift + Esc → Performans bölümünde CPU ve GPU adlarını görebilirsiniz. Listede yoksa adını yazıp Enter'a basın.|Press Ctrl + Shift + Esc and open Performance to see your CPU and GPU. Not listed? Type the name and press Enter.
İşlemci|Processor
Ekran kartı|Graphics card
Boş disk alanı (GB)|Free disk space (GB)
İşletim sistemi|Operating system
Yazarak arayın, örn. 11400H|Type to search, e.g. 11400H
Yazarak arayın, örn. 1650|Type to search, e.g. 1650
Kontrol et|Check
İşlemci ve ekran kartını yazın.|Enter your processor and graphics card.
Karşılaştırılıyor...|Comparing...
Karar verilemiyor: Steam'den bu oyunun gereksinimleri alınamadı.|No verdict: Steam requirements could not be loaded.
Karar verilemiyor|No verdict
Rahat çalışır|Runs comfortably
Sınırda|Borderline
Zorlanır|Will struggle
Boş disk|Free disk
belirtilmemiş|not specified
en az|at least
GB, sizde|GB, you have
yeterli|enough
yetersiz|not enough
Darboğaz:|Bottleneck:
Yapay zeka yorumu alınamadı:|AI comment unavailable:
API anahtarı veya geçerli yanıt yok|no API key or valid answer
Bu bir tahmindir, performans garantisi değildir.|This is an estimate, not a performance guarantee.
Steam'deki gereksinimler|Requirements on Steam
← Ana sayfa|← Home
50 oyun, 5 tür, İngilizce yorumlar. Olumlu ve olumsuz yorumlar dengeli toplandı; bu oran Steam'deki gerçek dağılımı yansıtmaz.|50 games, 5 genres, English reviews. Positive and negative reviews were balanced on purpose, so the split is not Steam's real one.
1 · Duygu tahmini|1 · Sentiment prediction
2 · Türlere göre odaklar|2 · Focus by genre
3 · Etiketler ve puan|3 · Tags and score
Yorum duygusu ne doğrulukla tahmin edilebilir, kararlar nasıl açıklanır?|How accurately can review sentiment be predicted, and how are decisions explained?
DistilBERT doğruluk|DistilBERT accuracy
TF-IDF kıyas modeli|TF-IDF baseline
İnce ayarlı DistilBERT, eğitimde hiç görmediği|Fine-tuned DistilBERT, evaluated on unseen data:
oyunun|games,
yorumunda test edildi ve basit modeli geçti.|reviews; it beat the baseline.
Gerçek|Actual
Olumsuz tahmin|Predicted negative
Olumlu tahmin|Predicted positive
SHAP: karara etki eden kelimeler|SHAP: words driving the decision
Etki|Impact
Mavi kelimeler kararı olumluya, kırmızılar olumsuza çeker. SHAP yalnızca 100 test yorumunda, en az 3 kez geçen kelimelerle hesaplandı; bazı kelimeler az örneğe dayanır. “paradox” gibi yayıncı adları, modelin bağlamdaki tartışmaları da öğrendiğini gösteriyor.|Blue words push toward positive, red toward negative. SHAP used only 100 test reviews and words seen at least 3 times, so some rest on few examples. Publisher names such as “paradox” show the model also learned ongoing controversies.
Oyuncuların şikayet ve beğeni odakları türlere göre nasıl şekilleniyor?|How do praise and complaint themes differ by genre?
Beğeni odakları|Praise themes
Şikayet odakları|Complaint themes
Tür|Genre
Hikaye, aksiyon, hayatta kalma atmosferi|Story, action, survival atmosphere
Kontroller, grafik, tekrar eden oynanış, remake kıyası|Controls, graphics, repetitive gameplay, remake comparisons
Topluluk, taktiksel çatışma, arkadaşlarla oynama|Community, tactical combat, playing with friends
Hileciler, sunucu ve eşleştirme, güncelleme hataları|Cheaters, servers and matchmaking, update bugs
Hikaye, karakterler, açık dünya, müzik|Story, characters, open world, music
Hatalar, çökmeler, dövüş sistemi, mod uyumu|Bugs, crashes, combat, mod compatibility
Rahatlatıcı yapı, karakterler, inşa|Relaxing feel, characters, building
Kayıt kaybı, çökmeler, para ve DLC, yavaşlık|Lost saves, crashes, price and DLC, slow pace
Strateji derinliği, uzun oynanabilirlik|Strategic depth, longevity
DLC fiyatı, hatalar, yayıncının yapay zeka politikası|DLC price, bugs, publisher's AI policy
Yöntem: TF-IDF ve K-Means. Kümeler zayıf ayrışıyor (siluet 0,01–0,05); bunlar kesin gruplar değil, eğilimlerdir. Strateji şikayetleri Paradox oyunlarındaki güncel yapay zeka tartışmasından etkilenmiştir.|Method: TF-IDF and K-Means. Clusters overlap heavily (silhouette 0.01–0.05), so read them as tendencies. Strategy complaints are affected by a current AI controversy around Paradox games.
Aksiyon/Korku|Action/Horror
FPS/Rekabetçi|FPS/Competitive
RYO/Açık Dünya|RPG/Open World
Simülasyon/Çiftçilik|Simulation/Farming
Beğeni|Praise
Şikayet|Complaints
kümeleri|clusters
Pay (%)|Share (%)
Öne çıkan kelimeler|Top words
Etiket birliktelikleri kullanıcı puanlarıyla nasıl ilişkili?|How do tag combinations relate to user scores?
oyunda rekabetçi ve takım odaklı etiketler daha düşük, tek oyunculu etiketler daha yüksek puanla birlikte görülüyor.|games: competitive and team tags go with lower scores, single-player tags with higher ones.
Ortanca olumlu oran|Median positive share
En güçlü birliktelik kuralları|Strongest association rules
Etiket ve puan ilişkisi|Tags and score
Eğer|If
İse|Then
Oyun|Games
Güven|Confidence
Ort. puan (%)|Avg. score (%)
Etiket varken (%)|With tag (%)
Yokken (%)|Without (%)
Etiket|Tag
etiket test edildi; Bonferroni sınırını|tags tested; Bonferroni threshold
yalnızca War geçti. Diğer farklar eğilimdir. Oyunlar elle seçildi ve ilişki sebep göstermez.|only War passed it. Other gaps are tendencies. Games were hand-picked and correlation is not causation.
Sıralama|Sort
Sonuç dosyası bulunamadı:|Result file not found:"""
SOZ = dict(s.split("|", 1) for s in SOZLUK.split("\n"))  # Burada satırları sözlüğe çevirdik
DESEN = re.compile(r"(?<!\w)(?:" + "|".join(re.escape(k) for k in sorted(SOZ, key=len, reverse=True)) + r")(?!\w)")  # Burada uzun ifadeleri önce aradık
BLOK = {  # Burada uzun bilgi metinlerini ayırdık
    "**Bu site ne yapar?**": "**What does this site do?**\n\nPick a Steam game and recent player reviews are fetched and summarized.\n\n* **Overview:** rating split, review languages and average playtime.\n* **Playtime:** how it relates to satisfaction.\n* **Reviews:** read, search, sort and download.\n* **AI report:** Gemini 3.5 Flash Lite summarizes praise and criticism.\n\nThe model can be busy; if no report appears, retry shortly.",  # Burada site tanıtımı İngilizcesi
    "**Analiz Modu Nedir?**": "**Analysis modes**\n\n* **Recent (natural):** the current real mix of reviews.\n* **Balanced:** equal positive and negative reviews.\n* **Brutal:** negative reviews only, grouped by complaint.",  # Burada mod açıklaması İngilizcesi
    "**Mağaza Bağlantısından:**": "* **From the store link:** the number after `/app/` is the AppID.\n* **From a database:** search the name on [SteamDB](https://steamdb.info/).",  # Burada AppID yardımı İngilizcesi
}  # Burada blokları kapattık


def kod():  # Burada seçili dili öğrendik
    return "en" if st.query_params.get("dil") == "en" else "tr"  # Burada adresten dili okuduk


def cevir(metin):  # Burada tek metni çevirdik
    if kod() == "tr" or not isinstance(metin, str) or "<style>" in metin:  # Burada çeviri gerekmiyor mu
        return metin  # Burada metni aynen döndürdük
    for bas, ingilizce in BLOK.items():  # Burada uzun blokları gezdik
        if bas in metin:  # Burada bu blok mu
            return ingilizce  # Burada İngilizce bloğu döndürdük
    return DESEN.sub(lambda m: SOZ[m[0]], metin)  # Burada ifadeleri İngilizce yaptık


def tablo(veri):  # Burada tablo başlık ve değerleri
    veri = veri.copy()  # Burada asıl veriyi koruduk
    for sutun in veri.columns:  # Burada sütunları tek gezdik
        if sutun != "Yorum Metni" and veri[sutun].dtype.kind not in "biuf":  # Burada yorum metnine dokunmadık
            veri[sutun] = veri[sutun].astype(object).map(cevir)  # Burada hücreleri çevirdik
    return veri.rename(columns=cevir)  # Burada sütun adlarını çevirdik


def seri(veri):  # Burada grafik verisini çevirdik
    return veri.rename(index=lambda x: cevir(str(x))).rename(cevir(str(veri.name)))  # Burada etiket ve adı çevirdik


def steam_dili():  # Burada Steam istek dili
    return "english" if kod() == "en" else "turkish"  # Burada dile göre seçtik


def yz_eki():  # Burada yapay zekaya dil notu
    return "" if kod() == "tr" else '\nIMPORTANT: write all JSON text values in English. Keep JSON keys unchanged and keep the "karar" value exactly as one of the given Turkish options.'  # Burada İngilizce yanıt istedik


def degisti():  # Burada dil değişince çalıştık
    st.query_params["dil"] = st.session_state.dil_sec  # Burada dili adrese yazdık
    if st.session_state.get("sayfa_modu") == "analiz":  # Burada sonuç ekranında mıyız
        st.session_state.sayfa_modu = "yukleniyor"  # Burada raporu yeni dilde ürettik


def secici():  # Burada dünya butonunu çizdik
    with st.container(key="dil"), st.popover("🌐"):  # Burada küçük açılır kutu
        st.radio("Language", ["tr", "en"], index=["tr", "en"].index(kod()), format_func={"tr": "Türkçe", "en": "English"}.get, key="dil_sec", on_change=degisti, label_visibility="collapsed")  # Burada dil seçtirdik


def sarmala(eski):  # Burada Streamlit komutunu sardık
    def yeni(self, *a, **k):  # Burada yeni komutu tanımladık
        a = [[cevir(i) for i in x] if isinstance(x, list) and eski.__name__ == "tabs" else cevir(x) for x in a]  # Burada yazıları çevirdik
        k = {ad: cevir(d) if ad in ("label", "body", "placeholder", "help") else d for ad, d in k.items()}  # Burada isimli yazıları çevirdik
        if eski.__name__ in ("selectbox", "radio") and kod() == "en" and k.get("key") != "dil_sec":  # Burada seçenek listesi mi
            secenek = k.get("options", a[1] if len(a) > 1 else [])  # Burada seçenekleri aldık
            if "format_func" in k or any(cevir(s) != s for s in secenek):  # Burada çeviri gerekiyor mu
                k["format_func"] = lambda x, f=k.get("format_func", str): DESEN.sub(lambda m: SOZ[m[0]], f(x))  # Burada görünen adı çevirdik
        return eski(self, *a, **k)  # Burada asıl komutu çağırdık
    return yeni  # Burada sarılmış komutu döndürdük


def kur():  # Burada çeviriyi bir kez kurduk
    if getattr(st, "_dil_kuruldu", False):  # Burada daha önce kuruldu mu
        return  # Burada tekrar kurmadık
    sinif = type(st._main)  # Burada Streamlit çizim sınıfı
    for ad in "markdown button metric caption info warning error success write selectbox radio text_input number_input expander popover download_button tabs".split():  # Burada yazı gösteren komutlar
        setattr(sinif, ad, sarmala(getattr(sinif, ad)))  # Burada komutu sarıp değiştirdik
        setattr(st, ad, getattr(st._main, ad))  # Burada st kısayolunu yeniledik
    eski_spinner = st.spinner  # Burada bekleme komutunu sakladık
    st.spinner = lambda text="", *a, **k: eski_spinner(cevir(text), *a, **k)  # Burada bekleme yazısını çevirdik
    st._dil_kuruldu = True  # Burada kurulduğunu işaretledik
