import json  # Burada JSON dosya işlemlerini ekledik
from pathlib import Path  # Burada dosya yolu aracını ekledik

import altair as alt  # Burada grafik kütüphanesini ekledik
import pandas as pd  # Burada tablo işlemlerini ekledik
import dil  # Burada dil desteğini ekledik
import streamlit as st  # Burada arayüz kütüphanesini ekledik

SONUC = Path(__file__).parent / "arastirma" / "sonuclar"  # Burada sonuç klasörünü belirledik


def oku(ad):  # Burada sonuç dosyası okuyucu yazdık
    return json.loads((SONUC / ad).read_text(encoding="utf-8"))  # Burada JSON dosyasını okuyup döndürdük


def tablo(satirlar):  # Burada temalı tablo çizdik
    govde = dil.tablo(pd.DataFrame(satirlar)).to_html(index=False, escape=True, border=0, classes="steam-tablo")  # Burada güvenli HTML tablo ürettik
    st.html(f'<div class="steam-tablo-kutu" style="max-height:460px">{govde}</div>')  # Burada tabloyu ekrana bastık


def kapat():  # Burada rapordan çıkış fonksiyonu yazdık
    st.session_state.rapor = False  # Burada rapor sayfasını kapattık


def soru1():  # Burada birinci sorunun bölümü
    v = oku("soru1.json")  # Burada model sonuçlarını okuduk
    st.markdown("#### Yorum duygusu ne doğrulukla tahmin edilebilir, kararlar nasıl açıklanır?")  # Burada soruyu başlık yaptık
    a, b, c = st.columns(3)  # Burada üç ölçü kutusu açtık
    a.metric("DistilBERT doğruluk", f"%{100 * v['distilbert']['dogruluk']:.1f}")  # Burada asıl doğruluğu gösterdik
    b.metric("DistilBERT F1", f"{v['distilbert']['f1']:.3f}")  # Burada F1 skorunu gösterdik
    c.metric("TF-IDF kıyas modeli", f"%{100 * v['basit_model']['dogruluk']:.1f}")  # Burada basit modeli gösterdik
    st.write(f"İnce ayarlı DistilBERT, eğitimde hiç görmediği {v['test_oyunu']} oyunun {v['test']} yorumunda test edildi ve basit modeli geçti.")  # Burada ana bulguyu yazdık
    (dn, yp), (yn, dp) = v["matris"]  # Burada karışıklık tablosunu ayırdık
    tablo([{"Gerçek": "Olumsuz", "Olumsuz tahmin": dn, "Olumlu tahmin": yp}, {"Gerçek": "Olumlu", "Olumsuz tahmin": yn, "Olumlu tahmin": dp}])  # Burada doğru-yanlış sayılarını gösterdik
    st.markdown("##### SHAP: karara etki eden kelimeler")  # Burada SHAP başlığını yazdık
    veri = pd.DataFrame(v["olumlu_kelimeler"] + v["olumsuz_kelimeler"], columns=["Kelime", "Etki", "Geçiş"])  # Burada kelime etkilerini tabloladık
    grafik = alt.Chart(veri).mark_bar().encode(x=alt.X("Etki:Q", title=dil.cevir("Etki")), y=alt.Y("Kelime:N", sort="-x", title=None), color=alt.condition("datum.Etki > 0", alt.value("#66c0f4"), alt.value("#ef4444")), tooltip=["Kelime", "Etki", "Geçiş"])  # Burada kelime grafiğini kurduk
    st.altair_chart(grafik.properties(height=620, background="#0b0f17").configure_axis(labelColor="#cbd5e1", titleColor="#8c9bb0", gridColor="#1c2533", labelOverlap=False), use_container_width=True, theme=None)  # Burada grafiği temalı gösterdik
    st.caption("Mavi kelimeler kararı olumluya, kırmızılar olumsuza çeker. SHAP yalnızca 100 test yorumunda, en az 3 kez geçen kelimelerle hesaplandı; bazı kelimeler az örneğe dayanır. “paradox” gibi yayıncı adları, modelin bağlamdaki tartışmaları da öğrendiğini gösteriyor.")  # Burada sınırları belirttik


