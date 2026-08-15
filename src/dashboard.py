import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path


# ============================================================
# 1. VERİYİ OKU
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "cleanThy.csv"

df = pd.read_csv(DATA_PATH)

df.columns = df.columns.str.strip()


# ============================================================
# 2. TARİH DÜZELTME
# ============================================================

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

for tr, en in turkish_months.items():
    df["Date"] = df["Date"].str.replace(tr, en, regex=False)

df["Date"] = pd.to_datetime(
    df["Date"].str.strip(),
    format="%d %B %Y"
)

df = df.sort_values("Date").reset_index(drop=True)


# ============================================================
# 3. GETİRİ VE TEKNİK GÖSTERGELER
# ============================================================

df["Daily Return"] = df["Last Price"].pct_change()

df["MA20"] = df["Last Price"].rolling(20).mean()
df["MA50"] = df["Last Price"].rolling(50).mean()
df["MA200"] = df["Last Price"].rolling(200).mean()

# ============================================================
# GOLDEN CROSS / DEATH CROSS
# ============================================================

# MA50'nin MA200'ü yukarı kesmesi = Golden Cross
df["Golden Cross"] = (
    (df["MA50"] > df["MA200"]) &
    (df["MA50"].shift(1) <= df["MA200"].shift(1))
)

# MA50'nin MA200'ü aşağı kesmesi = Death Cross
df["Death Cross"] = (
    (df["MA50"] < df["MA200"]) &
    (df["MA50"].shift(1) >= df["MA200"].shift(1))
)

# 20 günlük ortalama işlem hacmi
df["Volume MA20"] = df["Volume"].rolling(20).mean()

# 30 günlük yıllıklandırılmış volatilite
df["Volatility"] = (
    df["Daily Return"]
    .rolling(30)
    .std()
    * (252 ** 0.5)
    * 100
)

# Running Maximum
df["Running Max"] = df["Last Price"].cummax()

# Drawdown
df["Drawdown"] = (
    (df["Last Price"] / df["Running Max"]) - 1
) * 100


# ============================================================
# 4. YILLIK GETİRİLER
# ============================================================

yearly_returns = (
    df.groupby(df["Date"].dt.year)["Last Price"]
    .agg(["first", "last"])
)

yearly_returns["Return"] = (
    (yearly_returns["last"] / yearly_returns["first"]) - 1
) * 100


# ============================================================
# 5. RİSK / GETİRİ METRİKLERİ
# ============================================================

last_price = df["Last Price"].iloc[-1]

avg_daily_return = df["Daily Return"].mean() * 100

annualized_return = (
    (df["Last Price"].iloc[-1] / df["Last Price"].iloc[0])
    ** (252 / (len(df) - 1))
    - 1
) * 100

annualized_volatility = (
    df["Daily Return"].std()
    * (252 ** 0.5)
    * 100
)

maximum_drawdown = df["Drawdown"].min()

# Risk-free rate = 0 varsayımı
sharpe_ratio = (
    df["Daily Return"].mean()
    / df["Daily Return"].std()
) * (252 ** 0.5)

total_return = (
    (df["Last Price"].iloc[-1] / df["Last Price"].iloc[0]) - 1
) * 100

average_volume = df["Volume"].mean() / 1_000_000

best_year = yearly_returns["Return"].idxmax()
best_year_return = yearly_returns["Return"].max()

worst_year = yearly_returns["Return"].idxmin()
worst_year_return = yearly_returns["Return"].min()

# ============================================================
# TEKNİK SİNYAL ÖZETİ
# ============================================================

golden_cross_count = int(df["Golden Cross"].sum())
death_cross_count = int(df["Death Cross"].sum())

# Son Golden Cross
golden_dates = df.loc[df["Golden Cross"], "Date"]

if len(golden_dates) > 0:
    last_golden_cross = golden_dates.iloc[-1]
    last_golden_text = last_golden_cross.strftime("%d.%m.%Y")
else:
    last_golden_text = "Yok"

# Son Death Cross
death_dates = df.loc[df["Death Cross"], "Date"]

if len(death_dates) > 0:
    last_death_cross = death_dates.iloc[-1]
    last_death_text = last_death_cross.strftime("%d.%m.%Y")
else:
    last_death_text = "Yok"

# Mevcut trend
if df["MA50"].iloc[-1] > df["MA200"].iloc[-1]:
    current_trend = "POZİTİF"
else:
    current_trend = "NEGATİF"

# ============================================================
# EK RİSK METRİKLERİ
# ============================================================

# %95 Historical VaR
var_95 = df["Daily Return"].quantile(0.05) * 100

# Calmar Ratio
calmar_ratio = annualized_return / abs(maximum_drawdown)

# Downside deviation
downside_returns = df["Daily Return"][
    df["Daily Return"] < 0
]

