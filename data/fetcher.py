"""
Module de collecte de données boursières
Sources : yfinance (données OHLCV + fondamentaux)
Cache   : DuckDB pour éviter les re-téléchargements inutiles
"""

import yfinance as yf
import pandas as pd
import duckdb
import os
import threading
import logging
from datetime import datetime, timedelta
from typing import Optional

logger = logging.getLogger(__name__)

_DB_DIR = os.environ.get("BOURSE_DATA_DIR",
          os.path.join(os.path.dirname(__file__), "..", "data", "db"))
DB_PATH = os.path.join(_DB_DIR, "market_data.db")

# Le screener interroge le cache DuckDB depuis plusieurs threads en parallèle
# (run_screener, max_workers=8). DuckDB ne supporte pas bien les connexions
# concurrentes multiples sur le même fichier (conflits de verrou possibles) ;
# ce verrou sérialise tous les accès disque pour éviter des échecs silencieux.
_db_lock = threading.Lock()

# Profondeur téléchargée par timeframe : fixe, pour que l'EMA200 soit calculable
# et que le cache ne dépende pas de la période affichée.
_HISTORY = {"1d": "2y", "1wk": "5y", "1mo": "10y"}
_PERIOD_MONTHS = {"1mo": 1, "3mo": 3, "6mo": 6, "1y": 12, "2y": 24, "5y": 60}


def slice_period(df: pd.DataFrame, period: str) -> pd.DataFrame:
    """Réduit un historique (indicateurs déjà calculés) à la période affichée."""
    months = _PERIOD_MONTHS.get(period)
    if df is None or df.empty or months is None:
        return df
    return df[df.index >= df.index[-1] - pd.DateOffset(months=months)]