def soru2():  # Burada ikinci sorunun bölümü
    st.markdown("#### Oyuncuların şikayet ve beğeni odakları türlere göre nasıl şekilleniyor?")  # Burada soruyu başlık yaptık
    ozet = [("Aksiyon/Korku", "Hikaye, aksiyon, hayatta kalma atmosferi", "Kontroller, grafik, tekrar eden oynanış, remake kıyası"), ("FPS/Rekabetçi", "Topluluk, taktiksel çatışma, arkadaşlarla oynama", "Hileciler, sunucu ve eşleştirme, güncelleme hataları"), ("RYO/Açık Dünya", "Hikaye, karakterler, açık dünya, müzik", "Hatalar, çökmeler, dövüş sistemi, mod uyumu"), ("Simülasyon/Çiftçilik", "Rahatlatıcı yapı, karakterler, inşa", "Kayıt kaybı, çökmeler, para ve DLC, yavaşlık"), ("Strateji", "Strateji derinliği, uzun oynanabilirlik", "DLC fiyatı, hatalar, yayıncının yapay zeka politikası")]  # Burada yorumladığımız özetleri yazdık
    tablo([{"Tür": t, "Beğeni odakları": b, "Şikayet odakları": s} for t, b, s in ozet])  # Burada özet tabloyu gösterdik
    st.caption("Yöntem: TF-IDF ve K-Means. Kümeler zayıf ayrışıyor (siluet 0,01–0,05); bunlar kesin gruplar değil, eğilimlerdir. Strateji şikayetleri Paradox oyunlarındaki güncel yapay zeka tartışmasından etkilenmiştir.")  # Burada yöntem ve sınırı yazdık
    for g in oku("soru2.json"):  # Burada her grubu gezdik
        with st.expander(f"{g['kategori']} · {g['duygu']} kümeleri"):  # Burada açılır küme alanı kurduk
            tablo([{"Pay (%)": k["pay"], "Öne çıkan kelimeler": ", ".join(k["kelimeler"])} for k in g["kumeler"]])  # Burada küme kelimelerini gösterdik


def soru3():  # Burada üçüncü sorunun bölümü
    v = oku("soru3.json")  # Burada Apriori sonuçlarını okuduk
    st.markdown("#### Etiket birliktelikleri kullanıcı puanlarıyla nasıl ilişkili?")  # Burada soruyu başlık yaptık
    st.write(f"{v['oyun_sayisi']} oyunda rekabetçi ve takım odaklı etiketler daha düşük, tek oyunculu etiketler daha yüksek puanla birlikte görülüyor. Ortanca olumlu oran %{v['ortanca_puan']}.")  # Burada ana bulguyu yazdık
    st.markdown("##### En güçlü birliktelik kuralları")  # Burada kural başlığını yazdık
    tablo([{"Eğer": " + ".join(k["eger"]), "İse": " + ".join(k["ise"]), "Oyun": k["oyun"], "Güven": k["guven"], "Lift": k["lift"], "Ort. puan (%)": k["puan"]} for k in v["kurallar"][:20]])  # Burada ilk yirmi kuralı gösterdik
    st.markdown("##### Etiket ve puan ilişkisi")  # Burada puan başlığını yazdık
    secili = v["etiketler"][:6] + v["etiketler"][-6:]  # Burada en yüksek ve düşükler
    tablo([{"Etiket": e["etiket"], "Oyun": e["oyun"], "Etiket varken (%)": e["puan_var"], "Yokken (%)": e["puan_yok"], "p": e["p"]} for e in secili])  # Burada puan farklarını gösterdik
    st.caption(f"{v['test_sayisi']} etiket test edildi; Bonferroni sınırını (p < {v['bonferroni_siniri']}) yalnızca War geçti. Diğer farklar eğilimdir. Oyunlar elle seçildi ve ilişki sebep göstermez.")  # Burada istatistik sınırını yazdık


def goster():  # Burada rapor sayfasını çizdik
    st.button("← Ana sayfa", on_click=kapat, key="rapor_geri")  # Burada geri dönüş butonu koyduk
    st.markdown("## Araştırma Raporu")  # Burada sayfa başlığını yazdık
    st.caption("50 oyun, 5 tür, İngilizce yorumlar. Olumlu ve olumsuz yorumlar dengeli toplandı; bu oran Steam'deki gerçek dağılımı yansıtmaz.")  # Burada veri setini tanıttık
    for sekme, bolum in zip(st.tabs(["1 · Duygu tahmini", "2 · Türlere göre odaklar", "3 · Etiketler ve puan"]), [soru1, soru2, soru3]):  # Burada üç sekme açtık
        with sekme:  # Burada sıradaki sekmeye geçtik
            try:  # Burada eksik dosyaya karşı deneme
                bolum()  # Burada sorunun içeriğini çizdik
            except FileNotFoundError as hata:  # Burada dosya yoksa yakaladık
                st.warning(f"Sonuç dosyası bulunamadı: {hata.filename}")  # Burada eksik dosyayı bildirdik
