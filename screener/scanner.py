"""
Screener boursier
Parcourt l'univers de valeurs et retourne celles en tendance haussière
ou en retournement avec score de conviction.
"""

import pandas as pd
import logging
from typing import Optional
from concurrent.futures import ThreadPoolExecutor, as_completed

from data.fetcher import fetch_ohlcv, fetch_fundamentals
from indicators.engine import (compute_all_indicators, compute_trend_score, suggest_entry_points,
                                compute_fundamental_score, compute_candle_score,
                                compute_anticipation_score, compute_rebound_score,
                                combine_scores, signal_from_score)

logger = logging.getLogger(__name__)


SIGNAL_LABELS = {
    "strong_buy": "🟢 Très favorable",
    "buy": "🟡 Favorable",
    "neutral": "⚪ Neutre",
    "sell": "🟠 Défavorable",
    "strong_sell": "🔴 Très défavorable",
}

SIGNAL_COLORS = {
    "strong_buy": "#16a34a",
    "buy": "#65a30d",
    "neutral": "#6b7280",
    "sell": "#ea580c",
    "strong_sell": "#dc2626",
}


def scan_ticker(ticker: str, name: str, interval: str = "1d") -> Optional[dict]:
    """Analyse un ticker et retourne son score + signaux."""
    try:
        df = fetch_ohlcv(ticker, interval=interval)
        if df is None or len(df) < 60:
            return None

        df = compute_all_indicators(df)
        tech_data   = compute_trend_score(df)
        entry       = suggest_entry_points(df, ticker)
        fund        = fetch_fundamentals(ticker)
        fund_data   = compute_fundamental_score(fund)
        candle_data = compute_candle_score(df)
        antici_data = compute_anticipation_score(df)
        rebound_data = compute_rebound_score(df)

        score_tech   = tech_data["score"]
        score_fund   = fund_data["score"]
        score_candle = candle_data["score"]
        score_antici = antici_data["score"]

        score_global  = combine_scores({"tech": score_tech, "fund": score_fund, "candle": score_candle})
        global_signal = signal_from_score(score_global)

        row = df.iloc[-1]
        prev_row = df.iloc[-2] if len(df) > 1 else row

        current_price = row["Close"]
        prev_price = prev_row["Close"]
        change_pct = (current_price - prev_price) / prev_price * 100

        # Détection de retournement
        reversal_signals = []
        if df["ST_flip_up"].iloc[-3:].any():
            reversal_signals.append("SuperTrend repasse haussier")
        if df["MACD_bullish_cross"].iloc[-3:].any():
            reversal_signals.append("MACD croise à la hausse")
        if df["ICH_tk_cross_bull"].iloc[-5:].any():
            reversal_signals.append("Ichimoku croise à la hausse")
        if df["EMA_golden_cross"].iloc[-5:].any():
            reversal_signals.append("Croisement EMA50/200")
        if df["STOCH_bull_cross"].iloc[-3:].any():
            reversal_signals.append("Stochastique sort de survente")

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
            "score_rebound": rebound_data["score"],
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
            "details_rebound": rebound_data["details"],
            "entry":         entry,
            "rsi":           round(row.get("RSI", 0), 1),
            "macd_hist":     round(row.get("MACD_hist", 0), 4),
            "supertrend_bull": bool(row.get("ST_bullish", False)),
            "ichimoku_signal": row.get("ICH_signal", "neutral"),
            "above_ema200":  row.get("EMA_trend_200") == "bull",
            "bb_squeeze":    bool(row.get("BB_squeeze", False)),
            # critères de recherche
            "turnover":      float((df["Close"] * df["Volume"]).iloc[-21:-1].mean()),
            "dist_high":     round((current_price / df["High"][df.index >= df.index[-1] - pd.DateOffset(years=1)].max() - 1) * 100, 1),
            "market_cap":    fund.get("market_cap"),
            "pe_ratio":      fund.get("pe_ratio"),
            "roe":           fund.get("roe"),
            "dividend_yield": fund.get("dividend_yield"),
            # affichage
            "spark":         df["Close"].iloc[-60:].round(4).tolist(),
            "last_bar":      df.index[-1],
            # fondamentaux
            "sector":        fund.get("sector", "—"),
            "market_cap_str": cap_str,
            "reversal_signals": reversal_signals,
            "is_reversal":   len(reversal_signals) >= 2,
        }
    except Exception as e:
        logger.debug(f"Scan {ticker} error: {e}")
        return None


def run_screener(ticker_dict: dict, interval: str = "1d",
                 min_score: int = 0, max_workers: int = 8,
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
            executor.submit(scan_ticker, ticker, name, interval): (ticker, name)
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