downside_deviation = downside_returns.std()

# Sortino Ratio
sortino_ratio = (
    df["Daily Return"].mean() / downside_deviation
) * (252 ** 0.5)

# ============================================================
# 6. DASHBOARD
# ============================================================

fig = plt.figure(
    figsize=(18, 13),
    facecolor="white"
)

fig.suptitle(
    "THYAO Finansal Analiz Dashboard",
    fontsize=24,
    fontweight="bold",
    y=0.985
)

# Veri dönemi
fig.text(
    0.5,
    0.955,
    f"Veri Dönemi: "
    f"{df['Date'].min().strftime('%d.%m.%Y')} - "
    f"{df['Date'].max().strftime('%d.%m.%Y')}",
    ha="center",
    fontsize=10
)

# ============================================================
# GOLDEN CROSS / DEATH CROSS PERFORMANS ANALİZİ
# ============================================================

# 20 ve 60 günlük ileriye dönük getiriler
df["Return 20D"] = (
    df["Last Price"].shift(-20) / df["Last Price"] - 1
) * 100

df["Return 60D"] = (
    df["Last Price"].shift(-60) / df["Last Price"] - 1
) * 100


# Golden Cross sonrası performans
golden_20d = df.loc[
    df["Golden Cross"],
    "Return 20D"
].dropna()

golden_60d = df.loc[
    df["Golden Cross"],
    "Return 60D"
].dropna()


# Death Cross sonrası performans
death_20d = df.loc[
    df["Death Cross"],
    "Return 20D"
].dropna()

death_60d = df.loc[
    df["Death Cross"],
    "Return 60D"
].dropna()


# Ortalama performanslar
golden_avg_20d = golden_20d.mean()
golden_avg_60d = golden_60d.mean()

death_avg_20d = death_20d.mean()
death_avg_60d = death_60d.mean()


# Sinyal sayıları
golden_count = len(golden_20d)
death_count = len(death_20d)

# ============================================================
# 7. KPI KARTLARI
# ============================================================

kpi_positions = [
    [0.02, 0.86, 0.13, 0.065],
    [0.16, 0.86, 0.13, 0.065],
    [0.30, 0.86, 0.13, 0.065],
    [0.44, 0.86, 0.13, 0.065],
    [0.58, 0.86, 0.13, 0.065],
    [0.72, 0.86, 0.13, 0.065],
    [0.86, 0.86, 0.13, 0.065],
]

kpi_data = [
    ("Son Fiyat", f"{last_price:.2f} TL"),
    ("Ort. Günlük Getiri", f"{avg_daily_return:.3f}%"),
    ("Yıllıklandırılmış Volatilite",
     f"{annualized_volatility:.2f}%"),
    ("Maximum Drawdown",
     f"{maximum_drawdown:.2f}%"),
    ("Sharpe Ratio",
     f"{sharpe_ratio:.2f}"),
    ("VaR %95",
     f"{var_95:.2f}%"),
    ("Sortino Ratio",
     f"{sortino_ratio:.2f}"),
]

for position, (title, value) in zip(
    kpi_positions,
    kpi_data
):

    ax = fig.add_axes(position)

    ax.set_xticks([])
    ax.set_yticks([])

    for spine in ax.spines.values():
        spine.set_linewidth(1.5)

    ax.text(
        0.5,
        0.65,
        title,
        ha="center",
        va="center",
        fontsize=11,
        fontweight="bold"
    )

    ax.text(
        0.5,
        0.28,
        value,
        ha="center",
        va="center",
        fontsize=16,
        fontweight="bold"
    )


# ============================================================
# 8. FİYAT + HAREKETLİ ORTALAMALAR
# ============================================================

ax1 = fig.add_axes(
    [0.05, 0.55, 0.55, 0.24]
)

ax1.plot(
    df["Date"],
    df["Last Price"],
    label="THYAO Fiyat",
    linewidth=1.5
)

ax1.plot(
    df["Date"],
    df["MA20"],
    label="MA20",
    linewidth=1.2
)

ax1.plot(
    df["Date"],
    df["MA50"],
    label="MA50",
    linewidth=1.2
)

ax1.plot(
    df["Date"],
    df["MA200"],
    label="MA200",
    linewidth=1.2
)

# ============================================================
# GOLDEN CROSS / DEATH CROSS SİNYALLERİ
# ============================================================

# Golden Cross noktaları
golden_crosses = df[df["Golden Cross"]]

ax1.scatter(
    golden_crosses["Date"],
    golden_crosses["Last Price"],
    marker="^",
    s=80,
    label="Golden Cross"
)

# Death Cross noktaları
death_crosses = df[df["Death Cross"]]

ax1.scatter(
    death_crosses["Date"],
    death_crosses["Last Price"],
    marker="v",
    s=80,
    label="Death Cross"
)

