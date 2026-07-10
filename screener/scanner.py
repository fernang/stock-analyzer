"""
Screener boursier
Parcourt l'univers de valeurs et retourne celles en tendance haussière
ou en retournement avec score de conviction.
"""

import pandas as pd
import numpy as np
import logging
from typing import Optional
from concurrent.futures import ThreadPoolExecutor, as_completed

from data.fetcher import fetch_ohlcv, fetch_fundamentals
from data.demo_data import get_demo_ohlcv
from indicators.engine import (compute_all_indicators, compute_trend_score, suggest_entry_points,
                                compute_fundamental_score, compute_candle_score,
                                compute_anticipation_score, compute_global_score)

logger = logging.getLogger(__name__)


SIGNAL_LABELS = {
    "strong_buy": "🟢 Fort achat",
    "buy": "🟡 Achat",
    "neutral": "⚪ Neutre",
    "sell": "🟠 Vente",
    "strong_sell": "🔴 Fort vente",
}

SIGNAL_COLORS = {
    "strong_buy": "#16a34a",
    "buy": "#65a30d",
    "neutral": "#6b7280",
    "sell": "#ea580c",
    "strong_sell": "#dc2626",
}


def scan_ticker(ticker: str, name: str, period: str = "6mo", interval: str = "1d",
                use_demo: bool = False) -> Optional[dict]:
    """Analyse un ticker et retourne son score + signaux."""
    try:
        df = get_demo_ohlcv(ticker, period=period) if use_demo else fetch_ohlcv(ticker, period=period, interval=interval)
        if df is None or len(df) < 60:
            return None

        df = compute_all_indicators(df)
        tech_data   = compute_trend_score(df)
        entry       = suggest_entry_points(df, ticker)
        fund        = fetch_fundamentals(ticker)
        fund_data   = compute_fundamental_score(fund)
        candle_data = compute_candle_score(df)
        antici_data = compute_anticipation_score(df)

        score_tech   = tech_data["score"]
        score_fund   = fund_data["score"]
        score_candle = candle_data["score"]
        score_antici = antici_data["score"]

        # Fondamentaux disponibles si au moins 2 champs ont une vraie valeur
        fund_available = sum(
            1 for v in fund_data["details"].values() if "N/D" not in str(v)
        ) >= 2
        score_global = compute_global_score(score_tech, score_fund, score_candle, fund_available)

        # Signal basé sur le score global
        if score_global >= 70:   global_signal = "strong_buy"
        elif score_global >= 55: global_signal = "buy"
        elif score_global >= 40: global_signal = "neutral"
        elif score_global >= 25: global_signal = "sell"
        else:                    global_signal = "strong_sell"

        row = df.iloc[-1]
        prev_row = df.iloc[-2] if len(df) > 1 else row

        current_price = row["Close"]
        prev_price = prev_row["Close"]
        change_pct = (current_price - prev_price) / prev_price * 100

        # Détection de retournement
        reversal_signals = []
        if df["ST_flip_up"].iloc[-3:].any():
            reversal_signals.append("SuperTrend flip ↑")
        if df["MACD_bullish_cross"].iloc[-3:].any():
            reversal_signals.append("MACD cross ↑")
        if df["ICH_tk_cross_bull"].iloc[-5:].any():
            reversal_signals.append("Ichimoku TK ↑")
        if df["EMA_golden_cross"].iloc[-5:].any():
            reversal_signals.append("Golden Cross ✨")
        if df["STOCH_bull_cross"].iloc[-3:].any():
            reversal_signals.append("Stoch oversold ↑")

        # Market cap formatée
        market_cap = fund.get("market_cap")
        if market_cap:
            if market_cap >= 1e12:   cap_str = f"{market_cap/1e12:.1f}T"
            elif market_cap >= 1e9:  cap_str = f"{market_cap/1e9:.0f} Mds"
            elif market_cap >= 1e6:  cap_str = f"{market_cap/1e6:.0f} M"
            else:                    cap_str = "—"
        else:
            cap_str = "—"

        return {
            "ticker":        ticker,
            "name":          name,
            "price":         round(current_price, 2),
            "change_pct":    round(change_pct, 2),
            # scores
            "score":         score_global,
            "score_tech":    score_tech,
            "score_fund":    score_fund,
            "score_candle":  score_candle,
            "score_antici":  score_antici,
            "triggers":      antici_data.get("triggers", []),
            # signal basé sur score global
            "signal":        global_signal,
            "signal_label":  SIGNAL_LABELS.get(global_signal, "—"),
            "signal_color":  SIGNAL_COLORS.get(global_signal, "#6b7280"),
            # détails de chaque score
            "details_tech":   tech_data["details"],
            "details_fund":   fund_data["details"],
            "details_candle": candle_data["details"],
            "details_antici": antici_data["details"],
            # rétrocompat
            "details":       tech_data["details"],
            "entry":         entry,
            "rsi":           round(row.get("RSI", 0), 1),
            "macd_hist":     round(row.get("MACD_hist", 0), 4),
            "supertrend_bull": bool(row.get("ST_bullish", False)),
            "ichimoku_signal": row.get("ICH_signal", "neutral"),
            "above_ema200":  row.get("EMA_trend_200") == "bull",
            "bb_squeeze":    bool(row.get("BB_squeeze", False)),
            "volume":        int(row.get("Volume", 0)),
            # fondamentaux
            "sector":        fund.get("sector", "—"),
            "market_cap_str": cap_str,
            "reversal_signals": reversal_signals,
            "is_reversal":   len(reversal_signals) >= 2,
        }
    except Exception as e:
        logger.debug(f"Scan {ticker} error: {e}")
        return None


