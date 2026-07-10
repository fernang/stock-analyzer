"""
╔══════════════════════════════════════════════════════════════════════════╗
║           BOURSE ANALYZER — Dashboard d'analyse boursière               ║
║        Analyse technique & fondamentale · Screener · Points d'entrée    ║
╚══════════════════════════════════════════════════════════════════════════╝

Lancez avec : streamlit run app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

st.set_page_config(
    page_title="Bourse Analyzer",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@300;400;500;600&display=swap');
html, body, [class*="css"] { font-family: 'IBM Plex Sans', sans-serif; }
.stApp { background-color: #1b2436; color: #eaf0fa; }
.stSidebar { background-color: #222d44 !important; }
.stApp p, .stApp span, .stApp label, .stApp li,
.stMarkdown, [data-testid="stMarkdownContainer"] { color: #eaf0fa; }
h1, h2, h3, h4, h5, h6 { color: #f4f8ff !important; }
/* Réduction espacement haut de page */
.block-container { padding-top: 1rem !important; }
[data-testid="stAppViewBlockContainer"] { padding-top: 0.5rem !important; }
div[data-testid="stVerticalBlock"] > div:first-child { margin-top: 0 !important; }
/* Badges secteur / cap */
.badge {
    display: inline-block; padding: 2px 8px; border-radius: 10px;
    font-size: 10px; font-weight: 600; margin: 2px 2px 0 0;
    font-family: 'IBM Plex Mono', monospace;
}
.badge-sector { background: #1e3a5f; color: #93c5fd; border: 1px solid #2563eb33; }
.badge-cap    { background: #1a3a2a; color: #86efac; border: 1px solid #16a34a33; }
.badge-market { background: #2d2a1a; color: #fcd34d; border: 1px solid #facc1533; }
/* Score global sur les cartes */
.global-score {
    font-size: 22px; font-weight: 700; font-family: 'IBM Plex Mono', monospace;
    color: #f4f8ff;
}
.score-mini { font-size: 10px; color: #64748b; margin-top: 2px; }
.score-bar-row { display: flex; align-items: center; gap: 6px; margin-top: 3px; }
.score-bar-label { font-size: 10px; color: #64748b; width: 14px; }
.score-bar-bg { flex:1; background: #2d3f5c; border-radius: 3px; height: 4px; }
.score-bar-fill-t { height: 4px; border-radius: 3px; background: #3b82f6; }
.score-bar-fill-f { height: 4px; border-radius: 3px; background: #a855f7; }
.score-bar-fill-c { height: 4px; border-radius: 3px; background: #f59e0b; }
.score-bar-fill-a { height: 4px; border-radius: 3px; background: #10b981; }
.trigger-badge {
    display: inline-block; padding: 2px 7px; border-radius: 8px; font-size: 10px;
    background: #0f3d28; color: #6ee7a8; border: 1px solid #1c6b43;
    font-family: 'IBM Plex Mono', monospace; margin: 2px 2px 0 0;
}
.metric-card {
    background: #222d44; border: 1px solid #33405c;
    border-radius: 12px; padding: 16px 20px; margin-bottom: 8px;
}
.score-box {
    text-align: center; padding: 16px; background: #222d44;
    border: 1px solid #33405c; border-radius: 12px; margin-top: 8px;
}
.score-num { font-size: 36px; font-weight: 600; font-family: 'IBM Plex Mono', monospace; color: #f4f8ff; }
.signal-badge {
    display: inline-block; padding: 5px 14px; border-radius: 20px;
    font-size: 12px; font-weight: 600; font-family: 'IBM Plex Mono', monospace; margin-top: 6px;
}
.sig-sb { background: #0f3d28; color: #6ee7a8; border: 1px solid #1c6b43; }
.sig-b  { background: #20330a; color: #bef264; border: 1px solid #4d7c0f; }
.sig-n  { background: #2a3550; color: #b8c4da; border: 1px solid #3a4769; }
.sig-s  { background: #3d2410; color: #fdba74; border: 1px solid #9a4515; }
.sig-ss { background: #451a1a; color: #fca5a5; border: 1px solid #99312f; }
.rev-tag {
    display: inline-block; background: #2a2a5e; color: #c4cbff;
    padding: 3px 10px; border-radius: 12px; font-size: 11px; margin: 2px 3px;
    border: 1px solid #3d3a8f;
}
.opp-card {
    background: #1e2a3f; border: 1px solid #2d3f5c; border-radius: 14px;
    padding: 16px 18px; margin-bottom: 10px; position: relative;
    transition: border-color 0.2s;
}
.opp-card:hover { border-color: #4a6fa5; }
.opp-rank {
    position: absolute; top: 12px; right: 14px;
    font-size: 20px; opacity: 0.8;
}
.opp-ticker {
    font-family: 'IBM Plex Mono', monospace; font-size: 11px;
    color: #64748b; margin-left: 6px;
}
.opp-name { font-size: 15px; font-weight: 600; color: #f4f8ff; }
.opp-score-bar-bg {
    background: #2d3f5c; border-radius: 4px; height: 6px; margin-top: 8px;
}
.opp-score-bar-fill {
    height: 6px; border-radius: 4px;
    background: linear-gradient(90deg, #f97316, #facc15, #22c55e);
}
.opp-stat { font-size: 12px; color: #94a3b8; margin-top: 6px; }
.opp-stat b { color: #e2e8f0; }
.opp-divider {
    border: none; border-top: 1px solid #2d3f5c; margin: 24px 0 16px;
}
[data-testid="metric-container"] {
    background: #222d44 !important; border: 1px solid #33405c !important;
    border-radius: 10px !important; padding: 12px 14px !important;
}
[data-testid="stMetricValue"], [data-testid="stMetricLabel"] { color: #eaf0fa !important; }
[data-testid="stToolbar"] { display: none !important; }
[data-testid="stDecoration"] { display: none !important; }
.stDeployButton { display: none !important; }
#MainMenu { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }
footer { visibility: hidden; }
/* Barre de navigation mobile (bas d'écran) */
.mobile-bottom-nav {
    display: none;
    position: fixed; bottom: 0; left: 0; right: 0; z-index: 999999;
    background: #1e2a3f; border-top: 1px solid #2d3f5c;
    height: 58px; align-items: center; justify-content: space-around;
}
.mobile-bottom-nav a {
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    flex: 1; height: 100%; text-decoration: none; color: #64748b;
    font-size: 10px; font-family: 'IBM Plex Sans', sans-serif; gap: 2px;
}
.mobile-bottom-nav a .icon { font-size: 19px; }
.mobile-bottom-nav a.active { color: #fcd34d; }
@media (max-width: 768px) {
    .mobile-bottom-nav { display: flex; }
    .block-container, [data-testid="stAppViewBlockContainer"] { padding-bottom: 66px !important; }
}
</style>
""", unsafe_allow_html=True)

