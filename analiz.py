import pandas as pd  # Verileri tablo haline getirmek için pandas kütüphanesini ekledik.
import matplotlib.pyplot as plt  # Grafik çizdirmek için matplotlib kütüphanesini ekledik.
import os  # Klasör işlemleri için os modülünü ekledik.

# Görselin kaydedileceği klasörü güvenceye alıyoruz.
os.makedirs("data/grafikler", exist_ok=True)

print("1. GENGİŞLETİLMİŞ DATAFRAME OLUŞTURULUYOR...\n" + "-"*40)

# DİKKAT: Artık eski tekli dosyayı değil, 4 farklı oyundan çektiğimiz GENİŞLETİLMİŞ JSON dosyasını okuyoruz!
df = pd.read_json("data/steam_reviews_genis.json")

# Tablonun ilk 5 satırını ekrana yazdırarak yeni eklenen 'oyun_adi' ve 'kategori' sütunlarını kontrol ediyoruz.
print(df.head()) # değer girilmezse default olark 5 çeker.

print("\n2. EDA: VERİ SETİ BİLGİLERİ (INFO)\n" + "-"*40)
df.info() # Toplam satır sayısının artık 800 olduğunu buradan göreceğiz.

print("\n3. EDA: EKSİK VERİ KONTROLÜ (NULL CHECK)\n" + "-"*40)
print(df.isnull().sum()) # Boş veri var mı kontrolü.

print("\n4. EDA: İSTATİSTİKSEL ÖZET\n" + "-"*40)
print(df.describe())

print("\n5. EDA: KATEGORİLERE GÖRE YORUM DAĞILIMI\n" + "-"*40)
# Hangi kategoriden kaçar tane yorum çekilmiş ekrana yazdırıyoruz.
kategori_sayilari = df['kategori'].value_counts()
print(kategori_sayilari)

print("\n6. EDA: GENEL DUYGU DAĞILIMI\n" + "-"*40)
olumlu_sayilari = df['olumlu'].value_counts()
print(olumlu_sayilari)

# --- GRAFİK ÇİZDİRME AŞAMASI ---
plt.figure(figsize=(9, 5)) # Grafik penceresi boyutu.

# BİLGİ: True (Olumlu) sayısı fazla olduğu için 1. sıraya yeşil, False'a kırmızı atanır.
olumlu_sayilari.plot(kind='bar', color=['#2ca02c', '#d62728']) 

plt.title('4 Farklı Kategoriden Steam İncelemeleri - Duygu Dağılımı')
plt.xlabel('İnceleme Durumu (Olumlu mu?)')
plt.ylabel('Toplam Yorum Sayısı')
plt.xticks([0, 1], ['Olumlu (True)', 'Olumsuz (False)'], rotation=0)

# Yeni grafik dosyamızın adı
grafik_yolu = 'data/grafikler/coklu_kategori_dagilim.png'
plt.savefig(grafik_yolu)
print(f"\nGrafik başarıyla kaydedildi: {grafik_yolu}")

plt.show() # Grafiği ekranda göster