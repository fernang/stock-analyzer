"""Feuille de style de l'application."""

CSS = """
.block-container { padding: .5rem 1rem 4rem !important; max-width: 860px; }
[data-testid="stToolbar"], [data-testid="stDecoration"], footer { display: none !important; }
header[data-testid="stHeader"] { background: transparent; height: 0; min-height: 0; }
[data-testid="stSidebarUserContent"] { padding-top: 1.5rem; }
[data-testid="stVerticalBlock"] { gap: .6rem; }
h5 { padding: .5rem 0 .3rem !important; }
.up { color: #4ade80; } .down { color: #fb8b8b; }

/* Pastilles sur une ligne, à faire glisser */
[data-testid="stButtonGroup"] > div { flex-wrap: nowrap; overflow-x: auto; scrollbar-width: none; }
[data-testid="stButtonGroup"] button { flex-shrink: 0; min-height: 40px; }

/* Bandeau des indices */
.indices { display: flex; gap: 8px; overflow-x: auto; scrollbar-width: none; }
.index { flex: 0 0 auto; min-width: 104px; background: #222d44; border-radius: 12px; padding: 8px 12px; font-size: 13px; }
.index small, .index b { display: block; } .index small { color: #a9b6cc; } .index b { font-weight: 600; }

/* Ligne d'une valeur */
[class*="st-key-row_"] { position: relative; gap: 0 !important; border-bottom: 1px solid #2d3a55; }
[class*="st-key-row_"]:hover { background: #222d44; }
[class*="st-key-open_"] { position: absolute !important; inset: 0; width: 100% !important; height: 100%; }
[class*="st-key-open_"] * { width: 100%; height: 100%; }
[class*="st-key-open_"] button { opacity: 0; }
[class*="st-key-open_"] button:focus-visible { opacity: 1; background: transparent; color: transparent; }
.row { display: grid; grid-template-columns: minmax(0, 1fr) 64px 70px 40px; gap: 12px; align-items: center; padding: 9px 2px; font-size: 14px; }
.row-name { font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.row small { display: block; font-size: 12px; font-weight: 400; color: #a9b6cc; overflow: hidden; text-overflow: ellipsis; }
.row-price { text-align: right; }
.score { width: 40px; height: 40px; border-radius: 10px; display: grid; place-items: center; font-weight: 600; font-size: 15px; }
.score.big { width: 60px; height: 60px; font-size: 24px; border-radius: 14px; }
.strong_buy { background: #14532d; color: #86efac; } .buy { background: #3a4a12; color: #d9f99d; }
.neutral { background: #33405c; color: #dbe4f3; } .sell { background: #4a2c10; color: #fdba74; }
.strong_sell { background: #4c1d1d; color: #fca5a5; }

/* Menu */
[class*="st-key-fab_"] button, [class*="st-key-side_"] button { justify-content: flex-start; min-height: 44px; }
[class*="st-key-fab_"] button[kind="primary"], [class*="st-key-side_"] button[kind="primary"] { background: #2b3a57; border-color: transparent; color: #86efac; }

/* État du marché */
.Favorable { background: #14532d; color: #86efac; } .Mitigé { background: #4a3a10; color: #fde68a; } .Dégradé { background: #4c1d1d; color: #fca5a5; }
.verdict { border-radius: 14px; padding: 14px 16px; font-size: 14px; background: #222d44 !important; color: #eaf0fa; }
.verdict small { color: #a9b6cc; font-size: 12px; } .verdict .block { display: block; }
.verdict-top { display: flex; justify-content: space-between; align-items: flex-end; }
.verdict-top > div:first-child b { display: block; font-size: 24px; line-height: 1.3; }
.verdict-num { text-align: right; } .verdict-num b { font-size: 24px; }
.verdict.Favorable .verdict-top > div:first-child b { color: #4ade80; }
.verdict.Mitigé .verdict-top > div:first-child b { color: #fbbf24; }
.verdict.Dégradé .verdict-top > div:first-child b { color: #fb7185; }
.gauge { position: relative; height: 8px; border-radius: 4px; margin: 12px 0 10px; background: linear-gradient(90deg, #fb7185 0 40%, #fbbf24 40% 60%, #4ade80 60%); }
.gauge i { position: absolute; top: -4px; width: 4px; height: 16px; margin-left: -2px; border-radius: 2px; background: #fff; }
[class*="st-key-sig_"] [data-testid="stExpander"] details { border: none; border-bottom: 1px solid #2d3a55; border-radius: 0; background: transparent; }
[class*="st-key-sig_"] summary { padding: 8px 2px; } [class*="st-key-sig_"] { margin-bottom: -.5rem; }
.zone { display: grid; grid-template-columns: minmax(0, 1fr) 64px 60px 40px; gap: 12px; align-items: center; padding: 7px 2px; font-size: 14px; }
.zone small { display: block; font-size: 12px; font-weight: 400; color: #a9b6cc; }
.tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 6px; }
.tiles div { border-radius: 10px; padding: 10px 12px; font-size: 13px; } .tiles b { display: block; font-size: 16px; } .tiles small { display: block; opacity: .85; }

.tbl { width: 100%; border-collapse: collapse; font-size: 14px; } .tbl th { color: #a9b6cc; font-size: 12px; font-weight: 400; }
.tbl th, .tbl td { padding: 8px 4px; border-bottom: 1px solid #2d3a55; text-align: right; } .tbl th:first-child, .tbl td:first-child { text-align: left; }
.tbl small { display: block; font-size: 11px; color: #a9b6cc; margin-top: 4px; } .tag { padding: 2px 8px; border-radius: 8px; font-size: 13px; }

/* Fiche d'une valeur */
.sheet-head { display: flex; justify-content: space-between; align-items: center; gap: 12px; }
.sheet-head small { color: #a9b6cc; } .sheet-price { font-size: 20px; font-weight: 600; }
.kv { display: flex; justify-content: space-between; gap: 16px; padding: 8px 0; border-bottom: 1px solid #2d3a55; font-size: 14px; }
.kv span:first-child { color: #a9b6cc; } .kv span:last-child { text-align: right; }
.bar { padding: 6px 0; display: flex; align-items: center; gap: 10px; font-size: 14px; }
.bar span { width: 96px; } .bar div { flex: 1; height: 6px; border-radius: 3px; background: #2d3f5c; }
.bar i { display: block; height: 6px; border-radius: 3px; } .bar b { width: 32px; text-align: right; }

/* Barre du haut : menu (téléphone) + recherche, toujours visible */
div:has(> .st-key-topbar) { position: sticky; top: 0; z-index: 100; }
.st-key-topbar { background: #1b2436; padding: 6px 0; flex-wrap: nowrap !important; gap: 8px !important; }
.st-key-burger { display: none !important; }
@media (max-width: 768px) {
    .st-key-burger { display: flex !important; flex: 0 0 44px !important; width: 44px !important; min-width: 44px; }
    .st-key-burger [data-testid="stPopover"] button { width: 44px; height: 40px; padding: 0; justify-content: center; background: #222d44; border: none; }
    .st-key-burger [data-testid="stPopover"] button [data-testid="stIconMaterial"] { font-size: 24px; }
    .st-key-burger [data-testid="stPopover"] button > div > div:last-child:not(:first-child) { display: none; }
    [data-testid="stSidebar"], [data-testid="stExpandSidebarButton"] { display: none !important; }
    .st-key-search input, [data-testid="stNumberInput"] input { font-size: 16px; }
}
"""
