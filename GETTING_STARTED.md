# EdgeVision — Hızlı Başlangıç

## Docker ile çalıştır

Git, Python 3 ve Docker Compose gerekir. Docker'ın çalıştığından emin ol, sonra aşağıdaki komutları çalıştır.

```bash
git clone https://github.com/almina-nur/EdgeVision.git
cd EdgeVision
cp .env.example .env
# .env içinde EDGEVISION_POSTGRES_PASSWORD değerini ayarla
python download_models.py
docker compose up --build --wait
```

1. [Servis durumu](http://localhost:8000/health) adresini aç. Yanıtta `model_loaded` değeri `true` olmalı.
2. [Paneli](http://localhost:3000) aç. Yerel Compose kurulumu için varsayılan API anahtarı `edgevision-secret-key`. Kendi anahtarını kullanmak için Compose'u başlatmadan önce `EDGEVISION_API_KEY` değişkenini ayarla.
3. Panelde API anahtarını gir ve `assets/test_image.jpg` dosyasını yükle. İstek tamamlandığında sonuç panelini kontrol et.

Daha önce oluşturulmuş bir PostgreSQL birimine yeni parola veriyorsan mevcut veritabanı kullanıcısının parolası da aynı olmalı.

Servisleri durdurmak için `docker compose down` çalıştır. Servis adresleri ve yapılandırma seçenekleri için [README’deki hızlı başlangıç](README.md#-quick-start) bölümüne bak.

## Otomatik kontroller

[Python testleri](.github/workflows/ci.yml) ve [Docker Compose kontrolü](.github/workflows/compose.yml) GitHub Actions'ta çalışır. Compose kontrolü paneli, modelin hazır olmasını, bir örnek isteği, veritabanını ve izleme servislerini doğrular.