ax1.set_title(
    "THYAO Fiyat ve Hareketli Ortalamalar",
    fontsize=14,
    fontweight="bold"
)

ax1.set_xlabel("Tarih")
ax1.set_ylabel("Fiyat (TL)")

ax1.grid(alpha=0.3)

ax1.legend()


# ============================================================
# 9. YILLIK GETİRİLER
# ============================================================

ax2 = fig.add_axes(
    [0.65, 0.55, 0.30, 0.24]
)

ax2.bar(
    yearly_returns.index.astype(str),
    yearly_returns["Return"]
)

ax2.axhline(
    0,
    linewidth=1
)

ax2.set_title(
    "Yıllık Getiriler",
    fontsize=14,
    fontweight="bold"
)

ax2.set_xlabel("Yıl")
ax2.set_ylabel("Getiri (%)")

ax2.grid(
    axis="y",
    alpha=0.3
)


# ============================================================
# 10. İŞLEM HACMİ
# ============================================================

ax3 = fig.add_axes(
    [0.05, 0.31, 0.42, 0.20]
)

ax3.plot(
    df["Date"],
    df["Volume"] / 1_000_000,
    label="Günlük Hacim",
    linewidth=1
)

ax3.plot(
    df["Date"],
    df["Volume MA20"] / 1_000_000,
    label="20 Günlük Ortalama",
    linewidth=1.5
)

ax3.set_title(
    "THYAO İşlem Hacmi",
    fontsize=14,
    fontweight="bold"
)

ax3.set_xlabel("Tarih")
ax3.set_ylabel("Hacim (Milyon)")

ax3.grid(alpha=0.3)

ax3.legend()


# ============================================================
# 11. VOLATİLİTE
# ============================================================

ax4 = fig.add_axes(
    [0.53, 0.31, 0.42, 0.20]
)

ax4.plot(
    df["Date"],
    df["Volatility"],
    linewidth=1.5
)

ax4.set_title(
    "30 Günlük Yıllıklandırılmış Volatilite",
    fontsize=14,
    fontweight="bold"
)

ax4.set_xlabel("Tarih")
ax4.set_ylabel("Volatilite (%)")

ax4.grid(alpha=0.3)


# ============================================================
# 12. DRAWDOWN
# ============================================================

ax5 = fig.add_axes(
    [0.05, 0.06, 0.42, 0.20]
)

ax5.plot(
    df["Date"],
    df["Drawdown"],
    linewidth=1.5
)

ax5.axhline(
    0,
    linewidth=1
)

ax5.set_title(
    "THYAO Maximum Drawdown",
    fontsize=14,
    fontweight="bold"
)

ax5.set_xlabel("Tarih")
ax5.set_ylabel("Drawdown (%)")

ax5.grid(alpha=0.3)


# ============================================================
# 13. PERFORMANS ÖZETİ
# ============================================================

ax6 = fig.add_axes(
    [0.53, 0.04, 0.42, 0.22]
)

ax6.axis("off")

summary_text = (
    f"PERFORMANS ÖZETİ\n\n"
    f"Toplam Getiri: {total_return:.2f}%\n"
    f"Yıllıklandırılmış Getiri: {annualized_return:.2f}%\n"
    f"Sharpe Ratio: {sharpe_ratio:.2f}\n"
    f"Sortino Ratio: {sortino_ratio:.2f}\n"
    f"Calmar Ratio: {calmar_ratio:.2f}\n"
    f"%95 VaR: {var_95:.2f}%\n"
    f"Ortalama İşlem Hacmi: {average_volume:.2f} Milyon\n\n"

    f"En İyi Yıl: {best_year} ({best_year_return:.2f}%)\n"
    f"En Kötü Yıl: {worst_year} ({worst_year_return:.2f}%)\n\n"

    f"TEKNİK SİNYAL ANALİZİ\n\n"
    f"Golden Cross: {golden_count} adet\n"
    f"Golden Cross 20G Ort. Getiri: {golden_avg_20d:.2f}%\n"
    f"Golden Cross 60G Ort. Getiri: {golden_avg_60d:.2f}%\n\n"

    f"Death Cross: {death_count} adet\n"
    f"Death Cross 20G Ort. Getiri: {death_avg_20d:.2f}%\n"
    f"Death Cross 60G Ort. Getiri: {death_avg_60d:.2f}%\n\n"

    f"Son Golden Cross: {last_golden_text}\n"
    f"Son Death Cross: {last_death_text}\n"
    f"Mevcut Trend: {current_trend}"
)

ax6.text(
    0.5,
    0.50,
    summary_text,
    ha="center",
    va="center",
    fontsize=10.5,
    fontweight="bold",
    linespacing=1.4
)


# ============================================================
# 14. GÖSTER
# ============================================================

plt.show()