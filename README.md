# Steam Review Analysis · Steam İnceleme Analizi
 
**[Live demo / Canlı sürüm](https://steam-data-analysis1.streamlit.app/)** · [English](#english) · [Türkçe](#türkçe)
 
---
 
## English
 
A web app that collects Steam player reviews live, visualizes them and summarizes them with **Gemini 3.5 Flash Lite**, to help players decide before they buy. It also includes a research report built on 9,915 reviews from 50 games.
 
### Features
 
- **Live search:** suggestions update as you type, in a scrollable list.
- **Three sampling modes:** recent (natural mix), balanced (50/50) and negative only.
- **Statistics:** rating split, review languages, playtime bands and the Pearson correlation between playtime and satisfaction.
- **AI report:** praised and criticized aspects, or complaints grouped by category in negative-only mode.
- **Can my PC run it?** RAM and disk are checked in code against Steam's requirements; CPU and GPU are assessed by the AI. The result is an estimate, not a guarantee.
- **Review explorer:** search, sort, filter and CSV download.
- **Turkish and English interface.** Reviews stay in their original language.
 
### Research findings
 
| Question | Method | Main finding |
|---|---|---|
| How accurately can review sentiment be predicted, and how are decisions explained? | Fine-tuned DistilBERT, SHAP | 85.5% accuracy (F1 0.855) on 10 unseen games; TF-IDF baseline 80.2% |
| How do praise and complaint themes differ by genre? | TF-IDF, K-Means | Genre-specific tendencies, such as cheaters in competitive shooters and lost saves in farming games |
| How do tag combinations relate to user scores? | Apriori, Fisher's exact test | Competitive and team-based tags go with lower scores, single-player tags with higher ones |
 
**Limitations.** Games were hand-picked and positive and negative reviews were sampled in equal numbers, so the data does not reflect Steam's real distribution. Text clusters overlap heavily (silhouette 0.01–0.05). Only the *War* tag passed the Bonferroni correction. Correlation is not causation.
 
### Run locally
 
```bash
git clone https://github.com/emirkidrez/steam-yorum-analizi.git
cd steam-yorum-analizi
pip install -r requirements.txt
```
 
Create `.streamlit/secrets.toml`:
 
```toml
GEMINI_API_KEY = "YOUR_API_KEY"
```
 
```bash
streamlit run app.py
```
 
### Reproduce the research
 
```bash
pip install scikit-learn mlxtend scipy
python arastirma/veri_topla.py   # skips games already downloaded
python arastirma/soru2.py
python arastirma/soru3.py
```
 
`arastirma/soru1.ipynb` trains the model and runs SHAP on Google Colab with a GPU.
 
---
 
## Türkçe
 
Steam oyuncu incelemelerini canlı olarak toplayan, görselleştiren ve **Gemini 3.5 Flash Lite** ile özetleyen bir web uygulamasıdır. Amacı, satın almadan önce daha bilinçli karar verilmesine yardımcı olmaktır. Ayrıca 50 oyundan 9.915 incelemeye dayanan bir araştırma raporu içerir.
 
### Özellikler
 
- **Canlı arama:** Öneriler yazdıkça güncellenir ve kaydırılabilir bir listede gösterilir.
- **Üç örneklem modu:** Güncel (doğal dağılım), dengeli (%50 / %50) ve yalnızca olumsuz.
- **İstatistikler:** Değerlendirme dağılımı, inceleme dilleri, süre dilimleri ve oynama süresi ile memnuniyet arasındaki Pearson korelasyonu.
- **Yapay zekâ raporu:** Övülen ve eleştirilen yönler; yalnızca olumsuz modda kategorilere ayrılmış şikâyetler.
- **Bilgisayarım kaldırır mı?** RAM ve disk, Steam gereksinimleriyle kod içinde karşılaştırılır; işlemci ve ekran kartını yapay zekâ değerlendirir. Sonuç tahmindir, garanti değildir.
- **İnceleme tablosu:** Arama, sıralama, filtreleme ve CSV indirme.
- **Türkçe ve İngilizce arayüz.** Yorumlar yazıldıkları dilde kalır.
 
### Araştırma bulguları
 
| Soru | Yöntem | Temel bulgu |
|---|---|---|
| Yorum duygusu ne doğrulukla tahmin edilebilir, kararlar nasıl açıklanır? | İnce ayarlı DistilBERT, SHAP | Modelin görmediği 10 oyunda %85,5 doğruluk (F1 0,855); TF-IDF kıyas modeli %80,2 |
| Beğeni ve şikâyet odakları türlere göre nasıl değişir? | TF-IDF, K-Means | Türe özgü eğilimler: rekabetçi nişancılarda hileciler, çiftçilik oyunlarında kayıt kaybı gibi |
| Etiket birliktelikleri kullanıcı puanlarıyla nasıl ilişkili? | Apriori, Fisher kesin testi | Rekabetçi ve takım odaklı etiketler daha düşük, tek oyunculu etiketler daha yüksek puanla görülüyor |
 
**Sınırlılıklar.** Oyunlar elle seçilmiş, olumlu ve olumsuz yorumlar eşit sayıda toplanmıştır; veri Steam'deki gerçek dağılımı yansıtmaz. Metin kümeleri büyük ölçüde iç içedir (siluet 0,01–0,05). Bonferroni düzeltmesinden yalnızca *War* etiketi geçmiştir. İlişki, nedensellik göstermez.
 
Kurulum ve araştırmayı yeniden üretme adımları için [İngilizce bölümdeki](#run-locally) komutlar geçerlidir.
 
---
 
## Tech stack · Teknolojiler
 
Python, Streamlit, Pandas, Altair, Google GenAI SDK, Hugging Face Transformers, SHAP, scikit-learn, mlxtend
 
## Project structure · Proje yapısı
 
```text
├── app.py              # Web app / Web uygulaması
├── rapor.py            # Research report page / Araştırma raporu sayfası
├── dil.py              # Translations / Dil desteği
├── arastirma/          # Research scripts, data, results / Araştırma dosyaları
├── scraper.py          # Initial data collection / İlk veri toplama
├── analiz.py           # Initial exploratory analysis / İlk keşif analizi
├── data/               # Initial dataset and charts / İlk veri ve grafikler
├── logo.png
├── requirements.txt
└── .streamlit/config.toml
```
