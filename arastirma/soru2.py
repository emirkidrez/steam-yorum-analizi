import json  # Burada JSON dosya işlemlerini ekledik
import re  # Burada metin temizleme aracını ekledik
from pathlib import Path  # Burada dosya yolu aracını ekledik

import pandas as pd  # Burada tablo işlemlerini ekledik
from sklearn.cluster import KMeans  # Burada kümeleme algoritmasını ekledik
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer  # Burada TF-IDF aracını ekledik
from sklearn.metrics import silhouette_score  # Burada küme kalite ölçüsü ekledik

KOK = Path(__file__).parent  # Burada araştırma klasörünü bulduk
CIKTI = KOK / "sonuclar"  # Burada sonuç klasörünü belirledik
GENEL = "game games play playing played player players just like really good great bad best better fun love loved dont don doesn didn isn ve ll im ive cant thing things lot bit way make makes made want got get time times hour hours steam recommend pretty think know say feel feels people new old worth buy played10 did does going".split()  # Burada anlamsız genel sözleri yazdık


def temizle(metin):  # Burada tek yorumu temizledik
    metin = re.sub(r"https?://\S+|\[/?[^\]]*\]", " ", metin.lower())  # Burada linkleri ve etiketleri sildik
    return " ".join(re.findall(r"\b[a-z]{3,}\b", metin))  # Burada yalnızca İngilizce kelimeleri bıraktık


def analiz_et(grup, durak):  # Burada bir grubu analiz ettik
    metinler = grup["temiz"]  # Burada temiz metinleri aldık
    ilk = TfidfVectorizer(stop_words=durak, ngram_range=(1, 2), min_df=8, max_df=0.5)  # Burada aday kelimeleri hazırladık
    sayim = ilk.fit_transform(metinler) > 0  # Burada kelime var mı baktık
    kelimeler = ilk.get_feature_names_out()  # Burada aday kelime listesini aldık
    oyun_sayisi = sum((sayim[(grup["appid"] == o).values].sum(axis=0).A1 > 0).astype(int) for o in grup["appid"].unique())  # Burada kelimenin oyun yayılımını saydık
    sozluk = kelimeler[oyun_sayisi >= 4]  # Burada tek oyuna özgüleri eledik
    tfidf = TfidfVectorizer(stop_words=durak, ngram_range=(1, 2), vocabulary=sozluk, sublinear_tf=True)  # Burada asıl TF-IDF kurduk
    X = tfidf.fit_transform(metinler)  # Burada yorumları sayılara çevirdik
    dolu = X.getnnz(axis=1) >= 3  # Burada yeterli kelimelileri seçtik
    X, alt = X[dolu], grup[dolu]  # Burada boşa yakınları eledik
    denemeler = []  # Burada küme denemelerini tuttuk
    for k in range(3, 7):  # Burada küme sayılarını denedik
        model = KMeans(n_clusters=k, n_init=10, random_state=42).fit(X)  # Burada yorumları kümelere ayırdık
        denemeler.append((silhouette_score(X, model.labels_, metric="cosine"), k, model))  # Burada küme kalitesini ölçtük
    skor, k, model = max(denemeler, key=lambda d: d[0])  # Burada en iyi denemeyi seçtik
    kumeler = []  # Burada küme özetlerini tuttuk
    for no in range(k):  # Burada kümeleri tek gezdik
        secili = model.labels_ == no  # Burada bu kümenin yorumları
        merkez = model.cluster_centers_[no]  # Burada kümenin merkezini aldık
        ust = [sozluk[i] for i in merkez.argsort()[::-1][:8]]  # Burada öne çıkan kelimeleri aldık
        yakin = X[secili] @ merkez  # Burada merkeze yakınlığı hesapladık
        ornekler = alt[secili].iloc[yakin.argsort()[::-1][:3]]["metin"].str[:300].tolist()  # Burada temsilci yorumları seçtik
        kumeler.append({"yorum": int(secili.sum()), "pay": round(100 * secili.mean(), 1), "kelimeler": ust, "ornekler": ornekler})  # Burada küme bilgisini kaydettik
    ortalama = X.mean(axis=0).A1  # Burada kelime ortalama ağırlığı
    onemli = [{"kelime": sozluk[i], "agirlik": round(float(ortalama[i]), 4)} for i in ortalama.argsort()[::-1][:15]]  # Burada en ağır kelimeleri aldık
    return {"yorum_sayisi": int(dolu.sum()), "k": k, "siluet": round(float(skor), 3), "onemli": onemli, "kumeler": sorted(kumeler, key=lambda c: -c["yorum"])}  # Burada grubun sonucunu döndürdük


def main():  # Burada ana programı başlattık
    yorumlar = pd.read_json(KOK / "veri" / "yorumlar.json")  # Burada yorum dosyasını okuduk
    yorumlar["temiz"] = yorumlar["metin"].map(temizle)  # Burada tüm yorumları temizledik
    adlar = set(re.findall(r"[a-z]{3,}", " ".join(yorumlar["oyun_adi"]).lower()))  # Burada oyun adı kelimeleri
    durak = sorted(ENGLISH_STOP_WORDS | set(GENEL) | adlar)  # Burada atılacak kelimeleri birleştirdik
    sonuc = []  # Burada tüm sonuçları tuttuk
    for (kategori, olumlu), grup in yorumlar.groupby(["kategori", "olumlu"]):  # Burada tür ve duygu gezdik
        ozet = analiz_et(grup, durak)  # Burada grubu analiz ettik
        sonuc.append({"kategori": kategori, "duygu": "Beğeni" if olumlu else "Şikayet", **ozet})  # Burada sonucu listeye ekledik
    CIKTI.mkdir(exist_ok=True)  # Burada sonuç klasörünü açtık
    (CIKTI / "soru2.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")  # Burada sonuçları dosyaya yazdık
    for s in sonuc:  # Burada sonuçları ekrana döktük
        print(f"\n{s['kategori']} - {s['duygu']} (k={s['k']}, siluet={s['siluet']})")  # Burada grup başlığını yazdık
        for c in s["kumeler"]:  # Burada kümeleri tek gezdik
            print(f"  %{c['pay']}: {', '.join(c['kelimeler'])}")  # Burada küme kelimelerini yazdık


if __name__ == "__main__":  # Burada doğrudan çalışınca başlattık
    main()  # Burada ana programı çağırdık
