import pandas as pd
import matplotlib.pyplot as plt

# ==========================================
# 1. DATASET'İ YÜKLE
# ==========================================

df = pd.read_csv("data/cleanThy.csv")


# ==========================================
# 2. KOLON İSİMLERİNİ TEMİZLE
# ==========================================

df.columns = df.columns.str.strip()


# ==========================================
# 3. TÜRKÇE AYLARI İNGİLİZCEYE ÇEVİR
# ==========================================

turkish_months = {
    "Ocak": "January",
    "Şubat": "February",
    "Mart": "March",
    "Nisan": "April",
    "Mayıs": "May",
    "Haziran": "June",
    "Temmuz": "July",
    "Ağustos": "August",
    "Eylül": "September",
    "Ekim": "October",
    "Kasım": "November",
    "Aralık": "December"
}

for turkish, english in turkish_months.items():
    df["Date"] = df["Date"].str.replace(
        turkish,
        english,
        regex=False
    )

df["Date"] = df["Date"].str.strip()


# ==========================================
# 4. DATE KOLONUNU DATETIME'A ÇEVİR
# ==========================================

df["Date"] = pd.to_datetime(
    df["Date"],
    format="%d %B %Y"
)


# ==========================================
# 5. TARİHE GÖRE SIRALA
# ==========================================

df = df.sort_values("Date").reset_index(drop=True)


# ==========================================
# 6. TEMEL BİLGİLER
# ==========================================

print("DATASET BOYUTU")
print(df.shape)

print("\nKOLONLAR")
print(df.columns.tolist())

print("\nİLK 5 SATIR")
print(df.head())


# ==========================================
# 7. TARİH ARALIĞI
# ==========================================

print("\nTARİH ARALIĞI")
print("İlk tarih:", df["Date"].min())
print("Son tarih:", df["Date"].max())


# ==========================================
# 8. VERİ TİPLERİ
# ==========================================

print("\nVERİ TİPLERİ")
print(df.dtypes)


# ==========================================
# 9. EKSİK DEĞERLER
# ==========================================

print("\nEKSİK DEĞERLER")
print(df.isnull().sum())


# ==========================================
# 10. DUPLICATE KONTROLÜ
# ==========================================

print("\nDUPLICATE KAYIT SAYISI")
print(df.duplicated().sum())


# ==========================================
# 11. İSTATİSTİKSEL ÖZET
# ==========================================

print("\nİSTATİSTİKSEL ÖZET")
print(df.describe())


# ==========================================
# 12. DAILY RETURN
# ==========================================

df["Daily Return"] = df["Last Price"].pct_change()

df = df.dropna(subset=["Daily Return"])


# ==========================================
# 13. DAILY RETURN İSTATİSTİKLERİ
# ==========================================

print("\nDAILY RETURN İSTATİSTİKLERİ")

print(
    "Ortalama günlük getiri:",
    df["Daily Return"].mean()
)

print(
    "Minimum günlük getiri:",
    df["Daily Return"].min()
)

print(
    "Maksimum günlük getiri:",
    df["Daily Return"].max()
)

print(
    "Günlük getiri standart sapması:",
    df["Daily Return"].std()
)


# ==========================================
# 14. YEAR VE MONTH KOLONLARI
# ==========================================

df["Year"] = df["Date"].dt.year
df["Month"] = df["Date"].dt.month


# ==========================================
# 15. YILLIK PERFORMANS
# ==========================================

yearly_return = (
    df.groupby("Year")["Daily Return"]
    .apply(lambda x: (1 + x).prod() - 1)
)

print("\nYILLIK GETİRİLER")

for year, return_value in yearly_return.items():
    print(f"{year}: {return_value:.2%}")


# ==========================================
# 16. HAREKETLİ ORTALAMALAR
# ==========================================

df["MA20"] = (
    df["Last Price"]
    .rolling(window=20)
    .mean()
)

df["MA50"] = (
    df["Last Price"]
    .rolling(window=50)
    .mean()
)

df["MA200"] = (
    df["Last Price"]
    .rolling(window=200)
    .mean()
)


# ==========================================
# 17. FİYAT + HAREKETLİ ORTALAMALAR GRAFİĞİ
# ==========================================

plt.figure(figsize=(14, 6))

plt.plot(
    df["Date"],
    df["Last Price"],
    label="THYAO Fiyat"
)

plt.plot(
    df["Date"],
    df["MA20"],
    label="MA20"
)

plt.plot(
    df["Date"],
    df["MA50"],
    label="MA50"
)

plt.plot(
    df["Date"],
    df["MA200"],
    label="MA200"
)

plt.title(
    "THYAO Fiyat ve Hareketli Ortalamalar"
)

plt.xlabel("Tarih")
plt.ylabel("Fiyat")

