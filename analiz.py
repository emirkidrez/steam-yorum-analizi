import pandas as pd #Tablo düzenlemeleri için pandas
import matplotlib.pyplot as plt #Grafik ve çizimler için.
import os #Klasörleme işlemleri için gerekli kütüphane. 
        # Kütüphaneleri kısaltmayla birlikte aktardık.

# Görsellerin kaydedileceği klasörü kontrol etmek. (Klasör yoksa oluşturacak, varsa hata vermemesini de söyledik)
os.makedirs("data/grafikler", exist_ok=True)

print("1. DATAFRAME OLUŞTURULUYOR...\n" + "-"*30) # 30 kez - yazacak, (düzenli bir çıktı görüntüsü için)
# Kaydettiğimiz JSON dosyasını okuyup, doğrudan Pandas DataFrame'e (görsel tabloya) çeviriyoruz
df = pd.read_json("data/steam_reviews.json")

# Verinin ilk 5 satırını (default değer olarak hep 5 satır verir) ekrana yazdıralım (Tablonun nasıl göründüğüne bakıyoruz)
print(df.head())

print("\n2. EDA: VERİ SETİ BİLGİLERİ (INFO)\n" + "-"*30)
# Kaç satır/sütun var, veri tipleri (sayısal, metin vb.) neler onlara bakıyoruz
df.info()

print("\n3. EDA: EKSİK VERİ KONTROLÜ (NULL CHECK)\n" + "-"*30)
# Hangi sütunda kaç tane boş (eksik) veri var kontrol ediyoruz
print(df.isnull().sum())

print("\n4. EDA: İSTATİSTİKSEL ÖZET\n" + "-"*30)
# Sadece sayısal verilerin (oynama süresi, oylar) ortalama ve maksimum değerlerini görüyoruz
print(df.describe())

print("\n5. EDA: OLUMLU/OLUMSUZ DAĞILIMI\n" + "-"*30)
# 'olumlu' isimli sütundaki True ve False sayısını saydırıyoruz. (Otomatik olarak çoktan aza doğru dizer)
olumlu_sayilari = df['olumlu'].value_counts()
print(olumlu_sayilari)

# EDA GÖRSELLEŞTİRME: Olumlu/Olumsuz yorumların Bar Grafiğini çizdirelim
plt.figure(figsize=(8, 5)) # Grafiğin ekranda pencere olarak açılıyor. Pencere boyutunu (en 8, boy 5 olarak) ayarlıyoruz.
# BİLGİ: Sayım sonucunda True daha fazla çıkıp 1. sıraya yerleştiği için, bilgisayar 
# aşağıdaki listedeki 1. rengi (Yeşil) True'ya, 2. rengi (Kırmızı) False'a otomatik atar.
olumlu_sayilari.plot(kind='bar', color=['#2ca02c', '#d62728']) # Yeşil ve Kırmızı renkler tabloda kullanılacak.
plt.title('Resident Evil 4 (2014) - İnceleme Duygu Dağılımı') #Grafiğin üzerindeki ana başlık.
plt.xlabel('İnceleme Olumlu mu?') # Grafiğin alt tarafındaki "alt başlık"
plt.ylabel('Yorum Sayısı') # Sol taraftaki dikey başlık
plt.xticks([0, 1], ['Olumlu (True)', 'Olumsuz (False)'], rotation=0) # Göstergelerin isimlerini Olumlu, Olumsuz olarak belirledik.

# Grafiği raporuna ekleyebilmen için klasöre kaydediyoruz
grafik_yolu = 'data/grafikler/olumlu_olumsuz_dagilimi.png'
plt.savefig(grafik_yolu)
print(f"\nGrafik başarıyla kaydedildi: {grafik_yolu}")

# Grafiği ekranda göster
plt.show()