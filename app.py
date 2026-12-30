"""
Bourse Analyzer — tableau de bord boursier personnel.

Organisation : une recherche en haut, un menu, et des listes de valeurs.
Toucher une valeur ouvre sa fiche par-dessus la page (show_sheet).

Lancez avec : streamlit run app.py
"""

import os
import sys
from datetime import datetime
from html import escape
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.universe import ALL_TICKERS, MARKET_GROUPS, TICKER_MARKET
from data.fetcher import fetch_fundamentals, fetch_next_earnings, fetch_ohlcv, slice_period
from indicators.engine import (combine_scores, compute_all_indicators, compute_trend_score,
                               signal_from_score)
from screener.backtester import run_kpi_evaluation
from screener.market import evaluate_state, market_states
from screener.scanner import SIGNAL_LABELS, run_screener, scan_ticker
from ui.charts import chart_candlestick_full, chart_fundamental_radar, sparkline_html
from ui.style import CSS

st.set_page_config(page_title="Bourse Analyzer", page_icon="📈", layout="centered",
                   initial_sidebar_state="auto")
st.html(f"<style>{CSS}</style>")

IS_MOBILE = "Mobi" in (st.context.headers.get("User-Agent") or "")
CACHE_TTL = 900   # 15 min

PERIODS = {"1mo": "1 mois", "3mo": "3 mois", "6mo": "6 mois", "1y": "1 an", "2y": "2 ans"}
TIMEFRAMES = {"Journalier": "1d", "Hebdomadaire": "1wk", "Mensuel": "1mo"}
SCORES = {"tech": "Tendance", "fund": "Fondamental", "candle": "Bougies",
          "antici": "Anticipation", "rebound": "Rebond"}
SCORE_COLORS = {"tech": "#3b82f6", "fund": "#a855f7", "candle": "#f59e0b",
                "antici": "#10b981", "rebound": "#f43f5e"}
RATINGS = {
    "strong_buy": "Achat fort", "buy": "Achat", "outperform": "Surperformance", "overweight": "Surpondérer",
    "hold": "Conserver", "neutral": "Neutre", "underperform": "Sous-performance",
    "underweight": "Sous-pondérer", "sell": "Vente", "strong_sell": "Vente forte",
}
SECTORS = {
    "Technology": "Technologie", "Financial Services": "Finance", "Healthcare": "Santé",
    "Energy": "Énergie", "Consumer Cyclical": "Conso. cyclique", "Consumer Defensive": "Conso. de base",
    "Industrials": "Industrie", "Basic Materials": "Matériaux", "Real Estate": "Immobilier",
    "Utilities": "Services publics", "Communication Services": "Communication",
}
INDICES = {
    "CAC 40": "^FCHI", "Euro Stoxx 50": "^STOXX50E", "DAX": "^GDAXI", "FTSE 100": "^FTSE",
    "S&P 500": "^GSPC", "Nasdaq 100": "^NDX", "Or": "GC=F", "Pétrole WTI": "CL=F", "Taux US 10 ans": "^TNX",
}
HOME = {"PEA": ["🇫🇷 CAC 40", "🇪🇺 Euro Stoxx 50"], "CTO": ["🇺🇸 S&P 500 Top", "🚀 Nasdaq Tech"]}
HOME_ZONE = {"PEA": "Europe", "CTO": "États-Unis"}   # zone de référence de chaque univers

STATE_TEXT = {
    "Favorable": "La plupart des signaux sont bien orientés.",
    "Mitigé":    "Signaux partagés : le marché n'a pas de direction claire.",
    "Dégradé":   "La plupart des signaux sont mal orientés : prudence.",
}
SIGNAL_HELP = {
    "Tendance": "L'indice est-il au-dessus de ses moyennes 50 et 200 jours ? C'est le repère de fond le plus suivi.",
    "Participation": "Part des valeurs au-dessus de leur moyenne 200 jours. Sous 50 %, la hausse repose sur peu de titres.",
    "Nervosité": "Le VIX mesure les variations attendues sur le marché américain. Sous 15, calme ; au-dessus de 25, tension.",
    "Crédit": "Obligations d'entreprises risquées face aux obligations d'État américaines. "
              "Quand les premières décrochent, les prêteurs se méfient.",
    "Plus hauts / plus bas": "Sur la dernière semaine, nombre de valeurs à leur plus haut d'un an contre celles à leur plus bas.",
}

