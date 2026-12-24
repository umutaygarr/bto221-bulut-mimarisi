# Regal Estate | Kod Olarak Bulut Mimarisi

**BTO 221 · Konu 2**  
Bir emlak ofisinin web uygulaması ilan fotoğraflarını otomatik etiketliyor. Web sunucularından biri durduğunda görsel analizi servisi diğer bileşenlere bağlı kalabilir mi?

İlk tasarımda görsel analizi servisine yalnız Web 1 bağlı. Web 2 ile servis arasına ikinci bir bağlantı ekleyince Web 1'in kaybı artık grafı bölmüyor.

![Yedi ve sekiz bağlantılı iki mimari](outputs/mimari.png)

## Çalıştırma

Windows PowerShell'de proje klasörünü açın. Python 3.12 ile test edildi. İlk kurulumda paketleri indirmek için internet gerekir. Kurulumdan sonra kod çevrimdışı çalışır. Bulut hesabı, parola, API anahtarı veya gerçek ilan gerekmez.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Kurulu bir ortamda yalnızca üçüncü komut yeterli. macOS ve Linux'ta ortamın Python yolu `.venv/bin/python` olur. Program dosyaları `main.py` konumuna göre bulur. Her başarılı çalıştırma aşağıdaki dört çıktıyı yeniler.

## Girdi ve yöntem

[Veri kaynağı](mimari.json) bu ödev için oluşturulan sentetik bir mimaridir. Gerçek bir uygulama yapılandırması veya kişi kaydı içermez. `bilesenler` listesindeki her kayıtta benzersiz kimlik, görünen ad, ülke kodu, kişisel veri saklama bayrağı, çizim konumu ve üç sağlayıcı için örnek ürün bilgisi bulunur. Ülkeler senaryo varsayımıdır. Belirli bir sağlayıcının o ülkede hizmet verdiği anlamına gelmez.

1. Program JSON dosyasını okur. 5–7 benzersiz düğümden yönsüz bir graf kurar. Tanımsız uçları, yinelenen kenarları, öz döngüleri ve kopuk başlangıç grafını reddeder.
2. İlk grafı kopyalar. Yalnızca kopyaya `ek_baglanti` çiftini ekler. Her iki graf için `nx.articulation_points` ile kesme noktalarını bulur.
3. Her kesme noktasını ayrı bir kopyadan siler. `nx.connected_components` kalan grupları verir.
4. Kişisel veri tuttuğu varsayılan ve ülke kodu TR olmayan bileşenleri işaretler. Sonuçları dosyalara yazar.

[Algoritmanın akış şeması](docs/akis_semasi.png) · [Deneme notları](NOTLAR.md) · [Testler](tests/test_main.py)

## Sonuçlar

| Ölçüm | İlk yapı | Web 2 ile görsel analizi servisi bağlandığında |
|---|---:|---:|
| Bileşen sayısı | 6 | 6 |
| Bağlantı sayısı | 7 | 8 |
| Kesme noktası sayısı | 1 (Web 1) | 0 |
| Web 1 silinince kalan grup sayısı | 2 | 1 |

İlk yapıda Web 1 devreden çıkınca bir grupta Web 2, yük dengeleyici, veritabanı ve fotoğraf deposu kalır. Görsel analizi servisi tek başına ikinci grubu oluşturur. Ek bağlantı, bu servisi Web 2 üzerinden kalan sisteme bağlar. Testler her iki yapıda da düğümleri tek tek silerek bu sonucu bağımsız biçimde kontrol eder.

**Konum kontrolü.** Fotoğraf deposu (DE) için bir inceleme uyarısı çıkar. Veritabanı (TR) kişisel veri saklasa da ülke koşulunu karşılamaz. Görsel analizi servisi (DE) için bu örnekte kalıcı kişisel veri saklanmadığı varsayılır. Uyarı, ders için tanımlanan basit bir kuralın sonucudur.

| Dosya | İçerik |
|---|---|
| [analiz.json](outputs/analiz.json) | İki grafın ölçümleri, kesme noktaları ve bu düğümler çıkarılınca kalan gruplar |
| [mimari.png](outputs/mimari.png) | Kırmızı kutuyla kesme noktası, yeşil kesikli çizgiyle yeni bağlantı |
| [kvkk_raporu.json](outputs/kvkk_raporu.json) | Örnek ülke ve veri saklama kuralına uyan bileşenler |
| [yorum.md](outputs/yorum.md) | Çalıştırma sırasında analizden üretilen kısa değerlendirme |