# ── Imports ──────────────────────────────────────────────────────────────────
from data.fetcher import fetch_ohlcv, fetch_fundamentals
from data.demo_data import generate_realistic_ohlcv
from indicators.engine import (compute_all_indicators, compute_trend_score, suggest_entry_points,
                                compute_fundamental_score, compute_candle_score, compute_global_score)
from ui.charts import chart_candlestick_full, chart_screener_scores, chart_fundamental_radar
from config.universe import MARKET_GROUPS, TICKER_MARKET, CAC40, EURO_STOXX50, SP500_TOP, NASDAQ100_TECH
from screener.scanner import run_screener
from screener.backtester import run_kpi_evaluation

SIGNAL_LABELS = {
    "strong_buy": "🟢 FORT ACHAT", "buy": "🟡 ACHAT",
    "neutral": "⚪ NEUTRE", "sell": "🟠 VENTE", "strong_sell": "🔴 FORT VENTE",
}
SIGNAL_CSS = {
    "strong_buy": "sig-sb", "buy": "sig-b", "neutral": "sig-n",
    "sell": "sig-s", "strong_sell": "sig-ss",
}
SIGNAL_COLORS = {
    "strong_buy": "#22c55e", "buy": "#84cc16",
    "neutral": "#64748b", "sell": "#f97316", "strong_sell": "#ef4444",
}


def load_data(ticker, period="6mo"):
    """Charge les données depuis yfinance (cache DuckDB). Lève une erreur si indisponible."""
    df = fetch_ohlcv(ticker, period=period)
    fund = fetch_fundamentals(ticker)
    return df, fund


# ── Navigation mobile (bottom nav) ──────────────────────────────────────────
# Synchronise la page sélectionnée avec le paramètre d'URL ?nav=... utilisé
# par les liens de la barre de navigation mobile (voir plus bas). On efface
# le paramètre juste après lecture pour ne pas écraser un choix ultérieur
# fait via le sélecteur de la sidebar (desktop).
_NAV_MAP = {
    "accueil": "🏠 Accueil", "analyse": "🔍 Analyse valeur",
    "screener": "📊 Screener", "marche": "📰 Marché",
}
if "nav" in st.query_params:
    _nav_val = st.query_params["nav"]
    if _nav_val in _NAV_MAP:
        st.session_state["nav_page"] = _NAV_MAP[_nav_val]
    del st.query_params["nav"]

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='padding:12px 0 4px'>
        <div style='font-size:22px; font-weight:600; letter-spacing:-0.5px'>📈 Bourse Analyzer</div>
        <div style='font-size:12px; color:#64748b; margin-top:2px'>Analyse technique & fondamentale</div>
    </div>""", unsafe_allow_html=True)
    st.markdown("---")
    page = st.radio("Navigation", ["🏠 Accueil", "🔍 Analyse valeur", "📊 Screener", "📰 Marché"],
                    label_visibility="collapsed", key="nav_page")
    st.markdown("---")
    st.caption("v1.0 · Gratuit & Open Source")

# Barre de navigation mobile : visible uniquement sous 768px de large (voir CSS).
# Chaque lien recharge la page avec ?nav=... capté plus haut avant l'affichage
# de la sidebar, et pré-sélectionne la bonne option du radio via session_state.
_active = page
st.html(f"""
<div class="mobile-bottom-nav">
  <a href="?nav=accueil" class="{'active' if _active == '🏠 Accueil' else ''}">
    <span class="icon">🏠</span>Accueil</a>
  <a href="?nav=analyse" class="{'active' if _active == '🔍 Analyse valeur' else ''}">
    <span class="icon">🔍</span>Analyse</a>
  <a href="?nav=screener" class="{'active' if _active == '📊 Screener' else ''}">
    <span class="icon">📊</span>Screener</a>
  <a href="?nav=marche" class="{'active' if _active == '📰 Marché' else ''}">
    <span class="icon">📰</span>Marché</a>