# Filtres d'Explorer : 0, liste vide ou False = inactif
NO_FILTER = {"min_score": 0, "reversal": False, "supertrend": False, "cap": 0.0, "turnover": 0.0,
             "per": 0.0, "roe": 0.0, "dividend": 0.0, "dist_high": 0, "sectors": []}
STRATEGIES = {
    "Équilibré":          (["tech", "fund", "candle"], {}),
    "Tendance":           (["tech", "candle"], {"min_score": 60, "supertrend": True, "dist_high": 10}),
    "Rebond":             (["rebound"], {"min_score": 40}),
    "Rendement":          (["fund"], {"min_score": 50, "dividend": 4.0}),
    "Qualité à bon prix": (["fund"], {"min_score": 60, "per": 18.0, "roe": 15.0}),
}


# ─── Données ─────────────────────────────────────────────────────────────────

@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def _scan_market(market: str, interval: str) -> pd.DataFrame:
    """Scan d'un marché, partagé entre les pages et les visites."""
    df = run_screener(MARKET_GROUPS[market], interval=interval)
    if df.empty:
        raise ValueError("Aucune donnée reçue")   # une erreur n'est pas mise en cache
    return df.assign(scanned_at=f"{datetime.now(ZoneInfo('Europe/Paris')):%H:%M}")


def scan(markets: list, interval: str = "1d") -> pd.DataFrame:
    frames, failed = [], []
    for market in markets:
        with st.spinner(f"Analyse de {market}…"):
            try:
                frames.append(_scan_market(market, interval))
            except ValueError:
                failed.append(market)
    if failed:
        st.error(f"Yahoo Finance ne répond pas pour {', '.join(failed)}. Réessaie dans quelques minutes.")
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True).drop_duplicates("ticker")


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def _market_states() -> dict:
    states = market_states()
    if not any(states.values()):
        raise ValueError("Aucune donnée reçue")
    return states


@st.cache_data(ttl=86400, show_spinner=False)
def _evaluate_state(zone: str) -> dict:
    result = evaluate_state(zone)
    if "error" in result:
        raise ValueError(result["error"])
    return result


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def _index_quotes() -> dict:
    quotes = {}
    for label, ticker in INDICES.items():
        df = fetch_ohlcv(ticker)
        if df is not None and len(df) >= 2:
            last, prev = df["Close"].iloc[-1], df["Close"].iloc[-2]
            quotes[label] = (last, (last / prev - 1) * 100)
    if not quotes:
        raise ValueError("Aucune donnée reçue")
    return quotes


# ─── Affichage ───────────────────────────────────────────────────────────────

def _num(value, fmt="{:.1f}", scale=1):
    return "—" if value is None or pd.isna(value) else fmt.format(value * scale)


def _change(value):
    return f'<span class="{"up" if value >= 0 else "down"}">{value:+.1f} %</span>'


def _delta(points, suffix):
    return f"{points:+d}{suffix}" if points else "stable"


def _open(ticker):
    st.session_state["sheet"] = ticker


def show_row(row, key):
    """Une valeur sur une ligne. Un bouton invisible couvre la ligne : tout est cliquable."""
    with st.container(key=f"row_{key}"):
        st.html(f"""<div class="row">
            <div class="row-name">{escape(row['name'])}
                <small>{escape(SECTORS.get(row['sector'], row['sector'] or '—'))}</small></div>
            <div class="row-spark">{sparkline_html(row['spark'])}</div>
            <div class="row-price">{row['price']:.2f}<small>{_change(row['change_pct'])}</small></div>
            <div class="score {row['signal']}">{row['score']:.0f}</div>
        </div>""")
        st.button(f"Ouvrir {row['name']}", key=f"open_{key}", on_click=_open, args=(row["ticker"],))


