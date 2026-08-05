# NovaShop – B2C E-Ticaret ve Müşteri Portalı

NovaShop; müşterilerin ürünleri inceleyebildiği, dinamik filtreleme yapabildiği, sepet oluşturabildiği ve sipariş verebildiği Flask tabanlı bir B2C e-ticaret uygulamasıdır.

Uygulama içerisinde müşteri portalının yanında ürün, kategori, stok, sipariş ve satış bilgilerinin yönetilebildiği kapsamlı bir yönetici paneli bulunmaktadır.

## Projenin Amacı

Bu proje, modern bir e-ticaret sisteminde bulunması gereken temel müşteri ve yönetici işlemlerini tek bir uygulama içerisinde gerçekleştirmek amacıyla geliştirilmiştir.

Proje kapsamında kullanıcı doğrulama, oturum bazlı sepet yönetimi, ürün ve kategori yönetimi, sipariş oluşturma, stok kontrolü ve grafiksel raporlama gibi full-stack özellikler uygulanmıştır.

## Temel Özellikler

### Müşteri Özellikleri

- Yeni müşteri hesabı oluşturma
- Güvenli kullanıcı girişi ve çıkışı
- Ürün kataloğunu görüntüleme
- Ürün adına göre arama
- Kategoriye göre filtreleme
- Fiyat aralığına göre filtreleme
- Ürün detaylarını görüntüleme
- Oturum bazlı alışveriş sepeti
- Sepete ürün ekleme
- Sepette ürün miktarını güncelleme
- Sepetten ürün kaldırma
- Teslimat bilgileriyle sipariş oluşturma
- Geçmiş siparişleri görüntüleme
- Sipariş detaylarını ve durumunu takip etme

### Yönetici Özellikleri

- Yetki kontrollü yönetici paneli
- Ürün ekleme, düzenleme ve silme
- Ürünleri aktif veya pasif hâle getirme
- Kategori oluşturma ve yönetme
- Stok miktarlarını takip etme
- Düşük stoklu ürünleri görüntüleme
- Müşteri ve sipariş sayılarını görüntüleme
- Siparişleri arama ve filtreleme
- Sipariş detaylarını inceleme
- Sipariş durumunu güncelleme
- İptal edilen siparişlerde stoğu geri yükleme
- Toplam satış gelirini görüntüleme
- Son altı aya ait satış grafiği
- Sipariş durumlarına ait dağılım grafiği
- Son siparişleri görüntüleme

## Sipariş Durumları

Siparişler aşağıdaki aşamalara göre yönetilmektedir:

1. Yeni sipariş
2. Hazırlanıyor
3. Kargoya verildi
4. Teslim edildi

Sipariş, uygun aşamalarda yönetici tarafından iptal edilebilir. İptal edilen siparişte bulunan ürün miktarları tekrar stoklara eklenir.

## Kullanılan Teknolojiler

- Python
- Flask
- Flask-SQLAlchemy
- SQLAlchemy
- Flask-Login
- Flask-WTF
- Flask-Migrate
- SQLite
- Jinja2
- HTML5
- CSS3
- JavaScript
- Bootstrap 5
- Chart.js

## Proje Yapısı

```text
b2c-ecommerce-portal/
│
├── app.py
├── config.py
├── seed.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── models/
│   ├── __init__.py
│   ├── user.py
│   ├── category.py
│   ├── product.py
│   ├── order.py
│   └── order_item.py
│
├── routes/
│   ├── auth.py
│   ├── shop.py
│   ├── cart.py
│   ├── orders.py
│   └── admin.py
│
├── templates/
│   ├── base.html
│   ├── home.html
│   ├── 404.html
│   ├── 500.html
│   │
│   ├── auth/
│   │   ├── login.html
│   │   └── register.html
│   │
│   ├── shop/
│   │   ├── index.html
│   │   ├── product_detail.html
│   │   ├── cart.html
│   │   └── checkout.html
│   │
│   ├── customer/
│   │   ├── orders.html
│   │   └── order_detail.html
│   │
│   └── admin/
│       ├── dashboard.html
│       ├── categories.html
│       ├── products.html
│       ├── product_form.html
│       ├── orders.html
│       └── order_detail.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   │
│   └── js/
│       └── app.js
│
└── instance/
    └── ecommerce.db
```

## Kurulum

Projeyi bilgisayarınıza indirin ve proje klasörüne geçin:

```bash
cd b2c-ecommerce-portal
```

Python sanal ortamını oluşturun:

```bash
python -m venv venv
```

Windows Komut İstemi üzerinde sanal ortamı etkinleştirin:

```bat
venv\Scripts\activate
```

Gerekli Python paketlerini yükleyin:

```bash
pip install -r requirements.txt
```

## Yönetici Hesabı Oluşturma

Yeni bir yönetici hesabı oluşturmak için aşağıdaki komutu çalıştırın:

```bash
flask --app app create-admin
```

Komut çalıştırıldığında yönetici adı, e-posta adresi ve şifre bilgileri terminal üzerinden istenir.

Şifrenin en az sekiz karakter olması gerekmektedir.

## Örnek Verileri Ekleme

Kategori, ürün, müşteri ve siparişlerden oluşan örnek verileri eklemek için aşağıdaki komutu çalıştırın:

```bash
python seed.py
```

Bu işlem mevcut kayıtları silmeden yalnızca eksik örnek kayıtları ekler.

## Uygulamayı Çalıştırma

Uygulamayı başlatmak için:

```bash
python app.py
```

Uygulama başlatıldıktan sonra aşağıdaki adres tarayıcıda açılır:

```text
http://127.0.0.1:5000
```

## Veritabanı

Projede SQLite veritabanı kullanılmaktadır. Veritabanı uygulama ilk kez çalıştırıldığında otomatik olarak oluşturulur.

Veritabanı dosyası `instance` klasöründe saklanır. `.gitignore` ayarları nedeniyle kullanıcı bilgileri ve yerel veritabanı GitHub deposuna yüklenmez.

## Güvenlik Özellikleri

- Kullanıcı şifreleri düz metin olarak saklanmaz.
- Şifreler güvenli biçimde özetlenerek veritabanına kaydedilir.
- Form işlemleri CSRF koruması altındadır.
- Yönetici sayfaları kullanıcı rolü kontrolüyle korunmaktadır.
- Yetkisiz kullanıcıların yönetici paneline erişimi engellenmektedir.
- Stok ve sipariş işlemleri sunucu tarafında doğrulanmaktadır.
- Yönetici ve müşteri işlemleri birbirinden ayrılmıştır.

## Ödeme Sistemi

Projede gerçek bir ödeme altyapısı kullanılmamaktadır. Sipariş oluşturma işlemi eğitim ve gösterim amacıyla hazırlanmış demo ödeme akışı üzerinden gerçekleştirilmektedir.

Uygulamada gerçek banka veya kart bilgileri alınmaz ve saklanmaz.

## Hata Sayfaları

Kullanıcı deneyimini iyileştirmek amacıyla aşağıdaki özel hata sayfaları hazırlanmıştır:

- `404` – Aranan sayfa bulunamadığında gösterilir.
- `500` – Sunucu tarafında beklenmeyen bir hata oluştuğunda gösterilir.

## Proje Durumu

Projenin müşteri hesabı, ürün kataloğu, dinamik filtreleme, sepet, sipariş, stok yönetimi ve yönetici paneli özellikleri tamamlanmıştır.

Uygulama staj projesi kapsamında full-stack web geliştirme yeteneklerini göstermek amacıyla hazırlanmıştır.

## Geliştirici

**Melek Ebrar Kaba**

Bilgisayar Mühendisliği