</div>
""")


# ─── Helpers ────────────────────────────────────────────────────────────────

def _score_color(s):
    if s >= 70: return "#22c55e"
    if s >= 55: return "#84cc16"
    if s >= 40: return "#facc15"
    return "#f87171"

def _render_opp_card(col, row, idx, medal, tf_period, tf_interval):
    """Rend une carte opportunité avec scores + badges + bouton graphique."""
    sig_css   = SIGNAL_CSS.get(row["signal"], "sig-n")
    sig_label = SIGNAL_LABELS.get(row["signal"], row["signal"])
    chg_col   = "#4ade80" if row["change_pct"] >= 0 else "#f87171"

    st  = row.get("score_tech",   0)
    sf  = row.get("score_fund",   0)
    sc  = row.get("score_candle", 0)
    sa  = row.get("score_antici", 0)
    sg  = row.get("score",        0)
    sg_col = _score_color(sg)

    sector  = str(row.get("sector", "—") or "—")
    cap_str = str(row.get("market_cap_str", "—") or "—")
    market  = TICKER_MARKET.get(row["ticker"], "")

    badges_inline = ""
    if market:
        badges_inline += f'<span class="badge badge-market">{market}</span>'
    if sector != "—":
        badges_inline += f'<span class="badge badge-sector">{sector[:20]}</span>'
    if cap_str != "—":
        badges_inline += f'<span class="badge badge-cap">{cap_str}</span>'
    badges_html = f'<div style="display:flex;align-items:center;flex-wrap:wrap;gap:4px;margin-top:4px">{badges_inline}</div>' if badges_inline else ""

    entry_html = ""
    e = row.get("entry")
    if e and isinstance(e, dict) and e.get("current_price"):
        rr    = e.get("rr_ratio", 0)
        rr_col = "#4ade80" if rr >= 2 else "#facc15"
        entry_html = f"""
        <div style="display:flex;gap:10px;margin-top:8px;flex-wrap:wrap">
            <span class="opp-stat">🎯 Entrée <b>{e.get('entry_low',0):.2f}</b></span>
            <span class="opp-stat">🛑 Stop <b>{e.get('stop_loss',0):.2f}</b></span>
            <span class="opp-stat">🏁 Cible <b>{e.get('target_1',0):.2f}</b></span>
            <span class="opp-stat">R/R <b style="color:{rr_col}">{rr:.1f}×</b></span>
        </div>"""

    triggers     = row.get("triggers", [])
    triggers_html = ""
    if triggers:
        badges_t = "".join(f'<span class="trigger-badge">{lbl}</span>' for _, lbl in triggers)
        triggers_html = f'<div style="margin-top:6px">{badges_t}</div>'

    col.html(f"""<div class="opp-card">
        <div style="display:flex;justify-content:space-between;align-items:flex-start">
            <div style="flex:1;min-width:0">
                <span class="opp-name">{row['name']}</span>
                <span class="opp-ticker">{row['ticker']}</span>
                {badges_html}
            </div>
            <div style="text-align:right;margin-left:8px;flex-shrink:0;white-space:nowrap">
                <div class="global-score" style="color:{sg_col}">{sg}<span style="font-size:11px;color:#64748b;font-weight:400"> /100</span></div>
                <div class="score-mini">global</div>
                <div style="font-size:16px;margin-top:2px">{medal}</div>
            </div>
        </div>
        <div style="margin-top:6px">
            <span class="signal-badge {sig_css}">{sig_label}</span>
        </div>
        <div style="margin-top:8px">
            <div class="score-bar-row">
                <span class="score-bar-label" title="Technique">T</span>
                <div class="score-bar-bg"><div class="score-bar-fill-t" style="width:{st}%"></div></div>
                <span style="font-size:10px;color:#93c5fd;width:26px;text-align:right">{st}</span>
            </div>
            <div class="score-bar-row">
                <span class="score-bar-label" title="Fondamental">F</span>
                <div class="score-bar-bg"><div class="score-bar-fill-f" style="width:{sf}%"></div></div>
                <span style="font-size:10px;color:#d8b4fe;width:26px;text-align:right">{sf}</span>
            </div>
            <div class="score-bar-row">
                <span class="score-bar-label" title="Bougies">B</span>
                <div class="score-bar-bg"><div class="score-bar-fill-c" style="width:{sc}%"></div></div>
                <span style="font-size:10px;color:#fcd34d;width:26px;text-align:right">{sc}</span>
            </div>
            <div class="score-bar-row">
                <span class="score-bar-label" title="Anticipation">A</span>
                <div class="score-bar-bg"><div class="score-bar-fill-a" style="width:{sa}%"></div></div>
                <span style="font-size:10px;color:#6ee7a8;width:26px;text-align:right">{sa}</span>
            </div>
        </div>
        <div style="display:flex;justify-content:space-between;margin-top:6px">
            <span class="opp-stat">Prix <b>{row['price']:.2f}</b></span>
            <span class="opp-stat">RSI <b>{row['rsi']:.0f}</b></span>
            <span class="opp-stat" style="color:{chg_col}"><b>{row['change_pct']:+.1f}%</b></span>
        </div>
        {entry_html}
        {triggers_html}
    </div>""")

    # Boutons sous la carte
    b1, b2 = col.columns(2)
    if b1.button("📈 Graphique", key=f"chart_btn_{idx}", use_container_width=True):
        _show_chart_dialog(row["ticker"], row["name"], tf_period, tf_interval)
    if b2.button("ℹ️ Détails", key=f"detail_btn_{idx}", use_container_width=True):
        _show_detail_dialog(row["ticker"], row["name"], row)


@st.dialog("📈 Graphique", width="large")
def _show_chart_dialog(ticker_sym, ticker_name, tf_period, tf_interval):
    st.markdown(f"**{ticker_name}** `{ticker_sym}`")
    with st.spinner("Chargement..."):
        df_c = fetch_ohlcv(ticker_sym, period=tf_period, interval=tf_interval)
    if df_c is None or df_c.empty:
        st.error("Données indisponibles.")
        return
    df_c = compute_all_indicators(df_c)
    import streamlit as _st
    _st.plotly_chart(chart_candlestick_full(df_c, ticker_sym), use_container_width=True)


@st.dialog("ℹ️ Détails", width="large")
def _show_detail_dialog(ticker_sym, ticker_name, row):
    import yfinance as yf
    st.markdown(f"### {ticker_name} `{ticker_sym}`")

    fund = fetch_fundamentals(ticker_sym)

    col1, col2, col3 = st.columns(3)
    col1.metric("Score global",    f"{row.get('score',0)}/100")
    col2.metric("Score technique", f"{row.get('score_tech',0)}/100")
    col3.metric("Score fondamental", f"{row.get('score_fund',0)}/100")

    st.markdown("---")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Informations générales**")
        st.markdown(f"Secteur : **{fund.get('sector','—')}**")
        st.markdown(f"Industrie : **{fund.get('industry','—')}**")
        cap = fund.get('market_cap')
        st.markdown(f"Market Cap : **{cap/1e9:.1f} Mds**" if cap else "Market Cap : —")
        st.markdown(f"Devise : **{fund.get('currency','—')}**")
        st.markdown(f"Bourse : **{fund.get('exchange','—')}**")
    with c2:
        st.markdown("**Valorisation**")
        st.markdown(f"PER : **{fund.get('pe_ratio','—')}**")
        st.markdown(f"PER fwd : **{fund.get('forward_pe','—')}**")
        st.markdown(f"P/Book : **{fund.get('price_to_book','—')}**")
        st.markdown(f"EV/EBITDA : **{fund.get('ev_to_ebitda','—')}**")
        target = fund.get('target_price')
        price  = row.get('price', 0)
        if target and price:
            upside = (target - price) / price * 100
            st.markdown(f"Objectif analyste : **{target:.2f}** ({upside:+.1f}%)")

    st.markdown("---")
    c3, c4 = st.columns(2)
    with c3:
        st.markdown("**Rentabilité**")
        roe = fund.get('roe')
        margin = fund.get('profit_margin')
        st.markdown(f"ROE : **{roe*100:.1f}%**" if roe else "ROE : —")
        st.markdown(f"Marge nette : **{margin*100:.1f}%**" if margin else "Marge nette : —")
        rg = fund.get('revenue_growth')
        st.markdown(f"Croissance CA : **{rg*100:+.1f}%**" if rg else "Croissance CA : —")
    with c4:
        st.markdown("**Bilan**")
        de = fund.get('debt_to_equity')
        st.markdown(f"Dette/CP : **{de:.0f}%**" if de else "Dette/CP : —")
        div = fund.get('dividend_yield')
        st.markdown(f"Dividende : **{div*100:.2f}%**" if div else "Dividende : —")
        beta = fund.get('beta')
        st.markdown(f"Beta : **{beta:.2f}**" if beta else "Beta : —")
        st.markdown(f"Rating : **{str(fund.get('analyst_rating','—')).upper()}**")

    # Prochaine publication
    st.markdown("---")
    try:
        cal = yf.Ticker(ticker_sym).calendar
        if cal is not None and not (hasattr(cal, 'empty') and cal.empty):
            st.markdown("**📅 Prochaine publication**")
            if isinstance(cal, dict):
                ed = cal.get("Earnings Date")
                if ed:
                    st.markdown(f"Résultats : **{ed}**")
            elif hasattr(cal, 'loc'):
                for key in ["Earnings Date", "Ex-Dividend Date", "Dividend Date"]:
                    try:
                        val = cal.loc[key]
                        if val is not None:
                            st.markdown(f"{key} : **{val}**")
                    except Exception:
                        pass
    except Exception:
        pass

    # 52-week range
    h52 = fund.get('fifty_two_week_high')
    l52 = fund.get('fifty_two_week_low')
    if h52 and l52:
        st.markdown("---")
        st.markdown(f"**52 semaines** — Bas : **{l52:.2f}** · Haut : **{h52:.2f}**")


# ═════════════════════════════════════════════════════════════════════════════
if page == "🏠 Accueil":
    st.markdown("<h1 style='margin-bottom:2px'>🏠 Tableau de bord</h1>", unsafe_allow_html=True)
    st.caption("Top 5 opportunités en temps réel · Timeframe journalier")

    CACHE_TTL = 900  # 15 min
    import time as _time

    def _needs_refresh(key):
        ts = st.session_state.get(f"{key}_ts", 0)
        return (_time.time() - ts) > CACHE_TTL

    PEA_UNIVERSE = {**CAC40, **EURO_STOXX50}
    CTO_UNIVERSE = {**SP500_TOP, **NASDAQ100_TECH}

    col_refresh = st.columns([1, 1, 4])[0]
    if col_refresh.button("🔄 Actualiser", use_container_width=True):
        st.session_state.pop("home_pea", None)
        st.session_state.pop("home_cto", None)

    # Scan PEA
    if "home_pea" not in st.session_state or _needs_refresh("home_pea"):
        with st.spinner("Scan PEA (CAC40 + EuroStoxx)..."):
            df_pea = run_screener(PEA_UNIVERSE, period="6mo", interval="1d", max_workers=10)
        st.session_state["home_pea"]    = df_pea
        st.session_state["home_pea_ts"] = _time.time()
    else:
        df_pea = st.session_state["home_pea"]

    # Scan CTO
    if "home_cto" not in st.session_state or _needs_refresh("home_cto"):
        with st.spinner("Scan CTO (S&P500 + Nasdaq)..."):
            df_cto = run_screener(CTO_UNIVERSE, period="6mo", interval="1d", max_workers=10)
        st.session_state["home_cto"]    = df_cto
        st.session_state["home_cto_ts"] = _time.time()
    else:
        df_cto = st.session_state["home_cto"]

    st.markdown("---")

    for label, df_home, color in [
        ("🇫🇷🇪🇺 Top 5 PEA", df_pea, "#3b82f6"),
        ("🇺🇸 Top 5 CTO",   df_cto, "#a855f7"),
    ]:
        st.markdown(f"<h2 style='color:{color};margin-bottom:12px'>{label}</h2>",
                    unsafe_allow_html=True)
        if df_home is None or df_home.empty:
            st.info("Aucun résultat.")
        else:
            top5 = df_home.nlargest(5, "score").reset_index(drop=True)
            MEDALS = ["🥇","🥈","🥉","#4","#5"]
            cols = st.columns(5)
            for i, col in enumerate(cols):
                if i >= len(top5):
                    break
                _render_opp_card(col, top5.iloc[i], f"home_{label}_{i}",
                                 MEDALS[i], "6mo", "1d")
        st.markdown("")


# ═════════════════════════════════════════════════════════════════════════════
elif page == "🔍 Analyse valeur":
    st.markdown("<h1 style='margin-bottom:4px'>🔍 Analyse de valeur</h1>", unsafe_allow_html=True)

    col_a, col_b, col_c = st.columns([2, 2, 1])
    with col_a:
        market_choice = st.selectbox("Marché", list(MARKET_GROUPS.keys()))
    with col_b:
        tmap = MARKET_GROUPS[market_choice]
        ticker = st.selectbox("Valeur", list(tmap.keys()), format_func=lambda t: f"{t} — {tmap[t]}")
    with col_c:
        period = st.selectbox("Période", ["1mo", "3mo", "6mo", "1y", "2y"], index=2, key="period_analyse")

    custom = st.text_input("Ou ticker personnalisé (ex: MC.PA, AAPL)", "")
    if custom.strip():
        ticker = custom.strip().upper()

    with st.expander("⚙️ Indicateurs", expanded=False):
        c1, c2, c3, c4 = st.columns(4)
        show_emas = c1.checkbox("EMAs (20/50/200)", True)
        show_bb   = c2.checkbox("Bollinger", True)
        show_st   = c3.checkbox("SuperTrend", True)
        show_ichi = c4.checkbox("Ichimoku", False)

    with st.spinner(f"Analyse de {ticker}..."):
        df_raw, fund = load_data(ticker, period=period)

    if df_raw is None or df_raw.empty:
        st.error(f"Impossible de charger {ticker}.")
        st.stop()

    df = compute_all_indicators(df_raw)
    score_data = compute_trend_score(df)
    entry = suggest_entry_points(df, ticker)

    current_price = df["Close"].iloc[-1]
    prev_price    = df["Close"].iloc[-2] if len(df) > 1 else current_price
    change_pct    = (current_price - prev_price) / prev_price * 100

    col_title, col_score = st.columns([3, 1])
    with col_title:
        st.markdown(f"<h2 style='margin:0'>{fund.get('name', ticker)}</h2>", unsafe_allow_html=True)
        st.caption(f"{ticker} · {fund.get('exchange','—')} · {fund.get('currency','—')} · {fund.get('sector','—')}")
    with col_score:
        sig = score_data["signal"]
        st.markdown(f"""<div class="score-box">
            <div class="score-num">{score_data['score']}<span style='font-size:18px;color:#64748b'>/100</span></div>
            <div class="signal-badge {SIGNAL_CSS[sig]}">{SIGNAL_LABELS[sig]}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")
    m1, m2, m3, m4, m5, m6 = st.columns(6)
    m1.metric("Prix", f"{current_price:.2f}", f"{change_pct:+.2f}%")
    m2.metric("RSI (14)", f"{df['RSI'].iloc[-1]:.1f}")
    m3.metric("SuperTrend", "🟢 Haussier" if df["ST_bullish"].iloc[-1] else "🔴 Baissier")
    m4.metric("Ichimoku", df["ICH_signal"].iloc[-1].upper())
    h52 = fund.get("fifty_two_week_high")
    l52 = fund.get("fifty_two_week_low")
    if h52: m5.metric("52W High", f"{h52:.2f}", f"{(current_price/h52-1)*100:+.1f}%")
    if l52: m6.metric("52W Low",  f"{l52:.2f}", f"{(current_price/l52-1)*100:+.1f}%")

    st.markdown("---")
    fig = chart_candlestick_full(df, ticker, show_emas=show_emas, show_bollinger=show_bb,
                                  show_supertrend=show_st, show_ichimoku=show_ichi, period_label=period)
    st.plotly_chart(fig, use_container_width=True)

    tab_tech, tab_entry, tab_fund = st.tabs(["📊 Signaux techniques", "🎯 Points d'entrée", "📄 Fondamentaux"])

    with tab_tech:
        st.progress(score_data['score'] / 100, text=f"Score : {score_data['score']}/100")
        col_l, col_r = st.columns(2)
        for i, (label, detail) in enumerate(score_data["details"].items()):
            (col_l if i % 2 == 0 else col_r).markdown(
                f"<div class='metric-card'><b>{label}</b><br>{detail}</div>", unsafe_allow_html=True)

    with tab_entry:
        if entry and entry.get("current_price"):
            col_e1, col_e2, col_e3 = st.columns(3)
            col_e1.metric("Zone entrée basse",  f"{entry['entry_low']:.2f}")
            col_e1.metric("Zone entrée haute",  f"{entry['entry_high']:.2f}")
            col_e2.metric("Stop-loss", f"{entry['stop_loss']:.2f}",
                          f"−{(current_price - entry['stop_loss'])/current_price*100:.1f}%")
            col_e2.metric("ATR (14)", f"{entry['atr']:.2f}")
            col_e3.metric("Target 1", f"{entry['target_1']:.2f}",
                          f"+{(entry['target_1']-current_price)/current_price*100:.1f}%")
            col_e3.metric("Ratio R/R", f"{entry['rr_ratio']:.2f}×",
                          "✅ Favorable" if entry['rr_ratio'] >= 2 else "⚠️")
            st.markdown("#### Niveaux Fibonacci")
            fib_rows = [{"Niveau": k, "Prix": round(v, 2),
                         "Distance": f"{(v-current_price)/current_price*100:+.1f}%",
                         "Rôle": "↑ Résistance" if v > current_price else "↓ Support"}
                        for k, v in entry["fib_levels"].items()]
            st.dataframe(pd.DataFrame(fib_rows), use_container_width=True, hide_index=True)

    with tab_fund:
        col_r, col_d = st.columns([1, 1])
        with col_r:
            st.plotly_chart(chart_fundamental_radar(fund, ticker), use_container_width=True)
        with col_d:
            for section, items in [
                ("Valorisation", [("PER", "pe_ratio", "×", 1), ("PER fwd", "forward_pe", "×", 1),
                                  ("P/B", "price_to_book", "×", 1), ("EV/EBITDA", "ev_to_ebitda", "×", 1)]),
                ("Rentabilité",  [("Marge nette", "profit_margin", "%", 100), ("ROE", "roe", "%", 100),
                                  ("ROA", "roa", "%", 100)]),
                ("Croissance",   [("Croissance CA", "revenue_growth", "%", 100),
                                  ("Dette/FP", "debt_to_equity", "×", 1),
                                  ("Dividende", "dividend_yield", "%", 100), ("Beta", "beta", "", 1)]),
            ]:
                st.markdown(f"**{section}**")
                for label, key, unit, mult in items:
                    val = fund.get(key)
                    if val is not None:
                        disp = f"{val*mult:.1f}{unit}" if mult > 1 else f"{val:.2f}{unit}"
                        st.markdown(f"  `{label}` : **{disp}**")
                st.markdown("")
            rating = fund.get("analyst_rating", "—")
            target = fund.get("target_price")
            cap    = fund.get("market_cap")
            st.markdown("**Analyse**")
            st.markdown(f"  Recommandation : **`{rating.upper()}`**")
            if target:
                upside = (target - current_price) / current_price * 100
                st.markdown(f"  Objectif : **{target:.2f}** ({upside:+.1f}%)")
            if cap:
                st.markdown(f"  Market Cap : **{cap/1e9:.0f} Mds**")


