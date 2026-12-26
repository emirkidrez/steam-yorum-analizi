import json  # Burada JSON dosya işlemlerini ekledik
from pathlib import Path  # Burada dosya yolu aracını ekledik

import pandas as pd  # Burada tablo işlemlerini ekledik
from mlxtend.frequent_patterns import apriori, association_rules  # Burada Apriori araçlarını ekledik
from mlxtend.preprocessing import TransactionEncoder  # Burada evet/hayır tablosu aracı
from scipy.stats import fisher_exact  # Burada tesadüf testi ekledik

KOK = Path(__file__).parent  # Burada araştırma klasörünü bulduk


def main():  # Burada ana programı başlattık
    oyunlar = pd.read_json(KOK / "veri" / "oyunlar.json").dropna(subset=["olumlu_orani"])  # Burada puanlı oyunları okuduk
    sinir = oyunlar["olumlu_orani"].median()  # Burada puanın ortanca değerini bulduk
    yuksek = oyunlar["olumlu_orani"] >= sinir  # Burada yüksek puanlıları işaretledik
    kodlayici = TransactionEncoder()  # Burada kodlayıcıyı hazırladık
    tablo = pd.DataFrame(kodlayici.fit_transform(oyunlar["etiketler"]), columns=kodlayici.columns_, index=oyunlar.index)  # Burada oyun-etiket tablosu kurduk
    sik = apriori(tablo, min_support=0.16, use_colnames=True, max_len=3)  # Burada en az 8 oyunluk kümeler
    kurallar = association_rules(sik, metric="confidence", min_threshold=0.7)  # Burada güvenilir kuralları çıkardık
    kurallar = kurallar[(kurallar["lift"] >= 1.5) & (kurallar["consequents"].map(len) == 1)]  # Burada güçlü ve sade kurallar
    liste = []  # Burada kural özetlerini tuttuk
    gorulen = set()  # Burada tekrar eden kümeleri izledik
    for _, k in kurallar.sort_values(["lift", "support"], ascending=False).iterrows():  # Burada güçlüden zayıfa gezdik
        kume = k["antecedents"] | k["consequents"]  # Burada kuraldaki tüm etiketler
        if frozenset(kume) in gorulen:  # Burada aynı küme görüldü mü
            continue  # Burada tekrar eden kuralı atladık
        gorulen.add(frozenset(kume))  # Burada kümeyi görüldü saydık
        iceren = tablo[list(kume)].all(axis=1)  # Burada kurala uyan oyunlar
        liste.append({"eger": sorted(k["antecedents"]), "ise": sorted(k["consequents"]), "oyun": int(iceren.sum()), "guven": round(float(k["confidence"]), 2), "lift": round(float(k["lift"]), 2), "puan": round(float(oyunlar.loc[iceren, "olumlu_orani"].mean()), 1), "yuksek_puanli": int(yuksek[iceren].sum())})  # Burada kuralı puanla kaydettik
    etiketler = []  # Burada etiket-puan sonuçlarını tuttuk
    for e in tablo.columns:  # Burada etiketleri tek gezdik
        var = tablo[e]  # Burada etiketi olan oyunlar
        if not 8 <= var.sum() <= 42:  # Burada çok seyrek/yaygınları eledik
            continue  # Burada bu etiketi atladık
        p = fisher_exact([[int((var & yuksek).sum()), int((var & ~yuksek).sum())], [int((~var & yuksek).sum()), int((~var & ~yuksek).sum())]]).pvalue  # Burada tesadüf olasılığını hesapladık
        etiketler.append({"etiket": e, "oyun": int(var.sum()), "puan_var": round(float(oyunlar.loc[var, "olumlu_orani"].mean()), 1), "puan_yok": round(float(oyunlar.loc[~var, "olumlu_orani"].mean()), 1), "p": round(float(p), 4)})  # Burada etiket sonucunu kaydettik
    etiketler.sort(key=lambda x: x["puan_var"] - x["puan_yok"], reverse=True)  # Burada puan farkına göre dizdik
    sonuc = {"oyun_sayisi": len(oyunlar), "ortanca_puan": float(sinir), "test_sayisi": len(etiketler), "bonferroni_siniri": round(0.05 / len(etiketler), 5), "kurallar": liste, "etiketler": etiketler}  # Burada tüm sonuçları topladık
    (KOK / "sonuclar").mkdir(exist_ok=True)  # Burada sonuç klasörünü açtık
    (KOK / "sonuclar" / "soru3.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")  # Burada sonucu dosyaya yazdık
    print(f"{len(oyunlar)} oyun, ortanca puan %{sinir}, {len(liste)} kural")  # Burada genel özeti yazdık
    for k in liste[:15]:  # Burada en güçlü kurallar
        print(f"{k['eger']} -> {k['ise']} | oyun {k['oyun']}, güven {k['guven']}, lift {k['lift']}, puan %{k['puan']}")  # Burada kuralı ekrana yazdık
    for e in etiketler[:6] + etiketler[-6:]:  # Burada en yüksek ve düşükler
        print(e)  # Burada etiket sonucunu yazdık
    print("anlamlı:", [e["etiket"] for e in etiketler if e["p"] < sonuc["bonferroni_siniri"]], "p<0.05:", [e["etiket"] for e in etiketler if e["p"] < 0.05])  # Burada anlamlıları ayrıca gösterdik


if __name__ == "__main__":  # Burada doğrudan çalışınca başlattık
    main()  # Burada ana programı çağırdık
