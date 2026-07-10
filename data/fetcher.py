"""
Module de collecte de données boursières
Sources : yfinance (données OHLCV + fondamentaux)
Cache   : DuckDB pour éviter les re-téléchargements inutiles
"""

import yfinance as yf
import pandas as pd
import duckdb
import os
import time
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


def fetch_ohlcv(ticker: str, period: str = "1y", interval: str = "1d",
                force_refresh: bool = False) -> Optional[pd.DataFrame]:
    """Récupère les données OHLCV avec cache DuckDB.
    Le cache est différencié par interval : "AAPL_1wk" pour hebdo, "AAPL" pour journalier.
    Les accès DuckDB sont sérialisés (_db_lock) : appelée depuis 8 threads en
    parallèle par le screener, des connexions concurrentes sur le même fichier
    peuvent provoquer des conflits de verrou et faire échouer le fetch en silence.
    """
    # Clé de cache : inclut l'interval pour éviter les mélanges de timeframes
    cache_key = ticker if interval == "1d" else f"{ticker}_{interval}"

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
        df = stock.history(period=period, interval=interval, auto_adjust=True)
        if df.empty:
            return None

        df = df[["Open", "High", "Low", "Close", "Volume"]].dropna()
        df.index = pd.to_datetime(df.index).tz_localize(None)
        df.index.name = "date"

    except Exception as e:
        logger.warning(f"Erreur fetch {ticker}: {e}")
        return None

    rows = [(cache_key, str(idx.date()), row["Open"], row["High"],
             row["Low"], row["Close"], int(row["Volume"]))
            for idx, row in df.iterrows()]

    with _db_lock:
        conn = get_db()
        try:
            conn.executemany(
                "INSERT OR REPLACE INTO ohlcv (ticker, date, open, high, low, close, volume) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)", rows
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
                    return result.iloc[0].to_dict()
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
            "dividend_yield":   safe("dividendYield", "trailingAnnualDividendYield"),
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

        cols         = ", ".join(data.keys())
        placeholders = ", ".join(["?" for _ in data])
        with _db_lock:
            conn = get_db()
            try:
                conn.execute(
                    f"INSERT OR REPLACE INTO fundamentals ({cols}) VALUES ({placeholders})",
                    list(data.values())
                )
            except Exception as e:
                logger.warning(f"Erreur cache écriture fondamentaux {ticker}: {e}")
            finally:
                conn.close()
        return data

    except Exception as e:
        logger.warning(f"Erreur fondamentaux {ticker}: {e}")
        return {"ticker": ticker, "name": ticker}


def fetch_multiple_ohlcv(tickers: list, period: str = "6mo", interval: str = "1d",
                          delay: float = 0.2) -> dict:
    """Récupère OHLCV pour une liste de tickers avec throttling."""
    results = {}
    for i, ticker in enumerate(tickers):
        df = fetch_ohlcv(ticker, period=period, interval=interval)
        if df is not None and not df.empty:
            results[ticker] = df
        if i % 10 == 9:
            time.sleep(delay)
    return results


def get_current_price(ticker: str) -> dict:
    """Prix actuel + variation du jour."""
    try:
        stock = yf.Ticker(ticker)
        info = stock.fast_info
        price = getattr(info, "last_price", None)
        prev_close = getattr(info, "previous_close", None)
        if price and prev_close:
            change = price - prev_close
            change_pct = (change / prev_close) * 100
            return {
                "price": price,
                "change": change,
                "change_pct": change_pct,
                "prev_close": prev_close,
            }
    except Exception:
        pass
    return {"price": None, "change": 0, "change_pct": 0}