def show_freshness(df):
    st.caption(f"Cours au {df['last_bar'].max():%d/%m/%Y} · analyse de {df['scanned_at'].max()}")


def show_indices():
    try:
        quotes = _index_quotes()
    except ValueError:
        st.caption("Indices indisponibles pour le moment.")
        return
    cells = "".join(
        f'<div class="index"><small>{escape(label)}</small>'
        + (f"<b>{quotes[label][0]:,.2f}</b>".replace(",", " ") + _change(quotes[label][1])
           if label in quotes else "<b>—</b>") + "</div>"
        for label in INDICES)
    st.html(f'<div class="indices">{cells}</div>')


def _details_html(details):
    return "".join(f"<div class='kv'><span>{escape(k)}</span><span>{escape(str(v))}</span></div>"
                   for k, v in details.items())


def _sheet_body(ticker, name):
    """Fiche d'une valeur : résumé, graphique, notes, niveaux et chiffres clés."""
    with st.spinner("Chargement…"):
        row = scan_ticker(ticker, name)
    if row is None:
        st.error(f"Impossible d'analyser {ticker} : code inconnu, données indisponibles "
                 "ou moins de 60 séances de cotation.")
        return
    fund = fetch_fundamentals(ticker)
    place = " · ".join(x for x in [ticker, TICKER_MARKET.get(ticker, ""), SECTORS.get(row["sector"], "")] if x)
    st.html(f"""<div class="sheet-head"><div><small>{escape(place)}</small>
        <div class="sheet-price">{row['price']:.2f} {escape(str(fund.get('currency') or ''))} {_change(row['change_pct'])}</div>
        <span>{row['signal_label']}</span></div><div class="score big {row['signal']}">{row['score']}</div></div>""")

    view = st.segmented_control("Vue", ["Graphique", "Notes", "Niveaux", "Chiffres"], default="Graphique",
                                label_visibility="collapsed", width="stretch") or "Graphique"

    if view == "Graphique":
        slot = st.container()
        period = st.segmented_control("Période", list(PERIODS), format_func=PERIODS.get, default="6mo",
                                      label_visibility="collapsed", width="stretch") or "6mo"
        with st.expander("Indicateurs affichés"):
            layers = st.pills("Indicateurs", ["Moyennes mobiles", "Bollinger", "SuperTrend", "Ichimoku", "Niveaux"],
                              default=["Moyennes mobiles", "SuperTrend", "Niveaux"], selection_mode="multi",
                              label_visibility="collapsed")
        df = slice_period(compute_all_indicators(fetch_ohlcv(ticker)), period)
        slot.plotly_chart(chart_candlestick_full(
            df, ticker, show_emas="Moyennes mobiles" in layers, show_bollinger="Bollinger" in layers,
            show_supertrend="SuperTrend" in layers, show_ichimoku="Ichimoku" in layers,
            entry=row["entry"] if "Niveaux" in layers else None,
            period_label=PERIODS[period], compact=IS_MOBILE), config={"displayModeBar": not IS_MOBILE})

    elif view == "Notes":
        if row["reversal_signals"]:
            st.caption("Signaux récents : " + " · ".join(row["reversal_signals"]))
        bars = ""
        for key, label in SCORES.items():
            value = row[f"score_{key}"]
            bars += (f"<div class='bar'><span>{label}</span><div><i style='width:{value or 0}%;"
                     f"background:{SCORE_COLORS[key]}'></i></div><b>{'N/D' if value is None else value}</b></div>")
        st.html(bars)
        chosen = st.pills("Détail", list(SCORES), format_func=SCORES.get, default="tech",
                          label_visibility="collapsed") or "tech"
        st.html(_details_html(row[f"details_{chosen}"]))

    elif view == "Niveaux":
        e = row["entry"]
        price = row["price"]
        st.html(_details_html({
            "Zone d'entrée": f"{e['entry_low']:.2f} – {e['entry_high']:.2f}",
            "Stop": f"{e['stop_loss']:.2f} ({(e['stop_loss'] / price - 1) * 100:+.1f} %)",
            "Cible": f"{e['target_1']:.2f} ({(e['target_1'] / price - 1) * 100:+.1f} %)",
            "Cible haute": f"{e['target_2']:.2f} ({(e['target_2'] / price - 1) * 100:+.1f} %)",
            "Gain / risque depuis l'entrée basse": f"{e['rr_ratio']:.1f}×",
        }))
        if row["triggers"]:
            st.caption("Prochains seuils : " + " · ".join(label for _, label in row["triggers"]))
        with st.expander("Niveaux de Fibonacci"):
            st.html(_details_html({k: f"{v:.2f} ({(v / price - 1) * 100:+.1f} %)"
                                   for k, v in e["fib_levels"].items()}))
        st.caption("Niveaux calculés automatiquement, à titre indicatif : ce n'est pas un conseil.")

    else:
        target = fund.get("target_price")
        st.html(_details_html({
            "Capitalisation": row["market_cap_str"],
            "PER": _num(fund.get("pe_ratio"), "{:.1f}×"), "PER prévu": _num(fund.get("forward_pe"), "{:.1f}×"),
            "Cours / actif net": _num(fund.get("price_to_book"), "{:.1f}×"),
            "VE / EBITDA": _num(fund.get("ev_to_ebitda"), "{:.1f}×"),
            "ROE": _num(fund.get("roe"), "{:.1f} %", 100),
            "Marge nette": _num(fund.get("profit_margin"), "{:.1f} %", 100),
            "Croissance du CA": _num(fund.get("revenue_growth"), "{:+.1f} %", 100),
            "Dette / fonds propres": _num(fund.get("debt_to_equity"), "{:.0f} %"),
            "Dividende": _num(fund.get("dividend_yield"), "{:.1f} %", 100),
            "Bêta": _num(fund.get("beta"), "{:.2f}"),
            "Plus bas / plus haut 52 sem.": f"{_num(fund.get('fifty_two_week_low'), '{:.2f}')} – "
                                            f"{_num(fund.get('fifty_two_week_high'), '{:.2f}')}",
            "Avis des analystes": RATINGS.get(str(fund.get("analyst_rating")).lower(), "—"),
            "Objectif des analystes": "—" if not target else f"{target:.2f} ({(target / row['price'] - 1) * 100:+.1f} %)",
            "Prochains résultats": fetch_next_earnings(ticker) or "—",
        }))
        with st.expander("Profil en radar"):
            st.plotly_chart(chart_fundamental_radar(fund, ticker), config={"displayModeBar": False})