# ═════════════════════════════════════════════════════════════════════════════
elif page == "📊 Screener":
    st.markdown("<h1 style='margin-bottom:4px'>📊 Screener de valeurs</h1>", unsafe_allow_html=True)

    col_a, col_b, col_c = st.columns([2, 1, 1])
    with col_a:
        markets_sel = st.multiselect("Marchés", list(MARKET_GROUPS.keys()), default=["🇫🇷 CAC 40"])
    with col_b:
        min_score = st.slider("Score minimum", 0, 100, 0)
    with col_c:
        TIMEFRAME_MAP = {
            "Journalier (1j)":       ("1d", "6mo"),
            "Hebdomadaire (1sem)":   ("1wk", "2y"),
            "Mensuel (1mois)":       ("1mo", "5y"),
        }
        tf_label = st.selectbox("⏱ Timeframe", list(TIMEFRAME_MAP.keys()), index=0, key="tf_screener")
        tf_interval, tf_period = TIMEFRAME_MAP[tf_label]

    # ── Sélecteur de type d'analyse ──────────────────────────────────────────
    st.markdown("**📐 Type d'analyse**")
    sc1, sc2, sc3, sc4, _ = st.columns([1, 1, 1, 1, 2])
    use_tech  = sc1.checkbox("📊 Technique",    value=True)
    use_fund  = sc2.checkbox("💼 Fondamental",  value=True)
    use_cndl  = sc3.checkbox("🕯 Bougies",      value=True)
    use_anti  = sc4.checkbox("📡 Anticipation", value=False)

    if not use_tech and not use_fund and not use_cndl and not use_anti:
        st.warning("Sélectionnez au moins un type d'analyse.")
        st.stop()

    def _compute_display_score(row):
        t = row.get("score_tech",   0)
        f = row.get("score_fund",   0)
        c = row.get("score_candle", 0)
        a = row.get("score_antici", 0)
        active = [("t", t, use_tech), ("f", f, use_fund),
                  ("c", c, use_cndl), ("a", a, use_anti)]
        sel = [v for _, v, on in active if on]
        n = len(sel)
        if n == 0: return 0
        if n == 1: return sel[0]
        # Pondérations spécifiques pour les combinaisons connues
        if use_tech and use_fund and use_cndl and not use_anti:
            return round(t*0.40 + f*0.40 + c*0.20)
        if use_tech and use_fund and not use_cndl and not use_anti:
            return round(t*0.50 + f*0.50)
        if use_tech and not use_fund and use_cndl and not use_anti:
            return round(t*0.70 + c*0.30)
        if not use_tech and use_fund and use_cndl and not use_anti:
            return round(f*0.70 + c*0.30)
        if use_tech and use_fund and use_cndl and use_anti:
            return round(t*0.30 + f*0.30 + c*0.20 + a*0.20)
        if use_tech and not use_fund and not use_cndl and use_anti:
            return round(t*0.60 + a*0.40)
        # Fallback : moyenne égale
        return round(sum(sel) / n)

    col_d, col_e = st.columns(2)
    reversal_only = col_d.checkbox("Retournements uniquement")
    st_bull_only  = col_e.checkbox("SuperTrend haussier uniquement")

    universe = {}
    for m in markets_sel:
        universe.update(MARKET_GROUPS[m])

    if not universe:
        st.warning("Sélectionnez au moins un marché.")
        st.stop()

    if st.button(f"🚀 Lancer le scan — {len(universe)} valeurs", type="primary", use_container_width=True):
        prog = st.progress(0, "Démarrage...")

        def on_progress(ratio, ticker):
            prog.progress(ratio, f"Analyse {ticker}...")

        df_scan = run_screener(
            universe,
            period=tf_period,
            interval=tf_interval,
            max_workers=8,
            progress_callback=on_progress,
        )
        prog.empty()
        st.session_state["scan_results"] = df_scan
        if df_scan.empty:
            st.error("⚠️ Aucune valeur n'a pu être analysée. Cela peut venir d'un problème "
                      "réseau/yfinance ou d'un accès aux données en cache — réessaie dans "
                      "quelques instants ou avec moins de marchés sélectionnés.")
        else:
            st.success(f"✅ {len(df_scan)} valeurs analysées")

    df_scan = st.session_state.get("scan_results")
    if df_scan is not None and not df_scan.empty:
        df_f = df_scan.copy()

        # Score d'affichage selon sélection T/F/B
        df_f["display_score"] = df_f.apply(_compute_display_score, axis=1)
        df_f = df_f.sort_values("display_score", ascending=False).reset_index(drop=True)

        if reversal_only: df_f = df_f[df_f["is_reversal"]]
        if st_bull_only:  df_f = df_f[df_f["supertrend_bull"]]
        df_f = df_f[df_f["display_score"] >= min_score]

        st.markdown(f"### {len(df_f)} valeurs — résultats")
        tab_chart, tab_table, tab_rev = st.tabs(["📊 Classement", "📋 Tableau", "🔄 Retournements"])

        with tab_chart:
            with st.expander("📊 Voir le classement par score", expanded=False):
                st.plotly_chart(chart_screener_scores(df_f, top_n=20), use_container_width=True)

        with tab_table:
            cols_show = ["ticker","name","price","change_pct","display_score",
                         "score_tech","score_fund","score_candle","signal_label",
                         "rsi","supertrend_bull","ichimoku_signal","above_ema200"]
            avail = [c for c in cols_show if c in df_f.columns]
            def color_score(val):
                try:
                    v = float(val) / 100
                    r = int(255 * (1 - v))
                    g = int(255 * v)
                    return f"background-color: rgb({r},{g},0); color: white"
                except Exception:
                    return ""
            score_cols = [c for c in ["display_score","score_tech","score_fund","score_candle"] if c in avail]
            st.dataframe(df_f[avail].style.map(color_score, subset=score_cols)
                .format({"change_pct": "{:+.1f}%",
                         "display_score": "{:.0f}", "score_tech": "{:.0f}",
                         "score_fund": "{:.0f}", "score_candle": "{:.0f}"}),
                use_container_width=True, hide_index=True)

        with tab_rev:
            revs = df_f[df_f["is_reversal"] == True]
            if revs.empty:
                st.info("Aucun retournement détecté.")
            else:
                for _, r in revs.head(15).iterrows():
                    tags = "".join([f'<span class="rev-tag">{s}</span>' for s in r["reversal_signals"]])
                    chg_col = "#4ade80" if r["change_pct"] >= 0 else "#f87171"
                    st.markdown(f"""<div class="metric-card">
                        <div style="display:flex;justify-content:space-between;align-items:center">
                            <div><b style="font-size:15px">{r['name']}</b>
                                <span style="color:#64748b;font-size:12px;margin-left:8px">{r['ticker']}</span></div>
                            <div style="text-align:right">
                                <b>{r['price']}</b>
                                <span style="color:{chg_col};font-size:12px;margin-left:6px">{r['change_pct']:+.1f}%</span>
                                <span style="background:#1e293b;padding:3px 10px;border-radius:12px;
                                      font-size:12px;margin-left:8px;font-family:monospace">{r['score']}/100</span>
                            </div>
                        </div>
                        <div style="margin-top:8px">{tags}</div>
                    </div>""", unsafe_allow_html=True)

        # ── Évaluation KPIs ───────────────────────────────────────────────────
        st.markdown("<hr style='border:none;border-top:1px solid #2d3f5c;margin:20px 0 12px'>",
                    unsafe_allow_html=True)

        @st.dialog("🧪 Évaluation des KPIs", width="large")
        def _show_kpi_eval(univ):
            st.caption("Corrélation entre chaque score et le rendement réel à J+10 sur les 90 derniers jours.")
            prog = st.progress(0, "Analyse en cours...")
            def _cb(ratio, t): prog.progress(ratio, f"Évaluation {t}...")
            res = run_kpi_evaluation(univ, lookback_days=90, forward_days=10,
                                     max_workers=8, progress_callback=_cb)
            prog.empty()

            if "error" in res:
                st.error(res["error"]); return

            st.success(f"✅ {res['n_tickers']} valeurs analysées · "
                       f"Cutoff : {res['cutoff']} · Horizon : J+{res['forward_days']}")
            st.markdown("---")

            ICONS = {"technique": "📊", "fondamental": "💼",
                     "bougies": "🕯", "anticipation": "📡", "global": "🌐"}
            COLOR = {"✅ Pertinent": "#22c55e", "⚠️ Signal faible": "#facc15",
                     "❌ Non pertinent": "#f87171"}

            cols = st.columns(len(res["correlations"]))
            for col, (k, r) in zip(cols, res["correlations"].items()):
                verdict = res["verdicts"][k]
                col.markdown(
                    f"<div style='text-align:center;background:#1e2a3f;border:1px solid #2d3f5c;"
                    f"border-radius:10px;padding:12px 8px'>"
                    f"<div style='font-size:18px'>{ICONS.get(k,'')}</div>"
                    f"<div style='font-size:11px;color:#94a3b8;margin:4px 0'>{k.capitalize()}</div>"
                    f"<div style='font-size:22px;font-weight:700;font-family:monospace;"
                    f"color:{COLOR[verdict]}'>{r:+.2f}</div>"
                    f"<div style='font-size:11px;color:{COLOR[verdict]};margin-top:4px'>{verdict}</div>"
                    f"</div>", unsafe_allow_html=True
                )

            st.markdown("---")
            st.markdown("**Performance moyenne : top 25% vs bottom 25% des scores**")
            rows = []
            for k, pq in res["perf_quartiles"].items():
                diff = pq["top25_avg"] - pq["bot25_avg"]
                rows.append({
                    "Score": f"{ICONS.get(k,'')} {k.capitalize()}",
                    "Top 25%": f"{pq['top25_avg']:+.2f}%",
                    "Bottom 25%": f"{pq['bot25_avg']:+.2f}%",
                    "Différence": f"{diff:+.2f}%",
                })
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

            # Scatter score_tech vs return
            st.markdown("---")
            st.markdown("**Scatter : score technique vs rendement J+10**")
            import plotly.express as px
            fig = px.scatter(
                res["df"], x="score_tech", y="actual_return",
                hover_data=["name", "score_fund", "score_antici"],
                color="actual_return",
                color_continuous_scale=["#f87171", "#facc15", "#22c55e"],
                labels={"score_tech": "Score technique", "actual_return": "Rendement J+10 (%)"},
                template="plotly_dark",
            )
            fig.update_layout(paper_bgcolor="#1b2436", plot_bgcolor="#1e2a3f",
                              coloraxis_showscale=False, height=350)
            st.plotly_chart(fig, use_container_width=True)

        if st.button("🧪 Évaluer les KPIs", use_container_width=False):
            _show_kpi_eval(universe)

        # ── Opportunités ─────────────────────────────────────────────────────
        st.markdown("<hr style='border:none;border-top:1px solid #2d3f5c;margin:20px 0 20px'>",
                    unsafe_allow_html=True)
        st.markdown("<h2 style='margin-bottom:16px'>🎯 Meilleures opportunités</h2>",
                    unsafe_allow_html=True)

        buy_df = df_f[df_f["display_score"] >= 50].copy()
        if buy_df.empty:
            st.info("Aucune opportunité d'achat dans la sélection filtrée.")
        else:
            buy_df["adj_score"] = buy_df["display_score"] + buy_df["is_reversal"].astype(int) * 5
            top = buy_df.nlargest(12, "adj_score").reset_index(drop=True)
            MEDALS = ["🥇","🥈","🥉"] + [f"#{i+1}" for i in range(3, 12)]

            for row_start in range(0, len(top), 3):
                cols = st.columns(3)
                for col_idx, col in enumerate(cols):
                    i = row_start + col_idx
                    if i >= len(top):
                        break
                    _render_opp_card(col, top.iloc[i], f"sc_{i}", MEDALS[i], tf_period, tf_interval)