def run_screener(ticker_dict: dict, period: str = "6mo", interval: str = "1d",
                 min_score: int = 0, max_workers: int = 8,
                 use_demo: bool = False,
                 progress_callback=None) -> pd.DataFrame:
    """
    Lance le scan en parallèle sur tout l'univers.
    Retourne un DataFrame trié par score décroissant.
    """
    results = []
    tickers = list(ticker_dict.items())
    total = len(tickers)
    done = 0

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(scan_ticker, ticker, name, period, interval, use_demo): (ticker, name)
            for ticker, name in tickers
        }
        for future in as_completed(futures):
            done += 1
            if progress_callback:
                progress_callback(done / total, futures[future][0])
            result = future.result()
            if result and result["score"] >= min_score:
                results.append(result)

    if not results:
        return pd.DataFrame()

    df = pd.DataFrame(results)
    df = df.sort_values("score", ascending=False).reset_index(drop=True)
    return df


def filter_screener_results(df: pd.DataFrame,
                             signal_filter: Optional[list] = None,
                             reversal_only: bool = False,
                             min_score: int = 0,
                             above_ema200: Optional[bool] = None,
                             supertrend_bull: Optional[bool] = None) -> pd.DataFrame:
    """Filtre les résultats du screener selon les critères choisis."""
    result = df.copy()

    if signal_filter:
        result = result[result["signal"].isin(signal_filter)]

    if reversal_only:
        result = result[result["is_reversal"] == True]

    if min_score > 0:
        result = result[result["score"] >= min_score]

    if above_ema200 is not None:
        result = result[result["above_ema200"] == above_ema200]

    if supertrend_bull is not None:
        result = result[result["supertrend_bull"] == supertrend_bull]

    return result.reset_index(drop=True)


def get_top_opportunities(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Retourne les N meilleures opportunités."""
    buy_signals = ["strong_buy", "buy"]
    filtered = df[df["signal"].isin(buy_signals)].copy()
    # Bonus pour les retournements récents
    filtered["adjusted_score"] = filtered["score"] + filtered["is_reversal"].astype(int) * 5
    return filtered.nlargest(n, "adjusted_score").reset_index(drop=True)
