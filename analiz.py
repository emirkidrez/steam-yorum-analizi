import pandas as pd  # Verileri Excel tablosu gibi düzenlemek için pandas kütüphanesini ekledik ve 'pd' dedik.
import matplotlib.pyplot as plt  # Grafik çizdirmek için matplotlib kütüphanesini ekledik ve 'plt' dedik.
import os  # Bilgisayarda klasör işlemleri yapmak için os modülünü ekledik.

# Bilgisayarda "data/grafikler" klasörü yoksa oluştur, varsa hata verme (exist_ok=True).
os.makedirs("data/grafikler", exist_ok=True)

print("1. 5 KATEGORİLİ GENİŞLETİLMİŞ DATAFRAME OLUŞTURULUYOR...\n" + "-"*40)

# 5 farklı oyundan (toplam 1000 adet) çektiğimiz güncel genişletilmiş JSON dosyasını okuyup tabloya çeviriyoruz.
df = pd.read_json("data/steam_reviews_genis.json")

# Tablonun içine doğru veri gelmiş mi diye bakmak için ilk 5 satırı ekrana bastırıyoruz.
print(df.head())


print("\n2. EDA: VERİ SETİ BİLGİLERİ (INFO)\n" + "-"*40)
df.info()  # Toplam satır sayısının artık 1000 olduğunu buradan görebiliyoruz.


print("\n3. EDA: EKSİK VERİ KONTROLÜ (NULL CHECK)\n" + "-"*40)
print(df.isnull().sum())  # Tabloda boş / eksik veri var mı kontrolü.


print("\n4. EDA: İSTATİSTİKSEL ÖZET\n" + "-"*40)
print(df.describe())  # Sayısal verilerin ortalama, en düşük ve en yüksek değerleri.


print("\n5. EDA: 5 KATEGORİYE GÖRE YORUM DAĞILIMI\n" + "-"*40)
kategori_sayilari = df['kategori'].value_counts()  # Hangi kategoriden kaçar yorum çekildiğini saydırıyoruz.
print(kategori_sayilari)


print("\n6. EDA: KATEGORİ VE DUYGU KIRILIMI (ÇAPRAZ TABLO)\n" + "-"*40)
# Strateji dahil her kategoride kaç tane Olumlu (True) ve Olumsuz (False) var matris halinde yazdırıyoruz.
kategori_duygu_matrisi = pd.crosstab(df['kategori'], df['olumlu'])
print(kategori_duygu_matrisi)


print("\n7. EDA: GENEL DUYGU DAĞILIMI\n" + "-"*40)
olumlu_sayilari = df['olumlu'].value_counts()  # Toplam True ve False sayıları.
print(olumlu_sayilari)


# --- GRAFİK ÇİZDİRME AŞAMASI (5 KATEGORİ BAZLI KIYASLAMA) ---
plt.figure(figsize=(11, 6)) # 5 kategori sığabilsin diye grafik penceresini biraz daha genişlettik.

# BİLGİ: Artık 5 farklı oyun türünün kendi içindeki olumlu/olumsuz çubuklarını yan yana kıyaslamalı çizdiriyoruz.
kategori_duygu_matrisi.plot(kind='bar', color=['#d62728', '#2ca02c'], ax=plt.gca())

plt.title('5 Farklı Oyun Kategorisine Göre Duygu Dağılımı')  # Grafik başlığı
plt.xlabel('Oyun Kategorileri')  # Yatay eksen başlığı
plt.ylabel('Yorum Sayısı')  # Dikey eksen başlığı
plt.xticks(rotation=20)  # Kategori isimleri birbirine girmesin diye hafif sağa yatırdık
plt.legend(['Olumsuz (False)', 'Olumlu (True)'])  # Hangi rengin ne anlama geldiğini gösteren kutucuk

# Güncellenmiş grafiğimizi kaydediyoruz
grafik_yolu = 'data/grafikler/5_kategori_bazli_dagilim.png'
plt.savefig(grafik_yolu)
print(f"\nGrafik başarıyla kaydedildi: {grafik_yolu}")

plt.show()  # Grafiği ekranda göster
# 5 KATEGORİ KARŞILAŞTIRMA TABLOSU
