# RotaKolay

QR kod destekli okul içi yönlendirme uygulaması. TÜBİTAK 4006 Bilim Fuarı projesi.

Ziyaretçi okul bahçesindeki ya da bina girişlerindeki QR kodu telefonuyla okutur, gitmek istediği birimi (oda numarası, yemekhane, sahalar…) seçer. Uygulama en kısa yolu Dijkstra algoritmasıyla bulur, rotayı bahçe haritasında ve kat planında çizer, adım adım sesli yönlendirme yapar.

## Dosyalar

- `index.html`: uygulamanın tamamı (HTML, CSS, JavaScript)
- `okul.jpg`: okulun bölgelere ayrılmış üstten görünüşü
- `plans/`: A, B, C, D blokların kat planları
- `plans.json`: kat planlarından çıkarılan odalar, oda türleri, yürünebilir koridor ızgarası, merdivenler ve bina girişleri
- `kat-plani-isleme.py`: tahliye planı PDF'lerinden `plans.json` dosyasını üreten Python betiği

## QR kodlar

Her QR kod `https://bilisimdemirtaspasa.github.io/rotakolay/#nokta-kodu` adresini taşır (örneğin `#turnike`). QR kodlar sayfanın alt kısmındaki "QR noktaları" bölümünde hazırdır.

## Ölçek

Bahçe görüntüsünde 1 piksel ≈ 0,21 m (araba boyu, basketbol sahası ve Google Maps'te ölçülen A Blok uzunluğu 65 m ile doğrulandı).

## Veli özellikleri ve `rehber.json`

`rehber.json` dosyası kod bilmeden düzenlenebilir:

- `veli`: "Sık aranan yerler" butonları. Her satıra oda numarasını yazın (örnek: `{"ad": "Müdür odası", "oda": "A-019"}`). Oda numarası boş olan buton görünmez.
- `siniflar`: sınıf → derslik eşleşmesi (örnek: `"9-A": "A-201"`).
- `ogretmenler`: "Öğretmenimi bul" araması için liste (örnek: `{"ad": "Ayşe Yılmaz", "brans": "Bilişim", "oda": "B-123"}`).

Sayfada ayrıca "Büyük yazı" (yüksek kontrast) ve "Asansörlü rota" düğmeleri vardır. Asansörlü rota katlar arasında yalnızca kat planlarındaki asansörleri kullanır.
