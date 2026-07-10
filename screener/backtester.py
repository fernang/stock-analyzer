"""
Évaluation de la pertinence des KPIs par corrélation score / rendement réel.

Principe :
  1. Pour chaque ticker, on prend les données OHLCV sur 1 an.
  2. On coupe à une date passée (cutoff = aujourd'hui - lookback_days).
  3. On calcule les 4 scores à cette date passée.
  4. On mesure le rendement réel de cutoff à cutoff + forward_days.
  5. On calcule la corrélation de Pearson entre chaque score et le rendement.

Interprétation :
  r > 0.30  → ✅ KPI pertinent (prédit bien la hausse)
  r > 0.10  → ⚠️ KPI faible (signal mais bruit)
  r ≤ 0.10  → ❌ KPI non pertinent
"""

import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed

from data.fetcher import fetch_ohlcv, fetch_fundamentals
from indicators.engine import (
    compute_all_indicators, compute_trend_score,
    compute_fundamental_score, compute_candle_score,
    compute_anticipation_score,
)

logger = logging.getLogger(__name__)


def _backtest_one(ticker: str, name: str, cutoff: pd.Timestamp,
                  forward_days: int = 10) -> dict | None:
    """Calcule les scores à la date cutoff et le rendement réel à +forward_days."""
    try:
        df = fetch_ohlcv(ticker, period="1y", interval="1d")
        if df is None or len(df) < 80:
            return None

        df.index = pd.to_datetime(df.index)

        # Données disponibles jusqu'au cutoff
        df_past = df[df.index <= cutoff].copy()
        if len(df_past) < 60:
            return None

        # Prix à cutoff et à cutoff + forward_days
        df_future = df[df.index > cutoff].copy()
        if len(df_future) < forward_days:
            return None  # pas assez de données futures

        price_at_cutoff  = float(df_past["Close"].iloc[-1])
        price_at_forward = float(df_future["Close"].iloc[forward_days - 1])
        actual_return    = (price_at_forward - price_at_cutoff) / price_at_cutoff * 100

        # Calcul des scores à la date cutoff
        df_ind = compute_all_indicators(df_past)
        fund   = fetch_fundamentals(ticker)

        score_tech   = compute_trend_score(df_ind)["score"]
        score_fund   = compute_fundamental_score(fund)["score"]
        score_candle = compute_candle_score(df_ind)["score"]
        score_antici = compute_anticipation_score(df_ind)["score"]
        score_global = round(score_tech * 0.40 + score_fund * 0.40 + score_candle * 0.20)

        return {
            "ticker":        ticker,
            "name":          name,
            "score_tech":    score_tech,
            "score_fund":    score_fund,
            "score_candle":  score_candle,
            "score_antici":  score_antici,
            "score_global":  score_global,
            "actual_return": round(actual_return, 2),
        }
    except Exception as e:
        logger.debug(f"Backtest {ticker} échoué : {e}")
        return None


def run_kpi_evaluation(ticker_dict: dict,
                       lookback_days: int = 90,
                       forward_days: int = 10,
                       max_workers: int = 8,
                       progress_callback=None) -> dict:
    """
    Évalue la pertinence des KPIs pour un univers de tickers.
    Retourne un dict avec les corrélations et verdicts par score.
    """
    cutoff = pd.Timestamp(datetime.now() - timedelta(days=lookback_days))

    results  = []
    tickers  = list(ticker_dict.items())
    total    = len(tickers)
    done     = 0

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(_backtest_one, t, n, cutoff, forward_days): (t, n)
            for t, n in tickers
        }
        for future in as_completed(futures):
            done += 1
            if progress_callback:
                progress_callback(done / total, futures[future][0])
            result = future.result()
            if result:
                results.append(result)

    if len(results) < 5:
        return {"error": f"Pas assez de données ({len(results)} valeurs valides)."}

    df = pd.DataFrame(results)

    def _pearson(scores, returns):
        if len(scores) < 5:
            return 0.0
        try:
            scores_arr  = np.array(scores, dtype=float)
            returns_arr = np.array(returns, dtype=float)
            mask = ~(np.isnan(scores_arr) | np.isnan(returns_arr))
            if mask.sum() < 5:
                return 0.0
            corr = np.corrcoef(scores_arr[mask], returns_arr[mask])[0, 1]
            return round(float(corr), 3) if not np.isnan(corr) else 0.0
        except Exception:
            return 0.0

    rets = df["actual_return"].tolist()

    scores_map = {
        "technique":    df["score_tech"].tolist(),
        "fondamental":  df["score_fund"].tolist(),
        "bougies":      df["score_candle"].tolist(),
        "anticipation": df["score_antici"].tolist(),
        "global":       df["score_global"].tolist(),
    }

    correlations = {k: _pearson(v, rets) for k, v in scores_map.items()}

    def _verdict(r):
        if r > 0.30:   return "✅ Pertinent"
        elif r > 0.10: return "⚠️ Signal faible"
        else:          return "❌ Non pertinent"

    verdicts = {k: _verdict(v) for k, v in correlations.items()}

    # Performance moyenne top 25% vs bottom 25% pour chaque score
    perf_quartiles = {}
    for score_key, score_col in [
        ("technique", "score_tech"), ("fondamental", "score_fund"),
        ("bougies", "score_candle"), ("anticipation", "score_antici"),
    ]:
        q75 = df[score_col].quantile(0.75)
        q25 = df[score_col].quantile(0.25)
        top_ret  = df[df[score_col] >= q75]["actual_return"].mean()
        bot_ret  = df[df[score_col] <= q25]["actual_return"].mean()
        perf_quartiles[score_key] = {
            "top25_avg": round(top_ret, 2),
            "bot25_avg": round(bot_ret, 2),
        }

    return {
        "n_tickers":     len(df),
        "lookback_days": lookback_days,
        "forward_days":  forward_days,
        "cutoff":        cutoff.strftime("%d/%m/%Y"),
        "correlations":  correlations,
        "verdicts":      verdicts,
        "perf_quartiles": perf_quartiles,
        "df":            df,
    }