## Canlı deneme

`mimari.json` içindeki `"ek_baglanti": ["web2", "yz"]` değerini geçici olarak `["web1", "web2"]` yapın. Programı yeniden çalıştırın. İki web sunucusu birbirine bağlansa da görsel analizi servisinin tek komşusu hâlâ Web 1'dir. Bu nedenle sekiz bağlantılı yeni yapıda bir kesme noktası kalır. Denemeden sonra özgün çifti geri yazıp kodu yeniden çalıştırın.

## Sınırlılık deneyi: İki web sunucusu da durursa ne olur?

Her iki grafın birer kopyasından Web 1 ve Web 2'yi birlikte çıkardım. İki yapıda da yük dengeleyici, veritabanı, fotoğraf deposu ve görsel analizi servisi tek başına kaldı. **Dört ayrı grup ve sıfır bağlantı** gözledim. Çünkü her bağlantının en az bir ucu bir web sunucusuydu. Ek bağlantı, Web 1 durduğunda işe yarıyor ama iki sunucu da durduğunda bu yol da kayboluyor.

Bu deneyi tek başına çalıştırmak için PowerShell'de şu komutu kullanın.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v -k iki_web_sunucusu
```

## Sınırlılıklar

- Yönsüz kenar yalnızca komşuluk gösterir. İstek yönü, erişim izinleri ve trafik kuralları modellenmez.
- Graf bağlı kalabilir ama tek veritabanı çalışmazsa kullanıcılar ilanları okuyamayabilir. Kesme noktası hesabı işlevsel bağımlılıkların tamamını ölçmez.
- Ana program tek bileşen arızalarını inceler. Ek test yalnızca iki web sunucusunun birlikte kaybını sınar. Diğer çoklu arızalar, bölge kesintileri ve kapasite sınırları kapsam dışındadır.
- Ülke ve saklama bayrağı kişisel veriyle ilgili bütün süreçleri kapsamaz. Bu kontrol hukuki uygunluk kararı vermez.
- Görsel yerleşim JSON'daki sabit konumlara bağlıdır. Yeni bileşen eklenirse okunaklı bir konum da seçilmelidir.

## Resmî kaynaklar

Aşağıdaki tüm bağlantılara **23 Aralık 2026** tarihinde erişildi. Ürünler, aynı görevi üstlenebilecek örneklerdir. Ürünler arasında bire bir özellik eşitliği varsayılmadı.

| Görev | Amazon Web Services | Microsoft Azure | Google Cloud |
|---|---|---|---|
| Yük dengeleyici | [Application Load Balancer](https://aws.amazon.com/elasticloadbalancing/application-load-balancer/) | [Azure Application Gateway](https://azure.microsoft.com/en-us/products/application-gateway/) | [Cloud Load Balancing](https://cloud.google.com/load-balancing) |
| Web 1 ve Web 2 | [Amazon EC2](https://aws.amazon.com/ec2/) | [Azure Virtual Machines](https://azure.microsoft.com/en-us/products/virtual-machines/) | [Compute Engine](https://cloud.google.com/compute) |
| Veritabanı | [Amazon RDS for PostgreSQL](https://aws.amazon.com/rds/postgresql/) | [Azure Database for PostgreSQL](https://azure.microsoft.com/en-us/products/postgresql/) | [Cloud SQL for PostgreSQL](https://cloud.google.com/sql/postgresql) |
| Fotoğraf deposu | [Amazon S3](https://aws.amazon.com/s3/) | [Azure Blob Storage](https://azure.microsoft.com/en-us/products/storage/blobs/) | [Cloud Storage](https://cloud.google.com/storage) |
| Görsel analizi | [Amazon Rekognition](https://aws.amazon.com/rekognition/) | [Azure AI Vision](https://azure.microsoft.com/en-us/products/ai-services/ai-vision/) | [Cloud Vision API](https://cloud.google.com/vision) |

- [NetworkX · kesme noktaları](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.components.articulation_points.html)
- [NetworkX · bağlı bileşenler](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.components.connected_components.html)
- [Matplotlib · şekli dosyaya kaydetme](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.savefig.html)
- [Python · JSON verisini okuma ve yazma](https://docs.python.org/3.12/library/json.html)
