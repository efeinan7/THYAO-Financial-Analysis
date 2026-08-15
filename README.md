# THYAO Financial Analysis Dashboard

THYAO (Türk Hava Yolları) hisse senedinin tarihsel fiyat hareketlerini, teknik göstergelerini, getiri performansını ve risk metriklerini analiz etmek amacıyla geliştirilmiş Python tabanlı finansal analiz projesidir.

## Proje Amacı

Bu projenin amacı, THYAO'nun tarihsel piyasa verilerini kullanarak:

- Fiyat performansını analiz etmek
- Teknik göstergeleri hesaplamak
- Risk ve getiri metriklerini ölçmek
- Alım/satım sinyallerini incelemek
- Sonuçları tek bir finansal analiz dashboard'unda görselleştirmek

ve finansal veri analizi konusunda uygulanabilir bir çalışma ortaya koymaktır.

---

## Kullanılan Teknolojiler

- Python
- Pandas
- NumPy
- Matplotlib

---

## Analizler

### Fiyat Analizi

Projede THYAO'nun tarihsel fiyat hareketleri analiz edilmektedir.

Hesaplanan hareketli ortalamalar:

- MA20
- MA50
- MA200

Bu göstergeler fiyatın kısa, orta ve uzun vadeli trendini incelemek amacıyla kullanılmaktadır.

---

### Golden Cross & Death Cross

MA50 ve MA200 kullanılarak teknik trend sinyalleri oluşturulmuştur.

**Golden Cross**

MA50'nin MA200'ü yukarı yönlü kesmesi.

**Death Cross**

MA50'nin MA200'ü aşağı yönlü kesmesi.

Bu sinyaller grafik üzerinde gösterilmekte ve sinyallerin geçmiş dönemlerdeki performansı ayrıca analiz edilmektedir.

---

## Risk Metrikleri

Projede aşağıdaki finansal risk metrikleri hesaplanmaktadır:

- Annualized Volatility
- Maximum Drawdown
- Historical VaR (%95)
- Sharpe Ratio
- Sortino Ratio
- Calmar Ratio

Bu metrikler sayesinde THYAO'nun yalnızca getirisi değil, bu getirinin beraberinde getirdiği risk de değerlendirilmektedir.

---

## Performans Analizi

Dashboard içerisinde:

- Toplam Getiri
- Yıllıklandırılmış Getiri
- En İyi Yıl
- En Kötü Yıl
- Ortalama İşlem Hacmi

hesaplanmaktadır.

Ayrıca Golden Cross ve Death Cross sinyallerinden sonra:

- 20 günlük performans
- 60 günlük performans

incelenmektedir.

---

## Dashboard

Dashboard aşağıdaki analizleri tek bir ekranda sunmaktadır:

1. KPI kartları
2. THYAO fiyat grafiği
3. MA20 / MA50 / MA200
4. Golden Cross / Death Cross sinyalleri
5. Yıllık getiriler
6. İşlem hacmi
7. Volatilite
8. Drawdown
9. Performans özeti
10. Teknik sinyal özeti

---

## Proje Yapısı

```text
THYAO-Financial-Analysis/
│
├── data/
│   └── cleanThy.csv
│
├── src/
│   └── dashboard.py
│
├── README.md
│
└── requirements.txt