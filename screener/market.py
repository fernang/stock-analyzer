"""
État du marché par zone : une note de 0 à 100, moyenne simple de cinq signaux.

  Tendance               l'indice face à ses moyennes 50 et 200 jours
  Participation          part des valeurs au-dessus de leur moyenne 200 jours
  Nervosité              niveau du VIX et écart à sa moyenne 50 jours
  Crédit                 obligations risquées (HYG) face aux obligations d'État (IEF)
  Plus hauts / plus bas  valeurs au plus haut d'un an contre valeurs au plus bas

Chaque signal est une série quotidienne : on en déduit l'évolution récente et on
peut vérifier après coup ce que la note valait (evaluate_state).
La note décrit le présent, elle ne prédit pas la suite.
"""

import logging
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import yfinance as yf

from config.universe import CAC40, EURO_STOXX50, NASDAQ100_TECH, SP500_TOP
from data.fetcher import fetch_ohlcv

logger = logging.getLogger(__name__)

VIX, RISKY_BONDS, SAFE_BONDS = "^VIX", "HYG", "IEF"
_BIG_TECH = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA", "AVGO", "AMD",
             "NFLX", "INTC", "QCOM", "ADBE", "TXN", "PYPL", "CRM", "ORCL"]

# zone : (indice Yahoo, nom de l'indice, valeurs servant à mesurer la participation)
ZONES = {
    "Europe":     ("^STOXX50E", "Euro Stoxx 50", list(EURO_STOXX50)),
    "France":     ("^FCHI", "CAC 40", list(CAC40)),
    "États-Unis": ("^GSPC", "S&P 500", list(SP500_TOP)),
    "Tech US":    ("^NDX", "Nasdaq 100", list(NASDAQ100_TECH) + _BIG_TECH),
}
SIGNALS = ["Tendance", "Participation", "Nervosité", "Crédit", "Plus hauts / plus bas"]
WEEK = 5   # séances


def status(score) -> str:
    if pd.isna(score): return "Inconnu"
    if score >= 60:    return "Favorable"
    if score >= 40:    return "Mitigé"
    return "Dégradé"


def _scale(series, worst, best):
    """Ramène linéairement une mesure sur 0-100 : worst → 0, best → 100."""
    return ((series - worst) / (best - worst) * 100).clip(0, 100)


def compute_history(index: pd.Series, stocks: pd.DataFrame, vix, risky, safe) -> pd.DataFrame:
    """Signaux (0-100), mesures brutes et note globale, jour par jour, sur les dates de l'indice."""
    days  = index.index
    ema   = lambda s, n: s.ewm(span=n, adjust=False, min_periods=n).mean()
    align = lambda s: s.reindex(s.index.union(days)).ffill(limit=5).reindex(days)
    out   = pd.DataFrame(index=days)

    e50, e200 = ema(index, 50), ema(index, 200)
    trend = 40 * (index > e50) + 40 * (index > e200) + 20 * (e50 > e200)
    out["Tendance"] = trend.where(e200.notna())
    out["gap200"]   = (index / e200 - 1) * 100

    if stocks is not None and not stocks.empty:
        stocks = align(stocks)
        e = ema(stocks, 200)
        known = (e.notna() & stocks.notna()).sum(axis=1)
        enough = known >= max(8, stocks.shape[1] / 2)
        out["above200"] = ((stocks > e).sum(axis=1) / known * 100).where(enough)
        out["Participation"] = _scale(out["above200"], 20, 80)

        year = stocks.rolling(252, min_periods=200)
        fresh = lambda hit: hit.rolling(WEEK).max().sum(axis=1).where(enough)
        out["highs"] = fresh((stocks >= year.max()).astype(float))
        out["lows"]  = fresh((stocks <= year.min()).astype(float))
        total = out["highs"] + out["lows"]
        out["Plus hauts / plus bas"] = (out["highs"] / total * 100).where(total > 0, 50).where(enough)

    if vix is not None:
        level = align(vix)
        ratio = align(vix / vix.rolling(50).mean())
        out["vix"] = level
        out["Nervosité"] = (_scale(level, 32, 12) + _scale(ratio, 1.3, 0.8)) / 2

    if risky is not None and safe is not None:
        ratio = (risky / safe).dropna()
        out["credit"] = align((ratio / ratio.rolling(50).mean() - 1) * 100)
        out["Crédit"] = _scale(out["credit"], -2, 2)

    out = out.reindex(columns=[*out.columns, *[s for s in SIGNALS if s not in out]])
    # Au moins 3 signaux connus sur 5, sinon pas de note
    out["score"] = out[SIGNALS].mean(axis=1).where(out[SIGNALS].notna().sum(axis=1) >= 3)
    return out