def show_sheet(ticker):
    name = ALL_TICKERS.get(ticker) or fetch_fundamentals(ticker).get("name") or ticker
    st.dialog(name, width="large")(_sheet_body)(ticker, name)


# ─── Pages ───────────────────────────────────────────────────────────────────

def _pick_zone(zone):
    st.session_state["zone"] = zone


def show_market_state():
    """Verdict de la zone choisie, ses cinq signaux, puis les autres zones."""
    try:
        with st.spinner("Lecture des marchés…"):
            states = _market_states()
    except ValueError:
        st.error("État du marché indisponible : Yahoo Finance ne répond pas. Réessaie dans quelques minutes.")
        return {}
    zone = st.session_state.setdefault("zone", "Europe")
    if not states[zone]:
        zone = next(z for z, state in states.items() if state)
    state = states[zone]

    st.html(f"""<div class="verdict {state['status']}">
        <div class="verdict-top"><div><small>{zone} · cours au {state['date']:%d/%m}</small><b>{state['status']}</b></div>
            <div class="verdict-num"><b>{state['score']}</b><small>/100</small>
                <small class="block">{_delta(state['delta'], ' en une semaine')}</small></div></div>
        <div class="gauge"><i style="left:{state['score']}%"></i></div>
        <div>{STATE_TEXT[state['status']]}</div></div>""")

    for i, signal in enumerate(state["signals"]):
        with st.container(key=f"sig_{i}"):
            with st.expander(f":small[**{signal['name']}**]  ·  {signal['text']}",
                             icon={"Favorable": "🟢", "Mitigé": "🟠", "Dégradé": "🔴"}.get(signal["status"], "⚪")):
                st.caption(SIGNAL_HELP[signal["name"]])
    if state["changes"]:
        st.caption("**Cette semaine** · " + " · ".join(state["changes"]))

    st.markdown("##### Par zone")
    for name, other in states.items():
        if other is None:
            st.caption(f"{name} : indisponible")
            continue
        with st.container(key=f"row_zone_{list(states).index(name)}"):
            st.html(f"""<div class="zone"><div class="row-name">{name}<small>{other['status']}</small></div>
                <div class="row-spark">{sparkline_html(other['spark'])}</div>
                <div class="row-price"><small>{_delta(other['delta'], ' sem.')}</small></div>
                <div class="score {other['status']}">{other['score']}</div></div>""")
            st.button(f"Voir {name}", key=f"open_zone_{name}", on_click=_pick_zone, args=(name,))
    if st.button("Cette note est-elle utile ?", type="tertiary", icon=":material/science:"):
        _state_dialog(zone)
    return states


