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

Her QR kod `https://<kullanıcı>.github.io/rotakolay/#nokta-kodu` adresini taşır (örneğin `#turnike`). Sayfanın alt kısmındaki "QR noktaları" bölümüne yayın adresi yazılınca kodlar hazır olur.

## Ölçek

Bahçe görüntüsünde 1 piksel ≈ 0,21 m (araba boyu, basketbol sahası ve Google Maps'te ölçülen A Blok uzunluğu 65 m ile doğrulandı).