def get_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = duckdb.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS ohlcv (
            ticker VARCHAR,
            date DATE,
            open DOUBLE,
            high DOUBLE,
            low DOUBLE,
            close DOUBLE,
            volume BIGINT,
            fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (ticker, date)
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS fundamentals (
            ticker VARCHAR PRIMARY KEY,
            name VARCHAR,
            sector VARCHAR,
            industry VARCHAR,
            market_cap DOUBLE,
            pe_ratio DOUBLE,
            forward_pe DOUBLE,
            peg_ratio DOUBLE,
            price_to_book DOUBLE,
            ev_to_ebitda DOUBLE,
            profit_margin DOUBLE,
            operating_margin DOUBLE,
            roe DOUBLE,
            roa DOUBLE,
            debt_to_equity DOUBLE,
            current_ratio DOUBLE,
            revenue_growth DOUBLE,
            earnings_growth DOUBLE,
            dividend_yield DOUBLE,
            beta DOUBLE,
            fifty_two_week_high DOUBLE,
            fifty_two_week_low DOUBLE,
            target_price DOUBLE,
            analyst_rating VARCHAR,
            currency VARCHAR,
            exchange VARCHAR,
            fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    return conn


def fetch_ohlcv(ticker: str, interval: str = "1d",
                force_refresh: bool = False) -> Optional[pd.DataFrame]:
    """Récupère les données OHLCV avec cache DuckDB.
    Renvoie toujours la profondeur _HISTORY ; utiliser slice_period pour l'affichage.
    Les accès DuckDB sont sérialisés (_db_lock) : appelée depuis 8 threads en
    parallèle par le screener, des connexions concurrentes sur le même fichier
    peuvent provoquer des conflits de verrou et faire échouer le fetch en silence.
    """
    # Clé de cache : inclut l'interval pour éviter les mélanges de timeframes
    cache_key = f"{ticker}|{interval}"

    if not force_refresh:
        with _db_lock:
            conn = get_db()
            try:
                cutoff = (datetime.now() - timedelta(hours=4)).strftime("%Y-%m-%d %H:%M:%S")
                result = conn.execute(
                    "SELECT date, open, high, low, close, volume FROM ohlcv "
                    "WHERE ticker = ? AND fetched_at > ? ORDER BY date",
                    [cache_key, cutoff]
                ).fetchdf()
                if len(result) > 30:
                    result["date"] = pd.to_datetime(result["date"])
                    result = result.set_index("date")
                    result.columns = ["Open", "High", "Low", "Close", "Volume"]
                    return result
            except Exception:
                pass
            finally:
                conn.close()

    # Appel réseau yfinance : hors verrou pour ne pas bloquer les autres threads
    try:
        stock = yf.Ticker(ticker)
        df = stock.history(period=_HISTORY[interval], interval=interval, auto_adjust=True)
        if df.empty:
            return None

        df = df[["Open", "High", "Low", "Close", "Volume"]].dropna()
        df.index = pd.to_datetime(df.index).tz_localize(None)
        df.index.name = "date"

    except Exception as e:
        logger.warning(f"Erreur fetch {ticker}: {e}")
        return None

    rows = df.reset_index()
    rows.columns = ["date", "open", "high", "low", "close", "volume"]
    rows["date"] = rows["date"].dt.date
    rows["volume"] = rows["volume"].astype("int64")
    rows.insert(0, "ticker", cache_key)

    with _db_lock:
        conn = get_db()
        try:
            conn.register("rows", rows)
            conn.execute(
                "INSERT OR REPLACE INTO ohlcv "
                "(ticker, date, open, high, low, close, volume, fetched_at) "
                "SELECT ticker, date, open, high, low, close, volume, ? FROM rows",
                [datetime.now()]
            )
        except Exception as e:
            logger.warning(f"Erreur cache écriture {ticker}: {e}")
        finally:
            conn.close()

    return df


def _safe_float(val):
    """Convertit une valeur en float, retourne None si invalide."""
    if val is None or val in ("N/A", "None", "nan", ""):
        return None
    try:
        v = float(val)
        if v != v or abs(v) == float("inf"):  # NaN ou Inf
            return None
        return v
    except (TypeError, ValueError):
        return None


def _compute_from_statements(stock: "yf.Ticker") -> dict:
    """Calcule ROE, marge nette et croissance CA depuis les états financiers."""
    computed = {}
    try:
        inc = stock.income_stmt
        bal = stock.balance_sheet

        if inc is not None and not inc.empty:
            # Croissance CA : (CA N - CA N-1) / CA N-1
            rev_row = None
            for key in ["Total Revenue", "Revenue"]:
                if key in inc.index:
                    rev_row = inc.loc[key]
                    break
            if rev_row is not None and len(rev_row) >= 2:
                rev_now  = _safe_float(rev_row.iloc[0])
                rev_prev = _safe_float(rev_row.iloc[1])
                if rev_now and rev_prev and rev_prev != 0:
                    computed["revenue_growth"] = (rev_now - rev_prev) / abs(rev_prev)

            # Marge nette : Net Income / Total Revenue
            net_row = None
            for key in ["Net Income", "Net Income Common Stockholders"]:
                if key in inc.index:
                    net_row = inc.loc[key]
                    break
            if net_row is not None and rev_row is not None:
                net  = _safe_float(net_row.iloc[0])
                rev  = _safe_float(rev_row.iloc[0])
                if net and rev and rev != 0:
                    computed["profit_margin"] = net / rev

        if bal is not None and not bal.empty and inc is not None and not inc.empty:
            # ROE : Net Income / Stockholders Equity
            eq_row  = None
            net_row = None
            for key in ["Stockholders Equity", "Total Stockholder Equity",
                        "Common Stock Equity"]:
                if key in bal.index:
                    eq_row = bal.loc[key]
                    break
            for key in ["Net Income", "Net Income Common Stockholders"]:
                if key in inc.index:
                    net_row = inc.loc[key]
                    break
            if eq_row is not None and net_row is not None:
                eq  = _safe_float(eq_row.iloc[0])
                net = _safe_float(net_row.iloc[0])
                if eq and net and eq != 0:
                    computed["roe"] = net / eq

            # Dette/CP : Total Debt / Stockholders Equity
            debt_row = None
            for key in ["Total Debt", "Long Term Debt", "Net Debt"]:
                if key in bal.index:
                    debt_row = bal.loc[key]
                    break
            if debt_row is not None and eq_row is not None:
                debt = _safe_float(debt_row.iloc[0])
                eq   = _safe_float(eq_row.iloc[0])
                if debt is not None and eq and eq != 0:
                    # yfinance retourne debt_to_equity en %, on normalise
                    computed["debt_to_equity"] = (debt / eq) * 100

    except Exception as e:
        logger.debug(f"Calcul depuis états financiers échoué : {e}")

    return computed


def _dividend_yield(safe):
    """Rendement en fraction : yfinance donne dividendYield en % mais
    trailingAnnualDividendYield en fraction."""
    pct = safe("dividendYield")
    return pct / 100 if pct is not None else safe("trailingAnnualDividendYield")


def fetch_fundamentals(ticker: str, force_refresh: bool = False) -> dict:
    """Récupère les données fondamentales via yfinance.
    - Cache 48h (fondamentaux ne changent que trimestriellement)
    - Noms de champs alternatifs pour les marchés européens
    - Calcul de secours depuis les états financiers si champs clés manquants
    """
    if not force_refresh:
        with _db_lock:
            conn = get_db()
            try:
                cutoff = (datetime.now() - timedelta(hours=48)).strftime("%Y-%m-%d %H:%M:%S")
                result = conn.execute(
                    "SELECT * FROM fundamentals WHERE ticker = ? AND fetched_at > ?",
                    [ticker, cutoff]
                ).fetchdf()
                if not result.empty:
                    # DuckDB rend les valeurs absentes en NaN : on revient à None
                    return {k: None if pd.isna(v) else v for k, v in result.iloc[0].items()}
            except Exception:
                pass
            finally:
                conn.close()

    try:
        stock = yf.Ticker(ticker)
        info  = stock.info

        def safe(*keys, default=None):
            """Essaie plusieurs noms de champs en ordre, retourne le premier valide."""
            for key in keys:
                val = _safe_float(info.get(key))
                if val is not None:
                    return val
            return default

        def safe_str(*keys, default="—"):
            for key in keys:
                val = info.get(key)
                if val and val not in (None, "N/A", "None", "nan"):
                    return str(val)
            return default

        data = {
            "ticker":           ticker,
            "name":             safe_str("longName", "shortName", default=ticker),
            "sector":           safe_str("sector", default="—"),
            "industry":         safe_str("industry", default="—"),
            "market_cap":       safe("marketCap"),
            "pe_ratio":         safe("trailingPE", "trailingPEGrowth"),
            "forward_pe":       safe("forwardPE"),
            "peg_ratio":        safe("pegRatio", "trailingPegRatio"),
            "price_to_book":    safe("priceToBook"),
            "ev_to_ebitda":     safe("enterpriseToEbitda"),
            "profit_margin":    safe("profitMargins", "netMargins"),
            "operating_margin": safe("operatingMargins"),
            "roe":              safe("returnOnEquity"),
            "roa":              safe("returnOnAssets"),
            "debt_to_equity":   safe("debtToEquity"),
            "current_ratio":    safe("currentRatio"),
            "revenue_growth":   safe("revenueGrowth"),
            "earnings_growth":  safe("earningsGrowth"),
            "dividend_yield":   _dividend_yield(safe),
            "beta":             safe("beta"),
            "fifty_two_week_high": safe("fiftyTwoWeekHigh"),
            "fifty_two_week_low":  safe("fiftyTwoWeekLow"),
            "target_price":     safe("targetMeanPrice", "targetMedianPrice"),
            "analyst_rating":   safe_str("recommendationKey", default="—"),
            "currency":         safe_str("currency", default="USD"),
            "exchange":         safe_str("exchange", default="—"),
        }

        # Fallback : calculer depuis les états financiers les champs encore manquants
        missing_keys = ["roe", "profit_margin", "revenue_growth", "debt_to_equity"]
        if any(data.get(k) is None for k in missing_keys):
            computed = _compute_from_statements(stock)
            for k, v in computed.items():
                if data.get(k) is None and v is not None:
                    data[k] = v
                    logger.debug(f"{ticker} — {k} calculé depuis états financiers: {v:.4f}")

        record       = {**data, "fetched_at": datetime.now()}
        cols         = ", ".join(record)
        placeholders = ", ".join("?" for _ in record)
        with _db_lock:
            conn = get_db()
            try:
                conn.execute(
                    f"INSERT OR REPLACE INTO fundamentals ({cols}) VALUES ({placeholders})",
                    list(record.values())
                )
            except Exception as e:
                logger.warning(f"Erreur cache écriture fondamentaux {ticker}: {e}")
            finally:
                conn.close()
        return data

    except Exception as e:
        logger.warning(f"Erreur fondamentaux {ticker}: {e}")
        return {"ticker": ticker, "name": ticker}


def fetch_next_earnings(ticker: str) -> Optional[str]:
    """Date des prochains résultats (JJ/MM/AAAA), None si inconnue."""
    try:
        dates = (yf.Ticker(ticker).calendar or {}).get("Earnings Date") or []
        return f"{pd.Timestamp(dates[0]):%d/%m/%Y}" if dates else None
    except Exception:
        return None