@st.dialog("Cette note est-elle utile ?", width="large")
def _state_dialog(zone):
    st.caption(f"Ce qui s'est passé après chaque état, zone {zone}, sur les dix dernières années.")
    try:
        with st.spinner("Calcul sur dix ans, environ une minute…"):
            res = _evaluate_state(zone)
    except ValueError as e:
        st.error(str(e))
        return
    body = "".join(
        f"<tr><td><span class='tag {r['status']}'>{r['status']}</span><small>{r['share']:.0%} du temps · "
        f"{r['episodes']} épisodes</small></td><td>{r['ret']:+.1f} %</td><td>{r['win']:.0%}</td>"
        f"<td>{r['worst']:.1f} %</td></tr>" for r in res["rows"])
    st.html(f"<table class='tbl'><tr><th>État</th><th>Gain moyen</th><th>En hausse</th><th>Creux moyen</th></tr>{body}</table>")
    st.caption(f"{res['index']}, dans les {res['horizon']} séances suivantes (environ un mois).")
    st.caption(f"De {res['start']} à {res['end']}. La note est utile si les creux sont nettement plus profonds en état "
               "dégradé. Un marché peut aussi rebondir fort depuis un état dégradé. Avec peu d'épisodes, on ne peut pas "
               "conclure. Les listes actuelles excluent les valeurs sorties des indices, ce qui embellit la participation passée.")


def _toggle_picks():
    st.session_state["show_picks"] = not st.session_state["show_picks"]


def show_picks(states):
    """Meilleures opportunités, masquables. Masquées, elles ne sont pas calculées."""
    shown = st.session_state.setdefault("show_picks", True)
    with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        st.markdown("##### Opportunités", width="content")
        st.button("Masquer" if shown else "Afficher", key="toggle_picks", on_click=_toggle_picks, type="tertiary",
                  icon=":material/visibility_off:" if shown else ":material/visibility:")
    if not shown:
        return
    universe = st.segmented_control("Univers", list(HOME), default="PEA", key="home_universe",
                                    label_visibility="collapsed", width="stretch") or "PEA"
    state = states.get(HOME_ZONE[universe])
    if state and state["status"] == "Dégradé":
        st.warning(f"Marché dégradé ({HOME_ZONE[universe]}) : les notes ci-dessous sont moins sûres.")
    df = scan(HOME[universe])
    if df.empty:
        return
    st.caption("Les mieux notées")
    for i, row in df.nlargest(5, "score").reset_index(drop=True).iterrows():
        show_row(row, f"top_{i}")
    rebound = df[df["score_rebound"] >= 40].nlargest(3, "score_rebound").reset_index(drop=True)
    if not rebound.empty:
        st.caption("Signes de rebond")
    for i, row in rebound.iterrows():
        score = row["score_rebound"]
        show_row({**row, "score": score, "signal": signal_from_score(score)}, f"reb_{i}")
    show_freshness(df)


def page_home():
    show_picks(show_market_state())


