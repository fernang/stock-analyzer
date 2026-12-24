"""
Moteur de calcul des indicateurs techniques
MACD · Ichimoku · SuperTrend · RSI · Bollinger · EMA · Stochastique · ATR
Utilise la bibliothèque `ta` (compatible Python 3.11+)
"""

import pandas as pd
import numpy as np
from ta.trend import MACD, EMAIndicator, IchimokuIndicator
from ta.momentum import RSIIndicator, StochasticOscillator
from ta.volatility import BollingerBands, AverageTrueRange


# ─── ATR brut ────────────────────────────────────────────────────────────────

def atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
    return AverageTrueRange(df["High"], df["Low"], df["Close"],
                            window=period).average_true_range()


# ─── MACD ────────────────────────────────────────────────────────────────────

def calc_macd(df: pd.DataFrame, fast=12, slow=26, signal=9) -> pd.DataFrame:
    ind = MACD(df["Close"], window_slow=slow, window_fast=fast, window_sign=signal)
    result = df.copy()
    result["MACD"]        = ind.macd()
    result["MACD_signal"] = ind.macd_signal()
    result["MACD_hist"]   = ind.macd_diff()

    hist     = result["MACD_hist"]
    prev_hist = hist.shift(1)
    result["MACD_bullish_cross"] = (hist > 0) & (prev_hist <= 0)
    result["MACD_bearish_cross"] = (hist < 0) & (prev_hist >= 0)
    result["MACD_trend"]    = np.where(result["MACD"] > result["MACD_signal"], "bullish", "bearish")
    result["MACD_momentum"] = np.where(hist > prev_hist, "increasing", "decreasing")
    return result


# ─── RSI ─────────────────────────────────────────────────────────────────────