# ═════════════════════════════════════════════════════════════════════════════
elif page == "📰 Marché":
    st.markdown("<h1 style='margin-bottom:4px'>📰 Vue d'ensemble du marché</h1>", unsafe_allow_html=True)

    # Mapping label → (ticker yfinance, prix_démo, trend_démo, vol_démo)
    INDICES_CFG = [
        ("🇫🇷 CAC 40",      "^FCHI",     7800,  0.0002,  0.010),
        ("🇩🇪 DAX",          "^GDAXI",   18200,  0.0003,  0.011),
        ("🇬🇧 FTSE 100",     "^FTSE",     8050,  0.0001,  0.009),
        ("🇺🇸 S&P 500",      "^GSPC",     5280,  0.0004,  0.010),
        ("🇺🇸 Nasdaq 100",   "^NDX",     18500,  0.0005,  0.013),
        ("🌍 Euro Stoxx 50", "^STOXX50E", 5020,  0.0002,  0.010),
        ("💰 Gold",           "GC=F",     2340,  0.0001,  0.008),
        ("🛢️ WTI Oil",       "CL=F",       78, -0.0001,  0.015),
        ("🇺🇸 Bond 10Y",     "^TNX",      4.35, -0.0002,  0.005),
    ]

    st.markdown("### Indices & Matières premières")
    cols = st.columns(3)
    for i, (label, ticker_idx, base, trend, vol) in enumerate(INDICES_CFG):
        try:
            df_idx, _ = load_data(ticker_idx, period="5d")
            if df_idx is None or len(df_idx) < 2:
                raise ValueError("Données insuffisantes")
            price = df_idx["Close"].iloc[-1]
            chg   = (df_idx["Close"].iloc[-1] - df_idx["Close"].iloc[-2]) / df_idx["Close"].iloc[-2] * 100
        except Exception:
            # Fallback si yfinance indisponible
            df_idx = generate_realistic_ohlcv(ticker_idx, days=5, start_price=base, trend=trend, volatility=vol)
            price = df_idx["Close"].iloc[-1]
            chg   = (df_idx["Close"].iloc[-1] - df_idx["Close"].iloc[-2]) / df_idx["Close"].iloc[-2] * 100
        cols[i % 3].metric(label, f"{price:,.2f}", f"{chg:+.2f}%")

    st.markdown("---")
    col_title_m, col_period_m = st.columns([3, 1])
    with col_title_m:
        st.markdown("### CAC 40 — Analyse technique")
    with col_period_m:
        period = st.selectbox("Période", ["1mo", "3mo", "6mo", "1y", "2y"], index=2, key="period_marche")

    df_cac_raw, _ = load_data("^FCHI", period=period)
    if df_cac_raw is None or len(df_cac_raw) < 60:
        st.error("Impossible de charger les données du CAC 40. Vérifiez votre connexion.")
        st.stop()
    df_cac_ind = compute_all_indicators(df_cac_raw)
    sc_cac = compute_trend_score(df_cac_ind)

    col_c1, col_c2 = st.columns([3, 1])
    with col_c1:
        fig_cac = chart_candlestick_full(df_cac_ind, "CAC 40", show_emas=True,
                                          show_bollinger=True, show_supertrend=True, period_label=period)
        st.plotly_chart(fig_cac, use_container_width=True)
    with col_c2:
        sig_c = sc_cac["signal"]
        st.markdown(f"""<div class="score-box" style="margin-top:60px">
            <div style="font-size:13px;color:#64748b;margin-bottom:8px">Score CAC 40</div>
            <div class="score-num">{sc_cac['score']}<span style='font-size:16px;color:#64748b'>/100</span></div>
            <div class="signal-badge {SIGNAL_CSS[sig_c]}">{SIGNAL_LABELS[sig_c]}</div>
        </div>""", unsafe_allow_html=True)
        st.markdown("---")
        for label, detail in sc_cac["details"].items():
            st.caption(f"{label}: {detail}")