def _explore_state():
    return st.session_state.setdefault("explore", {
        "markets": ["🇫🇷 CAC 40"], "timeframe": "Journalier",
        "scores": STRATEGIES["Équilibré"][0], "filters": dict(NO_FILTER)})


def _apply_strategy():
    scores, filters = STRATEGIES[st.session_state["strategy"] or "Équilibré"]
    _explore_state().update(scores=scores, filters={**NO_FILTER, **filters})
    st.session_state["shown"] = 20


@st.dialog("Filtres")
def _filter_dialog():
    """Rien ne s'applique avant « Voir les valeurs » : un seul recalcul."""
    state = _explore_state()
    f = state["filters"]
    markets = st.multiselect("Marchés", list(MARKET_GROUPS), default=state["markets"])
    sectors = st.multiselect("Secteurs", list(SECTORS), default=f["sectors"], format_func=SECTORS.get,
                             placeholder="Tous")
    min_score = st.slider("Note minimum", 0, 100, f["min_score"], step=5)
    per = st.slider("PER maximum (0 = sans limite)", 0, 50, int(f["per"]))
    dividend = st.slider("Dividende minimum (%)", 0.0, 10.0, float(f["dividend"]), step=0.5)
    with st.expander("Plus de critères"):
        roe = st.slider("ROE minimum (%)", 0, 40, int(f["roe"]))
        dist = st.slider("Écart maximum au plus haut 52 sem. (%, 0 = sans limite)", 0, 60, f["dist_high"])
        cap = st.number_input("Capitalisation minimum (Mds, devise locale)", 0.0, value=f["cap"], step=1.0)
        turnover = st.number_input("Échanges quotidiens minimum (M, devise locale)", 0.0, value=f["turnover"], step=1.0)
        supertrend = st.toggle("SuperTrend haussier", f["supertrend"])
        reversal = st.toggle("Au moins 2 signaux de retournement", f["reversal"])
        scores = st.pills("Notes prises en compte", list(SCORES), default=state["scores"],
                          format_func=SCORES.get, selection_mode="multi")
        timeframe = st.segmented_control("Unité de temps", list(TIMEFRAMES), default=state["timeframe"])
    st.caption("Une valeur dont la donnée est inconnue est écartée quand le critère est actif.")
    if st.button("Voir les valeurs", type="primary", width="stretch"):
        if not markets or not scores:
            st.error("Choisis au moins un marché et une note.")
            return
        state.update(markets=markets, scores=scores, timeframe=timeframe or "Journalier", filters={
            "min_score": min_score, "reversal": reversal, "supertrend": supertrend, "cap": cap,
            "turnover": turnover, "per": float(per), "roe": float(roe), "dividend": dividend,
            "dist_high": dist, "sectors": sectors})
        st.session_state["shown"] = 20
        st.rerun()


def _apply_filters(df, f):
    num = lambda col: pd.to_numeric(df[col], errors="coerce")
    keep = df["score"] >= f["min_score"]
    if f["reversal"]:   keep &= df["is_reversal"]
    if f["supertrend"]: keep &= df["supertrend_bull"]
    if f["cap"]:        keep &= num("market_cap") >= f["cap"] * 1e9
    if f["turnover"]:   keep &= num("turnover") >= f["turnover"] * 1e6
    if f["per"]:        keep &= num("pe_ratio").between(0, f["per"], inclusive="right")
    if f["roe"]:        keep &= num("roe") * 100 >= f["roe"]
    if f["dividend"]:   keep &= num("dividend_yield") * 100 >= f["dividend"]
    if f["dist_high"]:  keep &= num("dist_high") >= -f["dist_high"]
    if f["sectors"]:    keep &= df["sector"].isin(f["sectors"])
    return df[keep]