plt.legend()

plt.grid(
    True,
    alpha=0.3
)

plt.tight_layout()

plt.show()

# ==========================================
# 18. YILLIK GETİRİ GRAFİĞİ
# ==========================================

plt.figure(figsize=(12, 6))

plt.bar(
    yearly_return.index.astype(str),
    yearly_return.values * 100
)

plt.axhline(
    0,
    linewidth=1
)

plt.title("THYAO Yıllık Getiriler (2013-2019)")
plt.xlabel("Yıl")
plt.ylabel("Getiri (%)")

plt.grid(
    axis="y",
    alpha=0.3
)

plt.tight_layout()

plt.show()

# ==========================================
# 19. 30 GÜNLÜK ROLLING VOLATILITY
# ==========================================

df["Volatility_30D"] = (
    df["Daily Return"]
    .rolling(window=30)
    .std()
)


# Yıllıklandırılmış volatilite
df["Annualized_Volatility"] = (
    df["Volatility_30D"] * (252 ** 0.5)
)


# ==========================================
# 20. VOLATİLİTE GRAFİĞİ
# ==========================================

plt.figure(figsize=(14, 6))

plt.plot(
    df["Date"],
    df["Annualized_Volatility"] * 100,
    label="30 Günlük Yıllıklandırılmış Volatilite"
)

plt.title(
    "THYAO 30 Günlük Yıllıklandırılmış Volatilite"
)

plt.xlabel("Tarih")
plt.ylabel("Volatilite (%)")

plt.legend()

plt.grid(
    True,
    alpha=0.3
)

plt.tight_layout()

plt.show()

# ==========================================
# 21. MAXIMUM DRAWDOWN
# ==========================================

df["Running_Max"] = df["Last Price"].cummax()

df["Drawdown"] = (
    df["Last Price"] / df["Running_Max"]
) - 1


maximum_drawdown = df["Drawdown"].min()

print("\nMAXIMUM DRAWDOWN")
print(
    f"Maximum Drawdown: {maximum_drawdown:.2%}"
)


# ==========================================
# 22. DRAWDOWN GRAFİĞİ
# ==========================================

plt.figure(figsize=(14, 6))

plt.plot(
    df["Date"],
    df["Drawdown"] * 100
)

plt.axhline(
    0,
    linewidth=1
)

plt.title("THYAO Maximum Drawdown Analizi")

plt.xlabel("Tarih")
plt.ylabel("Drawdown (%)")

plt.grid(
    True,
    alpha=0.3
)

plt.tight_layout()

plt.show()

# ==========================================
# 23. İŞLEM HACMİ ANALİZİ
# ==========================================

plt.figure(figsize=(14, 6))

plt.plot(
    df["Date"],
    df["Volume"] / 1_000_000
)

plt.title("THYAO Günlük İşlem Hacmi")

plt.xlabel("Tarih")
plt.ylabel("İşlem Hacmi (Milyon)")

plt.grid(
    True,
    alpha=0.3
)

plt.tight_layout()

plt.show()


# ==========================================
# 24. HACİM İSTATİSTİKLERİ
# ==========================================

print("\nİŞLEM HACMİ ANALİZİ")

print(
    f"Ortalama hacim: "
    f"{df['Volume'].mean():,.0f}"
)

print(
    f"Minimum hacim: "
    f"{df['Volume'].min():,.0f}"
)

print(
    f"Maksimum hacim: "
    f"{df['Volume'].max():,.0f}"
)


# En yüksek hacimli 10 gün
top_volume = df.nlargest(10, "Volume")[
    ["Date", "Last Price", "Volume"]
]

print("\nEN YÜKSEK HACİMLİ 10 GÜN")
print(top_volume.to_string(index=False))

# ==========================================
# 25. HACİM - GETİRİ İLİŞKİSİ
# ==========================================

volume_return_corr = df["Volume"].corr(
    df["Daily Return"].abs()
)

print("\nHACİM - GETİRİ İLİŞKİSİ")

print(
    f"Hacim ile mutlak günlük getiri korelasyonu: "
    f"{volume_return_corr:.4f}"
)


# ==========================================
# 26. HACİM VE MUTLAK GETİRİ GRAFİĞİ
# ==========================================

plt.figure(figsize=(10, 6))

plt.scatter(
    df["Volume"] / 1_000_000,
    df["Daily Return"].abs() * 100,
    alpha=0.4
)

plt.title(
    "THYAO İşlem Hacmi ve Günlük Fiyat Hareketi"
)

plt.xlabel("İşlem Hacmi (Milyon)")
plt.ylabel("Mutlak Günlük Getiri (%)")

plt.grid(
    True,
    alpha=0.3
)

plt.tight_layout()

plt.show()