"""
Générateur de données de démonstration réalistes
Utilisé pour tester l'interface sans accès réseau.
En production, fetch_ohlcv() utilise yfinance directement.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta


def generate_realistic_ohlcv(ticker: str, days: int = 180,
                               start_price: float = 100.0,
                               trend: float = 0.0003,
                               volatility: float = 0.015) -> pd.DataFrame:
    """Génère des données OHLCV réalistes avec tendance et bruit."""
    np.random.seed(hash(ticker) % 2**32)
    dates = pd.date_range(end=datetime.now(), periods=days, freq="B")

    prices = [start_price]
    for _ in range(days - 1):
        r = np.random.normal(trend, volatility)
        prices.append(prices[-1] * (1 + r))

    prices = np.array(prices)

    # OHLCV réaliste
    opens = prices * (1 + np.random.normal(0, 0.003, days))
    highs = np.maximum(opens, prices) * (1 + np.abs(np.random.normal(0, 0.008, days)))
    lows = np.minimum(opens, prices) * (1 - np.abs(np.random.normal(0, 0.008, days)))
    volumes = np.random.lognormal(15, 0.5, days).astype(int)

    df = pd.DataFrame({
        "Open": opens,
        "High": highs,
        "Low": lows,
        "Close": prices,
        "Volume": volumes,
    }, index=dates)
    df.index.name = "date"
    return df


# Profils réalistes pour les valeurs démo
DEMO_PROFILES = {
    "MC.PA":    {"name": "LVMH", "price": 680, "trend": 0.0004, "vol": 0.013},
    "OR.PA":    {"name": "L'Oréal", "price": 395, "trend": 0.0003, "vol": 0.011},
    "TTE.PA":   {"name": "TotalEnergies", "price": 58, "trend": 0.0001, "vol": 0.016},
    "SAN.PA":   {"name": "Sanofi", "price": 92, "trend": 0.0002, "vol": 0.010},
    "AI.PA":    {"name": "Air Liquide", "price": 168, "trend": 0.0003, "vol": 0.009},
    "AIR.PA":   {"name": "Airbus", "price": 155, "trend": 0.0005, "vol": 0.018},
    "BNP.PA":   {"name": "BNP Paribas", "price": 64, "trend": -0.0001, "vol": 0.014},
    "RNO.PA":   {"name": "Renault", "price": 42, "trend": -0.0002, "vol": 0.020},
    "SU.PA":    {"name": "Schneider Electric", "price": 210, "trend": 0.0005, "vol": 0.012},
    "DSY.PA":   {"name": "Dassault Systèmes", "price": 35, "trend": -0.0003, "vol": 0.017},
    "AAPL":     {"name": "Apple", "price": 185, "trend": 0.0004, "vol": 0.012},
    "MSFT":     {"name": "Microsoft", "price": 415, "trend": 0.0005, "vol": 0.011},
    "NVDA":     {"name": "Nvidia", "price": 875, "trend": 0.0009, "vol": 0.025},
    "AMZN":     {"name": "Amazon", "price": 182, "trend": 0.0004, "vol": 0.014},
    "GOOGL":    {"name": "Alphabet", "price": 175, "trend": 0.0003, "vol": 0.012},
    "META":     {"name": "Meta", "price": 510, "trend": 0.0006, "vol": 0.018},
    "TSLA":     {"name": "Tesla", "price": 175, "trend": -0.0002, "vol": 0.030},
    "JPM":      {"name": "JPMorgan", "price": 195, "trend": 0.0003, "vol": 0.010},
    "SAP.DE":   {"name": "SAP", "price": 185, "trend": 0.0004, "vol": 0.011},
    "ASML.AS":  {"name": "ASML", "price": 870, "trend": 0.0005, "vol": 0.016},
    "ALVG.DE":  {"name": "Allianz", "price": 270, "trend": 0.0003, "vol": 0.010},
    "BMW.DE":   {"name": "BMW", "price": 82, "trend": -0.0001, "vol": 0.014},
    "NOKIA.HE": {"name": "Nokia", "price": 3.8, "trend": -0.0003, "vol": 0.022},
    "IBE.MC":   {"name": "Iberdrola", "price": 12.5, "trend": 0.0003, "vol": 0.010},
    "PLTR":     {"name": "Palantir", "price": 22, "trend": 0.0006, "vol": 0.028},
    "CRWD":     {"name": "CrowdStrike", "price": 315, "trend": 0.0005, "vol": 0.020},
}

DEMO_FUNDAMENTALS = {
    "MC.PA":  {"pe_ratio": 24.5, "forward_pe": 21.0, "profit_margin": 0.22, "revenue_growth": 0.08,
               "roe": 0.25, "roa": 0.12, "debt_to_equity": 0.45, "current_ratio": 1.8,
               "ev_to_ebitda": 14.2, "beta": 0.85, "dividend_yield": 0.018, "market_cap": 340e9,
               "analyst_rating": "buy", "target_price": 760.0},
    "OR.PA":  {"pe_ratio": 32.1, "forward_pe": 28.5, "profit_margin": 0.19, "revenue_growth": 0.11,
               "roe": 0.22, "roa": 0.14, "debt_to_equity": 0.28, "current_ratio": 2.1,
               "ev_to_ebitda": 18.5, "beta": 0.72, "dividend_yield": 0.012, "market_cap": 210e9,
               "analyst_rating": "buy", "target_price": 440.0},
    "AAPL":   {"pe_ratio": 28.4, "forward_pe": 26.1, "profit_margin": 0.25, "revenue_growth": 0.06,
               "roe": 1.47, "roa": 0.29, "debt_to_equity": 1.85, "current_ratio": 0.99,
               "ev_to_ebitda": 21.3, "beta": 1.22, "dividend_yield": 0.005, "market_cap": 2900e9,
               "analyst_rating": "buy", "target_price": 210.0},
    "NVDA":   {"pe_ratio": 65.2, "forward_pe": 38.0, "profit_margin": 0.55, "revenue_growth": 1.22,
               "roe": 1.25, "roa": 0.60, "debt_to_equity": 0.44, "current_ratio": 4.17,
               "ev_to_ebitda": 48.5, "beta": 1.95, "dividend_yield": 0.0, "market_cap": 2200e9,
               "analyst_rating": "strong_buy", "target_price": 1050.0},
    "TSLA":   {"pe_ratio": 55.0, "forward_pe": 45.0, "profit_margin": 0.08, "revenue_growth": 0.15,
               "roe": 0.18, "roa": 0.09, "debt_to_equity": 0.20, "current_ratio": 1.73,
               "ev_to_ebitda": 35.0, "beta": 2.10, "dividend_yield": 0.0, "market_cap": 550e9,
               "analyst_rating": "hold", "target_price": 195.0},
}


def get_demo_ohlcv(ticker: str, period: str = "6mo") -> pd.DataFrame:
    """Retourne des données OHLCV de démo pour un ticker."""
    days_map = {"1mo": 22, "3mo": 66, "6mo": 130, "1y": 252, "2y": 504}
    days = days_map.get(period, 130)

    profile = DEMO_PROFILES.get(ticker, {
        "price": 100.0, "trend": 0.0002, "vol": 0.015
    })
    return generate_realistic_ohlcv(
        ticker, days=days,
        start_price=profile["price"],
        trend=profile["trend"],
        volatility=profile["vol"],
    )


def get_demo_fundamentals(ticker: str) -> dict:
    base = DEMO_FUNDAMENTALS.get(ticker, {})
    profile = DEMO_PROFILES.get(ticker, {})
    return {
        "ticker": ticker,
        "name": profile.get("name", ticker),
        "sector": "Technologie" if ticker in ["AAPL","MSFT","NVDA","GOOGL","META","SAP.DE"] else "Autres",
        "industry": "—",
        "currency": "EUR" if ticker.endswith(".PA") or ticker.endswith(".DE") else "USD",
        "exchange": "EPA" if ticker.endswith(".PA") else "XETRA" if ticker.endswith(".DE") else "NASDAQ",
        "fifty_two_week_high": profile.get("price", 100) * 1.25,
        "fifty_two_week_low": profile.get("price", 100) * 0.75,
        **base,
    }