def calc_rsi(df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
    result = df.copy()
    result["RSI"] = RSIIndicator(df["Close"], window=period).rsi()
    result["RSI_zone"] = pd.cut(
        result["RSI"],
        bins=[0, 30, 50, 70, 100],
        labels=["oversold", "neutral_low", "neutral_high", "overbought"],
    )
    return result


# ─── Bandes de Bollinger ─────────────────────────────────────────────────────

def calc_bollinger(df: pd.DataFrame, period: int = 20, std: float = 2.0) -> pd.DataFrame:
    ind = BollingerBands(df["Close"], window=period, window_dev=std)
    result = df.copy()
    result["BB_upper"]     = ind.bollinger_hband()
    result["BB_mid"]       = ind.bollinger_mavg()
    result["BB_lower"]     = ind.bollinger_lband()
    result["BB_bandwidth"] = ind.bollinger_wband()
    result["BB_pct_b"]     = ind.bollinger_pband()
    result["BB_squeeze"]   = result["BB_bandwidth"] < result["BB_bandwidth"].rolling(50).quantile(0.2)
    return result


# ─── Ichimoku ────────────────────────────────────────────────────────────────

def calc_ichimoku(df: pd.DataFrame, tenkan=9, kijun=26, senkou_b=52) -> pd.DataFrame:
    ind = IchimokuIndicator(df["High"], df["Low"],
                            window1=tenkan, window2=kijun, window3=senkou_b)
    result = df.copy()
    result["ICH_tenkan"]   = ind.ichimoku_conversion_line()
    result["ICH_kijun"]    = ind.ichimoku_base_line()
    result["ICH_senkou_a"] = ind.ichimoku_a()
    result["ICH_senkou_b"] = ind.ichimoku_b()
    result["ICH_chikou"]   = df["Close"].shift(-kijun)

    result["ICH_cloud_top"] = result[["ICH_senkou_a", "ICH_senkou_b"]].max(axis=1)
    result["ICH_cloud_bot"] = result[["ICH_senkou_a", "ICH_senkou_b"]].min(axis=1)
    result["ICH_cloud_color"] = np.where(
        result["ICH_senkou_a"] >= result["ICH_senkou_b"], "green", "red"
    )

    close = df["Close"]
    result["ICH_above_cloud"] = close > result["ICH_cloud_top"]
    result["ICH_below_cloud"] = close < result["ICH_cloud_bot"]
    result["ICH_in_cloud"]    = ~result["ICH_above_cloud"] & ~result["ICH_below_cloud"]

    t, k = result["ICH_tenkan"], result["ICH_kijun"]
    result["ICH_tk_cross_bull"] = (t > k) & (t.shift(1) <= k.shift(1))
    result["ICH_tk_cross_bear"] = (t < k) & (t.shift(1) >= k.shift(1))

    conditions = [
        result["ICH_above_cloud"] & (t > k),
        result["ICH_below_cloud"] & (t < k),
    ]
    result["ICH_signal"] = np.select(conditions, ["bullish", "bearish"], default="neutral")
    return result


# ─── SuperTrend ──────────────────────────────────────────────────────────────

def calc_supertrend(df: pd.DataFrame, period: int = 10, multiplier: float = 3.0) -> pd.DataFrame:
    atr_s = atr(df, period)
    hl2   = (df["High"] + df["Low"]) / 2
    close = df["Close"]

    upper_band = (hl2 + multiplier * atr_s).copy()
    lower_band = (hl2 - multiplier * atr_s).copy()

    supertrend = pd.Series(np.nan, index=df.index)
    direction  = pd.Series(np.nan, index=df.index)

    for i in range(1, len(df)):
        ub_prev = upper_band.iat[i-1]
        lb_prev = lower_band.iat[i-1]
        cl_prev = close.iat[i-1]

        ub = upper_band.iat[i]
        lb = lower_band.iat[i]

        upper_band.iat[i] = ub if ub < ub_prev or cl_prev > ub_prev else ub_prev
        lower_band.iat[i] = lb if lb > lb_prev or cl_prev < lb_prev else lb_prev

        st_prev = supertrend.iat[i-1] if i > 1 else lower_band.iat[i]

        if pd.isna(st_prev) or st_prev == upper_band.iat[i-1]:
            if close.iat[i] <= upper_band.iat[i]:
                supertrend.iat[i] = upper_band.iat[i]
                direction.iat[i]  = -1
            else:
                supertrend.iat[i] = lower_band.iat[i]
                direction.iat[i]  = 1
        else:
            if close.iat[i] >= lower_band.iat[i]:
                supertrend.iat[i] = lower_band.iat[i]
                direction.iat[i]  = 1
            else:
                supertrend.iat[i] = upper_band.iat[i]
                direction.iat[i]  = -1

    result = df.copy()
    result["ST_value"]     = supertrend
    result["ST_direction"] = direction
    result["ST_bullish"]   = direction == 1
    result["ST_flip_up"]   = (direction == 1)  & (direction.shift(1) == -1)
    result["ST_flip_down"] = (direction == -1) & (direction.shift(1) == 1)
    return result


# ─── EMA Stack ───────────────────────────────────────────────────────────────

def calc_ema_stack(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    for p in [20, 50, 100, 200]:
        result[f"EMA{p}"] = EMAIndicator(df["Close"], window=p).ema_indicator()

    close = df["Close"]
    e20, e50, e100, e200 = result["EMA20"], result["EMA50"], result["EMA100"], result["EMA200"]

    result["EMA_bull_stack"]   = (close > e20) & (e20 > e50) & (e50 > e100) & (e100 > e200)
    result["EMA_bear_stack"]   = (close < e20) & (e20 < e50) & (e50 < e100) & (e100 < e200)
    result["EMA_golden_cross"] = (e50 > e200) & (e50.shift(1) <= e200.shift(1))
    result["EMA_death_cross"]  = (e50 < e200) & (e50.shift(1) >= e200.shift(1))
    result["EMA_trend_200"]    = np.where(close > e200, "bull", "bear")
    return result


# ─── Stochastique ─────────────────────────────────────────────────────────────

def calc_stochastic(df: pd.DataFrame, k_period=14, d_period=3) -> pd.DataFrame:
    ind = StochasticOscillator(df["High"], df["Low"], df["Close"],
                               window=k_period, smooth_window=d_period)
    result = df.copy()
    result["STOCH_K"] = ind.stoch()
    result["STOCH_D"] = ind.stoch_signal()
    k, d = result["STOCH_K"], result["STOCH_D"]
    result["STOCH_bull_cross"]  = (k > d) & (k.shift(1) <= d.shift(1)) & (k < 30)
    result["STOCH_oversold"]    = k < 20
    result["STOCH_overbought"]  = k > 80
    return result


# ─── Fibonacci ────────────────────────────────────────────────────────────────

def calc_fibonacci(df: pd.DataFrame, lookback: int = 60) -> dict:
    recent = df.tail(lookback)
    high   = recent["High"].max()
    low    = recent["Low"].min()
    diff   = high - low
    return {
        "levels": {
            "0%":    high,
            "23.6%": high - 0.236 * diff,
            "38.2%": high - 0.382 * diff,
            "50%":   high - 0.500 * diff,
            "61.8%": high - 0.618 * diff,
            "78.6%": high - 0.786 * diff,
            "100%":  low,
            "161.8%": high + 0.618 * diff,
        },
        "high": high,
        "low": low,
        "trend": "up" if df["Close"].iloc[-1] > df["Close"].iloc[-lookback] else "down",
    }


# ─── Calcul complet ───────────────────────────────────────────────────────────

def compute_all_indicators(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or len(df) < 60:
        return df
    result = df.copy()
    result = calc_macd(result)
    result = calc_rsi(result)
    result = calc_bollinger(result)
    result = calc_ichimoku(result)
    result = calc_supertrend(result)
    result = calc_ema_stack(result)
    result = calc_stochastic(result)
    result["ATR"] = atr(result)
    return result


# ─── Score de tendance ────────────────────────────────────────────────────────

def compute_trend_score(df: pd.DataFrame) -> dict:
    if df is None or len(df) < 10:
        return {"score": 0, "signal": "insufficient_data", "details": {}}

    row     = df.iloc[-1]
    details = {}
    score   = 0

    # MACD (20 pts)
    if row.get("MACD_trend") == "bullish":
        score += 10; details["MACD"] = "✅ Bullish"
    else:
        details["MACD"] = "❌ Bearish"

    if row.get("MACD_momentum") == "increasing":
        score += 10; details["MACD momentum"] = "✅ Croissant"
    else:
        details["MACD momentum"] = "❌ Décroissant"

    # RSI (15 pts)
    rsi_val = row.get("RSI", 50)
    if 40 < rsi_val < 70:
        score += 15; details["RSI"] = f"✅ {rsi_val:.0f} (zone saine)"
    elif rsi_val <= 40:
        score += 8;  details["RSI"] = f"⚠️ {rsi_val:.0f} (survente)"
    else:
        details["RSI"] = f"❌ {rsi_val:.0f} (surachat)"

    # SuperTrend (20 pts)
    if row.get("ST_bullish", False):
        score += 20; details["SuperTrend"] = "✅ Haussier"
    else:
        details["SuperTrend"] = "❌ Baissier"

    # Ichimoku (20 pts)
    ich = row.get("ICH_signal", "neutral")
    if ich == "bullish":
        score += 15; details["Ichimoku"] = "✅ Au-dessus du nuage"
    elif ich == "neutral":
        score += 5;  details["Ichimoku"] = "⚠️ Dans le nuage"
    else:
        details["Ichimoku"] = "❌ En-dessous du nuage"

    if df["ICH_tk_cross_bull"].iloc[-5:].any():
        score += 5; details["TK Cross"] = "✅ Croisement récent"

    # EMA Stack (15 pts)
    if row.get("EMA_bull_stack", False):
        score += 15; details["EMA Stack"] = "✅ Stack haussier parfait"
    elif row.get("EMA_trend_200") == "bull":
        score += 8;  details["EMA Stack"] = "⚠️ Au-dessus EMA200"
    else:
        details["EMA Stack"] = "❌ En-dessous EMA200"

    # Stochastique (10 pts)
    if row.get("STOCH_oversold", False):
        score += 10; details["Stoch"] = "✅ Survente (rebond potentiel)"
    elif row.get("STOCH_overbought", False):
        details["Stoch"] = "❌ Surachat"
    else:
        score += 5;  details["Stoch"] = "⚠️ Zone neutre"

    # Volumes (10 pts)
    if "Volume" in df.columns and len(df) >= 20:
        vol_current = float(row.get("Volume", 0))
        vol_avg20   = float(df["Volume"].iloc[-20:].mean())
        if vol_avg20 > 0:
            vol_ratio = vol_current / vol_avg20
            if vol_ratio > 1.2:
                score += 10; details["Volume"] = f"✅ Fort ({vol_ratio:.1f}× moy.)"
            elif vol_ratio > 0.8:
                score += 5;  details["Volume"] = f"⚠️ Normal ({vol_ratio:.1f}× moy.)"
            else:
                details["Volume"] = f"❌ Faible ({vol_ratio:.1f}× moy.)"

    score = min(score, 100)

    if score >= 70:   signal = "strong_buy"
    elif score >= 55: signal = "buy"
    elif score >= 40: signal = "neutral"
    elif score >= 25: signal = "sell"
    else:             signal = "strong_sell"

    return {"score": score, "signal": signal, "details": details}


# ─── Points d'entrée ──────────────────────────────────────────────────────────

def suggest_entry_points(df: pd.DataFrame, ticker: str = "") -> dict:
    if df is None or len(df) < 30:
        return {}

    fib           = calc_fibonacci(df)
    current_price = df["Close"].iloc[-1]
    row           = df.iloc[-1]
    atr_val       = row.get("ATR", current_price * 0.02)

    entry_low  = min(
        fib["levels"].get("38.2%", current_price),
        row.get("ICH_kijun",  current_price),
        row.get("ST_value",   current_price),
        current_price,  # plafond : zone d'entrée toujours ≤ prix actuel
    )
    entry_high = min(
        fib["levels"].get("23.6%", current_price),
        row.get("BB_mid",     current_price),
        current_price * 0.99,
    )

    entry_low, entry_high = min(entry_low, entry_high), max(entry_low, entry_high)

    stop_loss = entry_low - 1.5 * atr_val

    # Cible 1 : plus haut Fibonacci récent si au-dessus du prix, sinon 2×ATR
    fib_high = fib["levels"].get("0%", 0)
    target1  = fib_high if fib_high > current_price else current_price + 2 * atr_val

    # Cible 2 : extension Fibonacci 161.8%
    target2  = fib["levels"].get("161.8%", current_price * 1.10)

    rr_ratio  = (target1 - entry_low) / max(entry_low - stop_loss, 0.001)

    return {
        "current_price": current_price,
        "entry_low":     entry_low,
        "entry_high":    entry_high,
        "stop_loss":     stop_loss,
        "target_1":      target1,
        "target_2":      target2,
        "rr_ratio":      round(rr_ratio, 2),
        "atr":           atr_val,
        "fib_levels":    fib["levels"],
    }


# ─── Score fondamental ────────────────────────────────────────────────────────

# PER moyen par secteur (benchmarks approximatifs)
SECTOR_PE_BENCHMARKS = {
    "Technology": 28, "Information Technology": 28,
    "Financial Services": 12, "Finance": 12, "Banks": 11,
    "Energy": 10, "Oil & Gas": 10,
    "Consumer Cyclical": 22, "Consumer Discretionary": 22,
    "Consumer Defensive": 20, "Consumer Staples": 20,
    "Healthcare": 18, "Health Care": 18,
    "Industrials": 18, "Industrial": 18,
    "Basic Materials": 14, "Materials": 14,
    "Real Estate": 16,
    "Utilities": 14,
    "Communication Services": 20, "Telecom": 18,
    "Automobiles": 8,
}


def compute_fundamental_score(fund: dict) -> dict:
    """Score fondamental 0-100 basé sur PER, ROE, croissance, dette, rating."""
    if not fund:
        return {"score": 0, "signal": "insufficient_data", "details": {}}

    score   = 0
    details = {}

    def _f(key):
        try:
            v = float(fund.get(key))
            return None if (v != v or abs(v) == float("inf")) else v
        except (TypeError, ValueError):
            return None

    pe     = _f("pe_ratio")
    roe    = _f("roe")
    margin = _f("profit_margin")
    growth = _f("revenue_growth")
    de     = _f("debt_to_equity")
    rating = str(fund.get("analyst_rating") or "—").lower().strip()
    sector = str(fund.get("sector") or "—")

    # PER valorisation (20 pts)
    if pe and pe > 0:
        if pe < 10:        score += 20; details["PER"] = f"✅ {pe:.1f}× (faible)"
        elif pe < 15:      score += 17; details["PER"] = f"✅ {pe:.1f}×"
        elif pe < 20:      score += 13; details["PER"] = f"⚠️ {pe:.1f}×"
        elif pe < 30:      score += 8;  details["PER"] = f"⚠️ {pe:.1f}× (élevé)"
        elif pe < 50:      score += 3;  details["PER"] = f"❌ {pe:.1f}× (très élevé)"
        else:                           details["PER"] = f"❌ {pe:.1f}× (excessif)"
    else:
        details["PER"] = "— N/D"

    # PER vs secteur (20 pts)
    sector_pe = SECTOR_PE_BENCHMARKS.get(sector)
    if pe and pe > 0 and sector_pe:
        ratio = pe / sector_pe
        if ratio < 0.7:    score += 20; details["PER vs secteur"] = f"✅ Sous-évalué ({pe:.1f}× vs {sector_pe}×)"
        elif ratio < 0.9:  score += 16; details["PER vs secteur"] = f"✅ En dessous ({pe:.1f}× vs {sector_pe}×)"
        elif ratio < 1.1:  score += 10; details["PER vs secteur"] = f"⚠️ Dans la moyenne ({pe:.1f}× vs {sector_pe}×)"
        elif ratio < 1.3:  score += 5;  details["PER vs secteur"] = f"⚠️ Au-dessus ({pe:.1f}× vs {sector_pe}×)"
        else:                           details["PER vs secteur"] = f"❌ Surévalué ({pe:.1f}× vs {sector_pe}×)"
    else:
        details["PER vs secteur"] = "— N/D"

    # ROE + marge nette (20 pts, 10+10)
    roe_pts = 0
    if roe is not None:
        r = roe * 100
        if r > 25:   roe_pts = 10
        elif r > 15: roe_pts = 8
        elif r > 8:  roe_pts = 5
        elif r > 0:  roe_pts = 2
        details["ROE"] = f"{'✅' if roe_pts >= 8 else '⚠️' if roe_pts >= 5 else '❌'} {r:.1f}%"

    margin_pts = 0
    if margin is not None:
        m = margin * 100
        if m > 20:   margin_pts = 10
        elif m > 10: margin_pts = 8
        elif m > 5:  margin_pts = 5
        elif m > 0:  margin_pts = 2
        details["Marge nette"] = f"{'✅' if margin_pts >= 8 else '⚠️' if margin_pts >= 5 else '❌'} {m:.1f}%"

    score += min(roe_pts + margin_pts, 20)

    # Croissance CA (20 pts)
    if growth is not None:
        g = growth * 100
        if g > 20:    score += 20; details["Croissance CA"] = f"✅ +{g:.1f}%"
        elif g > 10:  score += 16; details["Croissance CA"] = f"✅ +{g:.1f}%"
        elif g > 5:   score += 12; details["Croissance CA"] = f"⚠️ +{g:.1f}%"
        elif g > 0:   score += 7;  details["Croissance CA"] = f"⚠️ +{g:.1f}%"
        else:                      details["Croissance CA"] = f"❌ {g:.1f}%"
    else:
        details["Croissance CA"] = "— N/D"

    # Dette/CP (10 pts)
    if de is not None:
        if de < 30:    score += 10; details["Dette/CP"] = f"✅ {de:.0f}%"
        elif de < 80:  score += 7;  details["Dette/CP"] = f"⚠️ {de:.0f}%"
        elif de < 150: score += 4;  details["Dette/CP"] = f"⚠️ {de:.0f}% (élevée)"
        else:                       details["Dette/CP"] = f"❌ {de:.0f}% (très élevée)"
    else:
        details["Dette/CP"] = "— N/D"

    # Rating analyste (10 pts)
    rating_map = {
        "strong_buy": 10, "strongbuy": 10,
        "buy": 8, "outperform": 8, "overweight": 8,
        "hold": 5, "neutral": 5, "market_perform": 5,
        "underperform": 2, "underweight": 2,
        "sell": 1, "strong_sell": 0, "strongsell": 0,
    }
    rating_pts = rating_map.get(rating.replace(" ", "_"), 0)
    score += rating_pts
    if rating != "—":
        details["Rating"] = f"{'✅' if rating_pts >= 8 else '⚠️' if rating_pts >= 5 else '❌'} {rating.upper()}"
    else:
        details["Rating"] = "— N/D"

    score = min(score, 100)

    if score >= 70:   signal = "strong_buy"
    elif score >= 55: signal = "buy"
    elif score >= 40: signal = "neutral"
    elif score >= 25: signal = "sell"
    else:             signal = "strong_sell"

    return {"score": score, "signal": signal, "details": details}


# ─── Score bougies ────────────────────────────────────────────────────────────

def compute_candle_score(df: pd.DataFrame) -> dict:
    """Score bougie 0-100 : contexte de tendance + patterns (fenêtre 5j) + breakouts."""
    if df is None or len(df) < 10:
        return {"score": 0, "signal": "insufficient_data", "details": {}}

    score   = 0
    details = {}

    row   = df.iloc[-1]
    prev  = df.iloc[-2]

    curr_open  = float(row["Open"]);  curr_close = float(row["Close"])
    curr_high  = float(row["High"]);  curr_low   = float(row["Low"])
    atr_val    = float(row.get("ATR", curr_high - curr_low) or (curr_high - curr_low))

    # ── A. Contexte de tendance (max 30 pts) — socle permanent ────────────────
    ctx = 0

    # Prix au-dessus EMA50 (12 pts)
    if "EMA50" in df.columns:
        ema50 = float(df["EMA50"].iloc[-1] or curr_close)
        if curr_close > ema50:
            ctx += 12; details["Au-dessus EMA50"] = "✅"
        else:
            details["Au-dessus EMA50"] = "❌"

    # Dernière bougie verte (8 pts)
    if curr_close > curr_open:
        ctx += 8; details["Bougie verte"] = "✅"

    # Corps large (> 0.5× ATR) : momentum présent (10 pts)
    if abs(curr_close - curr_open) > atr_val * 0.5:
        ctx += 10; details["Corps large"] = "✅"

    score += min(ctx, 30)

    # ── B. Patterns sur 5 derniers jours (max 40 pts) ────────────────────────
    p = 0
    seen = set()

    for k in range(1, min(5, len(df) - 2) + 1):
        c_row  = df.iloc[-k]
        p_row  = df.iloc[-k-1] if k+1 <= len(df) else c_row
        pp_row = df.iloc[-k-2] if k+2 <= len(df) else p_row

        c_o = float(c_row["Open"]);  c_c = float(c_row["Close"])
        c_h = float(c_row["High"]);  c_l = float(c_row["Low"])
        p_o = float(p_row["Open"]);  p_c = float(p_row["Close"])
        c_body    = abs(c_c - c_o)
        low_wick  = min(c_o, c_c) - c_l
        up_wick   = c_h - max(c_o, c_c)
        atr_k     = float(c_row.get("ATR", c_h - c_l) or (c_h - c_l))

        label_sfx = "" if k == 1 else f" (J-{k})"

        # Bullish engulfing
        if ("engulfing" not in seen and
                c_c > c_o and p_c < p_o and c_o <= p_c and c_c >= p_o):
            pts = 15 if k <= 2 else 8
            p += pts; details[f"Engulfing haussier{label_sfx}"] = "✅"; seen.add("engulfing")

        # Hammer
        if ("marteau" not in seen and
                c_body > 0 and low_wick > 2 * c_body and up_wick < c_body):
            pts = 10 if k <= 2 else 6
            p += pts; details[f"Marteau{label_sfx}"] = "✅"; seen.add("marteau")

        # Morning star
        pp_o = float(pp_row["Open"]); pp_c = float(pp_row["Close"])
        if ("morning" not in seen and
                pp_c < pp_o and
                abs(p_c - p_o) < abs(pp_c - pp_o) * 0.5 and
                c_c > c_o and c_c > (pp_o + pp_c) / 2):
            pts = 15 if k <= 2 else 8
            p += pts; details[f"Morning Star{label_sfx}"] = "✅"; seen.add("morning")

        # Marubozu haussier
        if ("marubozu" not in seen and
                c_c > c_o and c_body > atr_k * 0.8 and
                up_wick < c_body * 0.1 and low_wick < c_body * 0.1):
            pts = 10 if k <= 2 else 6
            p += pts; details[f"Marubozu{label_sfx}"] = "✅"; seen.add("marubozu")

    score += min(p, 40)

    # ── C. Breakouts (max 30 pts) ──────────────────────────────────────────────
    b = 0

    if row.get("BB_pct_b", 0) > 1.0:
        b += 10; details["Sortie haute BB"] = "✅"

    if "EMA_golden_cross" in df.columns and df["EMA_golden_cross"].iloc[-10:].any():
        b += 12; details["Golden Cross"] = "✅"

    if "EMA200" in df.columns:
        ema200_now  = float(df["EMA200"].iloc[-1]  or curr_close)
        ema200_prev = float(df["EMA200"].iloc[-2]  or curr_close)
        if curr_close > ema200_now and float(prev["Close"]) <= ema200_prev:
            b += 13; details["Breakout EMA200"] = "✅"
        elif curr_close > ema200_now:
            b += 5;  details["Au-dessus EMA200"] = "⚠️"

    score += min(b, 30)
    score  = min(score, 100)

    if score >= 70:   signal = "strong_buy"
    elif score >= 50: signal = "buy"
    elif score >= 30: signal = "neutral"
    else:             signal = "weak"

    return {"score": score, "signal": signal, "details": details}


# ─── Score d'anticipation ─────────────────────────────────────────────────────

def compute_anticipation_score(df: pd.DataFrame) -> dict:
    """Score d'anticipation 0-100 : proximité + vélocité vers les déclencheurs haussiers.
    Répond à : 'De combien le prix doit monter, et s'en approche-t-il ?'
    """
    if df is None or len(df) < 20:
        return {"score": 0, "signal": "insufficient_data", "details": {}, "triggers": []}

    score    = 0
    details  = {}
    triggers = []   # [(pct_distance, label)]

    row           = df.iloc[-1]
    current_price = float(row["Close"])

    def _dist(level):
        """Distance en % du prix actuel à un niveau cible."""
        return (level - current_price) / current_price * 100

    def _velocity_bonus(level: float, window: int = 5) -> int:
        """Bonus de vélocité (+0 à +5 pts) si le prix se rapproche du niveau.
        Calcule la régression linéaire de la distance sur les 'window' dernières bougies.
        Pente négative = le prix se rapproche → bonus.
        """
        if len(df) < window + 1:
            return 0
        try:
            distances = [
                (float(df["Close"].iloc[-i]) - level) / level * 100
                for i in range(window, 0, -1)
            ]
            # Pente de la distance : si décroissante → le prix se rapproche
            x = np.arange(window, dtype=float)
            slope = np.polyfit(x, distances, 1)[0]
            if slope < -0.3:   return 5   # approche rapide
            elif slope < -0.1: return 3   # approche modérée
            elif slope < 0:    return 1   # approche lente
        except Exception:
            pass
        return 0

    # ── EMA200 (20 pts + 5 vélocité) ─────────────────────────────────────────
    if "EMA200" in df.columns and pd.notna(row["EMA200"]):
        ema200 = float(df["EMA200"].iloc[-1] or current_price)
        if current_price >= ema200:
            score += 20; details["EMA200"] = "✅ Au-dessus"
        else:
            d   = _dist(ema200)
            vel = _velocity_bonus(ema200)
            triggers.append((d, f"+{d:.1f}% → EMA200"))
            vel_str = f" ↗+{vel}" if vel > 0 else ""
            if d < 2:    score += 15 + vel; details["EMA200"] = f"⚡ {d:.1f}% du breakout{vel_str}"
            elif d < 5:  score += 10 + vel; details["EMA200"] = f"⚠️ {d:.1f}% sous EMA200{vel_str}"
            elif d < 10: score += 5  + vel; details["EMA200"] = f"— {d:.1f}%{vel_str}"
            elif d < 15: score += 2  + vel; details["EMA200"] = f"— {d:.1f}%{vel_str}"
            else:        score += vel;      details["EMA200"] = f"❌ {d:.1f}% (loin){vel_str}"

    # ── BB supérieure (18 pts + 5 vélocité) ──────────────────────────────────
    if "BB_upper" in df.columns:
        bb_up = float(df["BB_upper"].iloc[-1] or current_price)
        if current_price >= bb_up:
            score += 12; details["BB Upper"] = "✅ Breakout actif"
        else:
            d   = _dist(bb_up)
            vel = _velocity_bonus(bb_up)
            triggers.append((d, f"+{d:.1f}% → BB sup."))
            vel_str = f" ↗+{vel}" if vel > 0 else ""
            if d < 2:    score += 18 + vel; details["BB Upper"] = f"⚡ {d:.1f}% imminent{vel_str}"
            elif d < 5:  score += 12 + vel; details["BB Upper"] = f"⚠️ {d:.1f}%{vel_str}"
            elif d < 8:  score += 6  + vel; details["BB Upper"] = f"— {d:.1f}%{vel_str}"
            elif d < 10: score += 2  + vel; details["BB Upper"] = f"— {d:.1f}%{vel_str}"
            else:        score += vel;      details["BB Upper"] = f"❌ {d:.1f}%{vel_str}"

    # ── Résistance Fibonacci la plus proche (15 pts + 5 vélocité) ────────────
    fib = calc_fibonacci(df)
    resistances = [(v, k) for k, v in fib["levels"].items()
                   if v > current_price * 1.001 and "161" not in k]
    if resistances:
        nearest_v, nearest_k = min(resistances, key=lambda x: x[0])
        d   = _dist(nearest_v)
        vel = _velocity_bonus(nearest_v)
        triggers.append((d, f"+{d:.1f}% → Fib {nearest_k}"))
        vel_str = f" ↗+{vel}" if vel > 0 else ""
        if d < 2:    score += 15 + vel; details["Fib résistance"] = f"⚡ {d:.1f}% ({nearest_k}){vel_str}"
        elif d < 5:  score += 10 + vel; details["Fib résistance"] = f"⚠️ {d:.1f}% ({nearest_k}){vel_str}"
        elif d < 8:  score += 5  + vel; details["Fib résistance"] = f"— {d:.1f}% ({nearest_k}){vel_str}"
        else:        score += 2  + vel; details["Fib résistance"] = f"— {d:.1f}% ({nearest_k}){vel_str}"

    # ── Golden cross (15 pts) ─────────────────────────────────────────────────
    if "EMA50" in df.columns and "EMA200" in df.columns and pd.notna(row["EMA200"]):
        ema50_v  = float(df["EMA50"].iloc[-1]  or 0)
        ema200_v = float(df["EMA200"].iloc[-1] or 1)
        if ema50_v >= ema200_v:
            score += 10; details["Golden Cross"] = "✅ Déjà croisé"
        else:
            gap = (ema200_v - ema50_v) / ema200_v * 100
            if gap < 1:    score += 15; details["Golden Cross"] = f"⚡ Imminent ({gap:.1f}%)"
            elif gap < 3:  score += 10; details["Golden Cross"] = f"⚠️ Proche ({gap:.1f}%)"
            elif gap < 6:  score += 5;  details["Golden Cross"] = f"— {gap:.1f}%"
            elif gap < 10: score += 2;  details["Golden Cross"] = f"— {gap:.1f}%"
            else:          details["Golden Cross"] = f"❌ {gap:.1f}% (loin)"

    # ── EMA20 > EMA50 (12 pts) ────────────────────────────────────────────────
    if "EMA20" in df.columns and "EMA50" in df.columns:
        ema20_v = float(df["EMA20"].iloc[-1] or 0)
        ema50_v = float(df["EMA50"].iloc[-1] or 0)
        if ema20_v >= ema50_v:
            score += 12; details["EMA20>EMA50"] = "✅ Tendance CT positive"
        else:
            gap = (ema50_v - ema20_v) / max(ema50_v, 0.001) * 100
            if gap < 2:   score += 8;  details["EMA20>EMA50"] = f"⚠️ {gap:.1f}% du croisement"
            elif gap < 5: score += 4;  details["EMA20>EMA50"] = f"— {gap:.1f}%"
            else:         details["EMA20>EMA50"] = f"❌ {gap:.1f}%"

    # ── Bollinger squeeze (10 pts) ────────────────────────────────────────────
    if row.get("BB_squeeze", False):
        score += 10; details["BB Squeeze"] = "⚡ Compression (explosion proche)"

    # ── RSI zone d'élan 35-70 (10 pts) ───────────────────────────────────────
    rsi = float(row.get("RSI", 50) or 50)
    if 45 <= rsi <= 60:
        score += 10; details["RSI"] = f"✅ {rsi:.0f} (zone d'élan)"
    elif 35 <= rsi < 45:
        score += 7;  details["RSI"] = f"⚠️ {rsi:.0f} (survente → rebond)"
    elif 60 < rsi <= 70:
        score += 5;  details["RSI"] = f"⚠️ {rsi:.0f} (momentum)"
    elif rsi < 35:
        score += 3;  details["RSI"] = f"— {rsi:.0f} (survente forte)"
    else:
        details["RSI"] = f"❌ {rsi:.0f} (surachat)"

    score = min(score, 100)

    if score >= 70:   signal = "strong_buy"
    elif score >= 50: signal = "buy"
    elif score >= 30: signal = "neutral"
    else:             signal = "weak"

    triggers.sort(key=lambda x: x[0])

    return {"score": score, "signal": signal, "details": details, "triggers": triggers[:3]}


def compute_global_score(score_tech: int, score_fund: int, score_candle: int,
                          fund_available: bool = True) -> int:
    """Score global pondéré.
    Si les fondamentaux sont indisponibles : Technique 60% + Bougies 40%.
    Sinon : Technique 40% + Fondamental 40% + Bougies 20%.
    """
    if fund_available:
        return min(round(score_tech * 0.40 + score_fund * 0.40 + score_candle * 0.20), 100)
    else:
        return min(round(score_tech * 0.60 + score_candle * 0.40), 100)
