"""
Module de visualisation — Graphiques Plotly interactifs
Chandeliers japonais + indicateurs techniques superposés
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots


THEME = {
    "bg": "#1b2436",
    "paper": "#1b2436",
    "grid": "#33405c",
    "text": "#eaf0fa",
    "bull": "#22c55e",
    "bear": "#ef4444",
    "neutral": "#94a3b8",
    "macd": "#818cf8",
    "signal": "#f59e0b",
    "rsi": "#22d3ee",
    "volume": "#334155",
    "ema20": "#fbbf24",
    "ema50": "#a78bfa",
    "ema100": "#34d399",
    "ema200": "#f87171",
}


def _base_layout(title: str, height: int = 800) -> dict:
    return dict(
        template="plotly_dark",
        paper_bgcolor=THEME["paper"],
        plot_bgcolor=THEME["bg"],
        font=dict(color=THEME["text"], family="'IBM Plex Mono', monospace", size=11),
        title=dict(text=title, font=dict(size=16, color=THEME["text"]), x=0.02),
        height=height,
        margin=dict(l=10, r=10, t=50, b=10),
        xaxis=dict(
            showgrid=True, gridcolor=THEME["grid"], gridwidth=0.5,
            showspikes=True, spikecolor=THEME["neutral"], spikethickness=1,
            rangeslider=dict(visible=False),
            type="date",
        ),
        legend=dict(
            bgcolor="rgba(0,0,0,0.3)", bordercolor=THEME["grid"],
            borderwidth=1, font=dict(size=10),
        ),
        hovermode="x unified",
        hoverlabel=dict(bgcolor="#1e2130", bordercolor=THEME["grid"],
                        font=dict(color=THEME["text"], size=11)),
    )


def chart_candlestick_full(df: pd.DataFrame, ticker: str,
                            show_emas: bool = True,
                            show_bollinger: bool = True,
                            show_supertrend: bool = True,
                            show_ichimoku: bool = False,
                            period_label: str = "6 mois") -> go.Figure:
    """
    Graphique principal avec chandeliers + indicateurs en overlay + MACD + RSI + Volume.
    """
    if df is None or len(df) < 10:
        fig = go.Figure()
        fig.update_layout(**_base_layout(f"{ticker} — Données insuffisantes"))
        return fig

    fig = make_subplots(
        rows=4, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        row_heights=[0.55, 0.18, 0.15, 0.12],
        subplot_titles=["", "MACD", "RSI", "Volume"],
    )

    # ── Chandeliers ──
    fig.add_trace(go.Candlestick(
        x=df.index, open=df["Open"], high=df["High"],
        low=df["Low"], close=df["Close"],
        name="Prix",
        increasing=dict(fillcolor=THEME["bull"], line=dict(color=THEME["bull"], width=1)),
        decreasing=dict(fillcolor=THEME["bear"], line=dict(color=THEME["bear"], width=1)),
        showlegend=False,
    ), row=1, col=1)

    # ── EMAs ──
    if show_emas:
        for col, color, label in [
            ("EMA20", THEME["ema20"], "EMA 20"),
            ("EMA50", THEME["ema50"], "EMA 50"),
            ("EMA200", THEME["ema200"], "EMA 200"),
        ]:
            if col in df.columns:
                fig.add_trace(go.Scatter(
                    x=df.index, y=df[col], name=label,
                    line=dict(color=color, width=1.2),
                    opacity=0.85,
                ), row=1, col=1)

    # ── Bollinger ──
    if show_bollinger and "BB_upper" in df.columns:
        for col, label, dash in [
            ("BB_upper", "BB Upper", "dot"),
            ("BB_lower", "BB Lower", "dot"),
        ]:
            fig.add_trace(go.Scatter(
                x=df.index, y=df[col], name=label,
                line=dict(color="#64748b", width=1, dash=dash),
                showlegend=(col == "BB_upper"),
            ), row=1, col=1)
        fig.add_trace(go.Scatter(
            x=df.index, y=df["BB_upper"], fill=None, mode="lines",
            line=dict(width=0), showlegend=False,
        ), row=1, col=1)
        fig.add_trace(go.Scatter(
            x=df.index, y=df["BB_lower"], fill="tonexty", mode="lines",
            line=dict(width=0), fillcolor="rgba(100,116,139,0.08)",
            name="BB Band", showlegend=False,
        ), row=1, col=1)

    # ── SuperTrend ──
    if show_supertrend and "ST_value" in df.columns:
        st_bull = df[df["ST_bullish"] == True]
        st_bear = df[df["ST_bullish"] == False]
        if not st_bull.empty:
            fig.add_trace(go.Scatter(
                x=st_bull.index, y=st_bull["ST_value"], name="SuperTrend ↑",
                mode="markers", marker=dict(color=THEME["bull"], size=3, symbol="circle"),
                showlegend=True,
            ), row=1, col=1)
        if not st_bear.empty:
            fig.add_trace(go.Scatter(
                x=st_bear.index, y=st_bear["ST_value"], name="SuperTrend ↓",
                mode="markers", marker=dict(color=THEME["bear"], size=3, symbol="circle"),
                showlegend=True,
            ), row=1, col=1)

    # ── Ichimoku ──
    if show_ichimoku and "ICH_tenkan" in df.columns:
        for col, color, label in [
            ("ICH_tenkan", "#f97316", "Tenkan"),
            ("ICH_kijun", "#3b82f6", "Kijun"),
        ]:
            fig.add_trace(go.Scatter(
                x=df.index, y=df[col], name=label,
                line=dict(color=color, width=1.5),
            ), row=1, col=1)

        # Nuage
        fig.add_trace(go.Scatter(
            x=df.index, y=df["ICH_senkou_a"], fill=None, mode="lines",
            line=dict(width=0), showlegend=False,
        ), row=1, col=1)
        fig.add_trace(go.Scatter(
            x=df.index, y=df["ICH_senkou_b"], fill="tonexty", mode="lines",
            line=dict(width=0), fillcolor="rgba(34,197,94,0.12)",
            name="Nuage Ichi", showlegend=True,
        ), row=1, col=1)

    # ── MACD ──
    if "MACD" in df.columns:
        colors_hist = [THEME["bull"] if v >= 0 else THEME["bear"]
                       for v in df["MACD_hist"].fillna(0)]
        fig.add_trace(go.Bar(
            x=df.index, y=df["MACD_hist"], name="Histogramme",
            marker_color=colors_hist, opacity=0.7, showlegend=False,
        ), row=2, col=1)
        fig.add_trace(go.Scatter(
            x=df.index, y=df["MACD"], name="MACD",
            line=dict(color=THEME["macd"], width=1.5),
        ), row=2, col=1)
        fig.add_trace(go.Scatter(
            x=df.index, y=df["MACD_signal"], name="Signal",
            line=dict(color=THEME["signal"], width=1.5),
        ), row=2, col=1)

    # ── RSI ──
    if "RSI" in df.columns:
        fig.add_trace(go.Scatter(
            x=df.index, y=df["RSI"], name="RSI",
            line=dict(color=THEME["rsi"], width=1.5), showlegend=False,
        ), row=3, col=1)
        for level, color in [(70, "rgba(239,68,68,0.3)"), (30, "rgba(34,197,94,0.3)")]:
            fig.add_hline(y=level, line=dict(color=color, width=1, dash="dash"),
                          row=3, col=1)

    # ── Volume ──
    vol_colors = [THEME["bull"] if c >= o else THEME["bear"]
                  for c, o in zip(df["Close"], df["Open"])]
    fig.add_trace(go.Bar(
        x=df.index, y=df["Volume"], name="Volume",
        marker_color=vol_colors, opacity=0.6, showlegend=False,
    ), row=4, col=1)

    # ── Mise en page ──
    layout = _base_layout(f"{ticker} — {period_label}", height=820)
    fig.update_layout(**layout)
    fig.update_xaxes(showgrid=True, gridcolor=THEME["grid"])
    fig.update_yaxes(showgrid=True, gridcolor=THEME["grid"])
    fig.update_yaxes(range=[20, 80], row=3, col=1)

    return fig


def chart_screener_scores(df_results: pd.DataFrame, top_n: int = 20) -> go.Figure:
    """Bar chart horizontal des scores de tendance."""
    if df_results.empty:
        fig = go.Figure()
        fig.update_layout(**_base_layout("Aucun résultat"))
        return fig

    data = df_results.head(top_n).copy()
    colors = [row["signal_color"] for _, row in data.iterrows()]

    fig = go.Figure(go.Bar(
        x=data["score"],
        y=data["name"],
        orientation="h",
        marker=dict(color=colors, opacity=0.85),
        text=[f"{s}  {sig}" for s, sig in zip(data["score"], data["signal_label"])],
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Score: %{x}/100<extra></extra>",
    ))

    layout = _base_layout("Classement par score de tendance", height=max(400, top_n * 28))
    fig.update_layout(**layout)
    fig.update_xaxes(range=[0, 115], title="Score /100")
    fig.update_layout(showlegend=False, margin=dict(l=150, r=80, t=50, b=30))
    return fig


def chart_fundamental_radar(fund: dict, ticker: str) -> go.Figure:
    """Radar chart des métriques fondamentales normalisées."""

    def normalize(val, low, high, inverse=False):
        if val is None:
            return 50
        n = max(0, min(100, (val - low) / (high - low) * 100))
        return 100 - n if inverse else n

    categories = ["Valorisation", "Rentabilité", "Croissance",
                  "Solidité", "Dividende", "Momentum"]

    pe = fund.get("pe_ratio")
    scores = [
        normalize(pe, 5, 40, inverse=True) if pe else 50,
        normalize(fund.get("profit_margin", 0), -0.1, 0.4) * 100,
        normalize(fund.get("revenue_growth", 0), -0.2, 0.5) * 100,
        normalize(fund.get("current_ratio", 1), 0.5, 3),
        normalize(fund.get("dividend_yield", 0), 0, 0.08) * 100,
        normalize(fund.get("roe", 0), -0.1, 0.4) * 100,
    ]

    fig = go.Figure(go.Scatterpolar(
        r=scores + [scores[0]],
        theta=categories + [categories[0]],
        fill="toself",
        fillcolor="rgba(129,140,248,0.2)",
        line=dict(color="#818cf8", width=2),
        name=ticker,
    ))
    fig.update_layout(
        **_base_layout(f"Profil fondamental — {ticker}", height=400),
        polar=dict(
            bgcolor=THEME["bg"],
            radialaxis=dict(visible=True, range=[0, 100], gridcolor=THEME["grid"],
                            tickfont=dict(size=9)),
            angularaxis=dict(gridcolor=THEME["grid"],
                             tickfont=dict(color=THEME["text"], size=11)),
        ),
    )
    return fig