def _show_table(df):
    table = df.assign(sector=df["sector"].map(lambda s: SECTORS.get(s, s)),
                      dividend_yield=pd.to_numeric(df["dividend_yield"], errors="coerce") * 100)
    bar = lambda label: st.column_config.ProgressColumn(label, min_value=0, max_value=100, format="%d")
    num = lambda label, fmt: st.column_config.NumberColumn(label, format=fmt)
    columns = {
        "name": "Valeur", "ticker": "Code", "score": bar("Note"), "signal_label": "Signal",
        "price": num("Prix", "%.2f"), "change_pct": num("Variation", "%+.1f %%"),
        **{f"score_{k}": bar(label) for k, label in SCORES.items()},
        "sector": "Secteur", "market_cap_str": "Capitalisation", "pe_ratio": num("PER", "%.1f"),
        "dividend_yield": num("Dividende", "%.1f %%"), "dist_high": num("Écart plus haut 52 s.", "%.1f %%"),
        "rsi": num("RSI", "%.0f"),
    }
    st.dataframe(table[list(columns)], column_config=columns, hide_index=True)


@st.dialog("Ces notes sont-elles fiables ?", width="large")
def _reliability_dialog(universe):
    st.caption("Les valeurs les mieux notées ont-elles ensuite mieux performé que les autres ?")
    bar = st.progress(0, "Analyse en cours…")
    res = run_kpi_evaluation(universe, progress_callback=lambda r, t: bar.progress(r, f"Évaluation {t}…"))
    bar.empty()
    if "error" in res:
        st.error(res["error"])
        return
    st.caption(f"{res['n_tickers']} valeurs · {res['n_dates']} dates du {res['start']} au {res['end']} · "
               f"rendement à {res['forward_days']} séances")
    st.dataframe(pd.DataFrame([{
        "Note": k.capitalize(), "Verdict": r["verdict"], "Corrélation": f"{r['ic']:+.3f}",
        "Dates gagnantes": f"{r['hit']:.0%}",
        "Écart meilleures / moins bonnes": "N/D" if r["gap"] is None else f"{r['gap']:+.2f} pt",
    } for k, r in res["results"].items()]), hide_index=True)
    st.caption("En bourse, une corrélation moyenne de 0,05 est déjà un bon résultat. "
               "La note fondamentale n'est pas testée : ses valeurs passées ne sont pas disponibles. "
               "Les listes actuelles excluent les valeurs sorties des indices, ce qui embellit un peu les résultats.")


def page_explore():
    state = _explore_state()
    st.session_state.setdefault("strategy", "Équilibré")
    st.pills("Stratégie", list(STRATEGIES), key="strategy", on_change=_apply_strategy,
             label_visibility="collapsed")

    df = scan(state["markets"], TIMEFRAMES[state["timeframe"]])
    if df.empty:
        return
    df["score"]        = df.apply(lambda r: combine_scores({k: r[f"score_{k}"] for k in state["scores"]}), axis=1)
    df["signal"]       = df["score"].map(signal_from_score)
    df["signal_label"] = df["signal"].map(SIGNAL_LABELS)
    found = _apply_filters(df, state["filters"]).sort_values("score", ascending=False).reset_index(drop=True)

    active = sum(bool(v) for v in state["filters"].values())
    with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        st.markdown(f"**{len(found)}** sur {len(df)} valeurs", width="content")
        if st.button(f"Filtres · {active}" if active else "Filtres", icon=":material/tune:"):
            _filter_dialog()
    st.caption(" · ".join(state["markets"]))

    if found.empty:
        st.info("Aucune valeur ne passe ces critères. Élargis les filtres ou ajoute un marché.")
    shown = st.session_state.setdefault("shown", 20)
    for i, row in found.head(shown).iterrows():
        show_row(row, f"exp_{i}")
    if len(found) > shown and st.button(f"Afficher plus ({len(found) - shown})", width="stretch"):
        st.session_state["shown"] = shown + 20
        st.rerun()
    show_freshness(df)

    if not found.empty:
        with st.expander("Voir en tableau"):
            _show_table(found)
    if st.button("Ces notes sont-elles fiables ?", type="tertiary", icon=":material/science:"):
        _reliability_dialog({t: n for m in state["markets"] for t, n in MARKET_GROUPS[m].items()})


