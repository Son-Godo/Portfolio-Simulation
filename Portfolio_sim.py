import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt

# === Assets definieren ===
tickers = {
    "EUWAX Gold II": "EWG2.SG",
    "SPDR ACWI IMI": "SPYI.DE",
    "iShares MSCI World Small Cap": "WSML.L",
    "Xtrackers Stoxx Europe 600": "XSX6.DE",
    "iShares $ Treasury 1-3y": "IBTS.L",
    "iShares € Govt 1-3y": "IBGS.SW",
    "iShares $ Treasury 20+y": "IDTL.L",
    "iShares € Govt 15-30y": "IBGL.L",
}

start_date = "2018-12-01"


# === Kurse abrufen und plotten ===
all_data = {}

for name, ticker in tickers.items():
    print(f"Lade {name} ({ticker})...")
    df = yf.Ticker(ticker).history(period="max")

    if df.empty:
        print(f"Keine Daten für {name}")
        continue

    # ab Startdatum filtern
    df = df[df.index >= start_date]

    if df.empty:
        print(f"Keine Daten ab 2019 für {name}")
        continue

    all_data[name] = df["Close"]

# In ein gemeinsames DataFrame
prices = pd.DataFrame(all_data)

# Monatsdaten
prices = prices.resample("ME").last()

# Gemeinsame Handelstage erzwingen
prices = prices.dropna(how="any")

# Normierung auf 100 zum Start
normalized = prices / prices.iloc[0] * 100

# Plot erzeugen
plt.figure(figsize=(14, 8))

for column in normalized.columns:
    plt.plot(normalized.index, normalized[column], label=column)

plt.title("Vergleich normierter Monatsendkurse")
plt.xlabel("Datum")
plt.ylabel("Indexierter Kurs (Start 2019 = 100)")
plt.grid(True)
plt.legend()


# --- Portfolio-Simulation ---

# Gewichte definieren
weights = {
    "EUWAX Gold II": 1/6,
    "SPDR ACWI IMI": 1/6,
    "iShares MSCI World Small Cap": 1/6,
    "Xtrackers Stoxx Europe 600": 1/6,
    "iShares $ Treasury 1-3y": 1/12,
    "iShares € Govt 1-3y": 1/12,
    "iShares $ Treasury 20+y": 1/12,
    "iShares € Govt 15-30y": 1/12,
}

# Gewichte checken
if not abs(sum(weights.values()) - 1.0) < 1e-6:
    raise ValueError("Die Portfolio-Gewichte müssen sich zu 1.0 summieren")
missing = set(normalized.columns) - set(weights.keys())
if missing:
    raise ValueError(f"Fehlende Gewichte für: {missing}")
portfolio = sum(
    normalized[asset] * weight
    for asset, weight in weights.items()
)

# Plot erzeugem
plt.figure(figsize=(14, 5))

plt.plot(portfolio.index, portfolio, color="black", linewidth=2, label="Portfolio")

plt.title("Portfolio-Performance, Buy & Hold)")
plt.xlabel("Datum")
plt.ylabel("Index")
plt.grid(True)
plt.legend()

# Alles plotten
plt.tight_layout()
plt.show()