def _describe(row, index_name) -> dict:
    n = lambda key: row.get(key)
    has = lambda *keys: all(pd.notna(n(k)) for k in keys)
    return {
        "Tendance": f"{index_name} {n('gap200'):+.1f} % vs moyenne 200 j" if has("gap200") else "Indisponible",
        "Participation": f"{n('above200'):.0f} % au-dessus de leur moyenne 200 j" if has("above200") else "Indisponible",
        "Nervosité": f"VIX à {n('vix'):.0f}" if has("vix") else "Indisponible",
        "Crédit": ("Indisponible" if not has("credit") else "Prêteurs confiants" if row["Crédit"] >= 60
                   else "Prêteurs neutres" if row["Crédit"] >= 40 else "Prêteurs méfiants"),
        "Plus hauts / plus bas": f"{n('highs'):.0f} contre {n('lows'):.0f}" if has("highs", "lows") else "Indisponible",
    }


def summarize(history: pd.DataFrame, index_name: str) -> dict | None:
    """Dernier état, évolution sur une semaine et signaux qui ont changé de camp."""
    known = history.dropna(subset=["score"])
    if len(known) <= WEEK:
        return None
    now, before = known.iloc[-1], known.iloc[-1 - WEEK]
    texts = _describe(now, index_name)
    return {
        "date":    known.index[-1],
        "score":   round(now["score"]),
        "status":  status(now["score"]),
        "delta":   round(now["score"]) - round(before["score"]),
        "spark":   known["score"].iloc[-60:].round(1).tolist(),
        "signals": [{"name": s, "status": status(now[s]), "text": texts[s]} for s in SIGNALS],
        "changes": [f"{s} : {status(before[s]).lower()} → {status(now[s]).lower()}" for s in SIGNALS
                    if status(before[s]) != status(now[s]) and "Inconnu" not in (status(before[s]), status(now[s]))],
    }


def market_states() -> dict:
    """{zone: résumé} ; une zone dont l'indice est indisponible vaut None."""
    tickers = {VIX, RISKY_BONDS, SAFE_BONDS}
    for index, _, stocks in ZONES.values():
        tickers |= {index, *stocks}
    with ThreadPoolExecutor(max_workers=8) as executor:
        frames = dict(zip(tickers, executor.map(fetch_ohlcv, tickers)))
    close = {t: df["Close"] for t, df in frames.items() if df is not None and len(df) > 60}

    states = {}
    for zone, (index, name, stocks) in ZONES.items():
        if index not in close:
            states[zone] = None
            continue
        held = {t: close[t] for t in stocks if t in close}
        states[zone] = summarize(compute_history(
            close[index], pd.DataFrame(held), close.get(VIX), close.get(RISKY_BONDS), close.get(SAFE_BONDS)), name)
    return states


def evaluate_state(zone: str, horizon: int = 20, years: int = 10) -> dict:
    """Que s'est-il passé dans les `horizon` séances suivant chaque état, sur `years` ans ?"""
    index, name, stocks = ZONES[zone]
    tickers = [index, VIX, RISKY_BONDS, SAFE_BONDS, *stocks]
    try:
        data = yf.download(tickers, period=f"{years}y", auto_adjust=True, progress=False)["Close"]
    except Exception as e:
        logger.warning(f"Historique {zone} indisponible : {e}")
        return {"error": "Yahoo Finance ne répond pas. Réessaie dans quelques minutes."}
    get = lambda t: data[t].dropna() if t in data and data[t].notna().sum() > 300 else None
    price = get(index)
    if price is None:
        return {"error": f"Historique de l'indice {name} indisponible."}

    held = [t for t in stocks if t in data]
    history = compute_history(price, data[held], get(VIX), get(RISKY_BONDS), get(SAFE_BONDS))
    # Pire creux à venir : minimum des `horizon` prochaines clôtures
    worst = price[::-1].rolling(horizon).min()[::-1].shift(-1)
    df = pd.DataFrame({
        "status": history["score"].map(status), "score": history["score"],
        "ret": (price.shift(-horizon) / price - 1) * 100, "worst": (worst / price - 1).clip(upper=0) * 100,
    }).dropna()
    if len(df) < 250:
        return {"error": "Historique insuffisant pour conclure."}
    rows = []
    for label in ["Favorable", "Mitigé", "Dégradé"]:
        g = df[df["status"] == label]
        if len(g):
            episodes = int((df["status"].eq(label) & df["status"].shift().ne(label)).sum())
            rows.append({"status": label, "share": len(g) / len(df), "episodes": episodes,
                         "ret": g["ret"].mean(), "win": (g["ret"] > 0).mean(), "worst": g["worst"].mean()})
    return {"rows": rows, "index": name, "horizon": horizon,
            "start": f"{df.index[0]:%m/%Y}", "end": f"{df.index[-1]:%m/%Y}"}
