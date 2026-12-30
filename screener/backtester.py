"""
Évaluation des scores : prédisent-ils le classement des rendements à venir ?

À plusieurs dates passées, on calcule les scores avec les seules données connues ce
jour-là, puis on mesure la corrélation de rang (Spearman) entre score et rendement à
J+N. On retient la moyenne sur toutes les dates : une date isolée ne prouve rien.

Les fondamentaux sont exclus : seule leur valeur actuelle est connue, les utiliser
dans le passé reviendrait à tricher.
"""

import logging
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd

from data.fetcher import fetch_ohlcv
from indicators.engine import (
    compute_all_indicators, compute_trend_score, compute_candle_score,
    compute_anticipation_score, compute_rebound_score,
)

logger = logging.getLogger(__name__)

SCORERS = {
    "tendance":     compute_trend_score,
    "bougies":      compute_candle_score,
    "anticipation": compute_anticipation_score,
    "rebond":       compute_rebound_score,
}


def _backtest_one(ticker: str, name: str, n_dates: int, forward_days: int) -> list[dict]:
    """Scores et rendement à +forward_days, tous les forward_days (périodes sans recouvrement)."""
    try:
        df = fetch_ohlcv(ticker)
        if df is None:
            return []
        df = compute_all_indicators(df)
        rows = []
        for k in range(1, n_dates + 1):
            end = len(df) - k * forward_days
            if end < 210:   # EMA200 indispensable
                break
            past = df.iloc[:end]
            ret = (df["Close"].iloc[end - 1 + forward_days] / past["Close"].iloc[-1] - 1) * 100
            rows.append({"k": k, "date": past.index[-1], "ticker": ticker, "name": name,
                         "actual_return": round(float(ret), 2),
                         **{key: fn(past)["score"] for key, fn in SCORERS.items()}})
        return rows
    except Exception as e:
        logger.warning(f"Backtest {ticker} échoué : {e}")
        return []


def _verdict(ics: pd.Series) -> str:
    """Compare la corrélation moyenne à sa dispersion d'une date à l'autre (t de Student),
    pour ne pas prendre la chance pour un signal."""
    if len(ics) < 6 or not ics.std() > 0:
        return "❌ Non démontré"
    t = ics.mean() / ics.std() * len(ics) ** 0.5
    if t >= 2.5: return "✅ Utile"
    if t >= 1.5: return "⚠️ À confirmer"
    return "❌ Non démontré"


def run_kpi_evaluation(ticker_dict: dict, n_dates: int = 24, forward_days: int = 10,
                       max_workers: int = 8, progress_callback=None) -> dict:
    rows, total = [], len(ticker_dict)
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(_backtest_one, t, n, n_dates, forward_days): t
                   for t, n in ticker_dict.items()}
        for done, future in enumerate(as_completed(futures), 1):
            if progress_callback:
                progress_callback(done / total, futures[future])
            rows += future.result()

    df = pd.DataFrame(rows)
    if df.empty or df["ticker"].nunique() < 10:
        return {"error": "Il faut au moins 10 valeurs avec un an d'historique."}

    results = {}
    for key in SCORERS:
        ics, gaps = [], []
        for _, g in df.groupby("k"):
            if len(g) < 10 or g[key].nunique() < 2:
                continue
            rank = g[key].rank()
            ics.append(rank.corr(g["actual_return"].rank()))
            pct = rank / len(g)
            gaps.append(g.loc[pct > 0.75, "actual_return"].mean() - g.loc[pct <= 0.25, "actual_return"].mean())
        s = pd.Series(ics, dtype=float).dropna()
        ic, hit = (float(s.mean()), float((s > 0).mean())) if len(s) else (0.0, 0.0)
        gap = pd.Series(gaps, dtype=float).mean()
        results[key] = {"ic": round(ic, 3), "hit": hit, "verdict": _verdict(s),
                        "gap": None if pd.isna(gap) else round(float(gap), 2)}

    return {"results": results, "n_tickers": int(df["ticker"].nunique()),
            "n_dates": int(df["k"].nunique()), "forward_days": forward_days,
            "start": df["date"].min().strftime("%d/%m/%Y"), "end": df["date"].max().strftime("%d/%m/%Y")}