def page_market():
    show_indices()
    label = st.pills("Indice", list(INDICES), default="CAC 40", label_visibility="collapsed") or "CAC 40"
    df = fetch_ohlcv(INDICES[label])
    if df is None or len(df) < 60:
        st.error(f"Données indisponibles pour {label}. Réessaie dans quelques minutes.")
        return
    df = compute_all_indicators(df)
    trend = compute_trend_score(df)
    slot = st.container()
    period = st.segmented_control("Période", list(PERIODS), format_func=PERIODS.get, default="6mo",
                                  label_visibility="collapsed", width="stretch") or "6mo"
    slot.plotly_chart(chart_candlestick_full(slice_period(df, period), label, show_bollinger=False,
                                             period_label=PERIODS[period], compact=IS_MOBILE),
                      config={"displayModeBar": not IS_MOBILE})
    with st.expander(f"Tendance : {trend['score']}/100 · {SIGNAL_LABELS[trend['signal']]}"):
        st.html(_details_html(trend["details"]))

    st.markdown("##### Secteurs sur un mois")
    universe = st.segmented_control("Zone", list(HOME), default="PEA", key="sector_universe",
                                    format_func=HOME_ZONE.get, label_visibility="collapsed", width="stretch") or "PEA"
    scanned = scan(HOME[universe])
    if not scanned.empty:
        month = scanned["spark"].map(lambda s: (s[-1] / s[-22] - 1) * 100 if len(s) >= 22 else None)
        moves = month.groupby(scanned["sector"]).agg(["mean", "count"]).query("count >= 2").sort_values("mean", ascending=False)
        tone = lambda v: "strong_buy" if v > 2 else "buy" if v >= 0 else "sell" if v > -2 else "strong_sell"
        st.html('<div class="tiles">' + "".join(
            f'<div class="{tone(m["mean"])}"><b>{m["mean"]:+.1f} %</b>{escape(SECTORS.get(sector, sector))}'
            f'<small>{m["count"]:.0f} valeurs</small></div>' for sector, m in moves.iterrows()) + "</div>")


# Ajouter une page = ajouter une ligne ici
PAGES = {
    "Accueil":  (":material/home:", page_home),
    "Explorer": (":material/search_insights:", page_explore),
    "Marché":   (":material/show_chart:", page_market),
}


# ─── Navigation ──────────────────────────────────────────────────────────────

def _go(target):
    st.session_state["page"] = target


def _refresh():
    _market_states.clear()
    _scan_market.clear()
    _index_quotes.clear()


def _menu(prefix):
    for label, (icon, _) in PAGES.items():
        st.button(label, icon=icon, key=f"{prefix}_{label}", on_click=_go, args=(label,), width="stretch",
                  type="primary" if label == page else "tertiary")
    st.button("Actualiser les données", icon=":material/refresh:", key=f"{prefix}_refresh",
              on_click=_refresh, width="stretch", type="tertiary")


def _on_search():
    picked = st.session_state["search"]
    st.session_state["search"] = None
    if not picked:
        return
    if picked not in ALL_TICKERS:          # texte libre : début de nom connu, sinon code Yahoo
        text = picked.strip()
        names = [t for t, n in ALL_TICKERS.items() if len(text) >= 3 and n.lower().startswith(text.lower())]
        picked = names[0] if names else text.upper()
    _open(picked)


page = st.session_state.setdefault("page", "Accueil")

with st.sidebar:                          # ordinateur
    st.markdown("### 📈 Bourse Analyzer")
    _menu("side")
with st.container(key="topbar", horizontal=True, vertical_alignment="center"):
    with st.container(key="burger", width="content"):     # téléphone
        # La clé change avec la page : le menu se referme après un choix
        with st.popover("", icon=":material/menu:", help="Menu", key=f"menu_{page}"):
            _menu("fab")
    st.selectbox("Chercher une valeur", list(ALL_TICKERS), index=None, key="search", on_change=_on_search,
                 format_func=lambda t: f"{ALL_TICKERS[t]} · {t}" if t in ALL_TICKERS else t,
                 placeholder="Chercher une valeur", accept_new_options=True, label_visibility="collapsed")

PAGES[page][1]()

if ticker := st.session_state.pop("sheet", None):
    show_sheet(ticker)
