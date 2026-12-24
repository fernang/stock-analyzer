# Bourse Analyzer — CLAUDE.md

## Règles de collaboration

- **Confirmation obligatoire** : Toujours demander une confirmation explicite avant toute modification (création, édition, suppression de fichier ou de code).
- **Mise à jour du CLAUDE.md** : Après chaque changement confirmé, mettre à jour ce fichier pour refléter l'état du projet.

## Projet

Dashboard de suivi boursier avec screeners d'actions mondiaux basés sur des analyses techniques et macroéconomiques.

### Onglets prévus
- Indices (suivi des grands indices mondiaux)
- Screener technique (filtres basés sur l'analyse technique)
- Screener macro (filtres basés sur des indicateurs macroéconomiques)

## Stack technique

- Python / Streamlit >= 1.37.0
- `st.html()` utilisé à la place de `st.markdown(..., unsafe_allow_html=True)` pour le rendu des cartes HTML (section "Meilleures opportunités")
- `@st.dialog` utilisé pour le graphique au clic sur les cartes opportunités

## Hébergement et déploiement

- Appli en ligne sur **Streamlit Community Cloud** (https://share.streamlit.io, connexion GitHub `fernang`), déployée depuis `fernang/stock-analyzer`, branche `main`, fichier `app.py`.
- `make ship m="mon message"` : `git add -A` + commit + push sur `main`. Streamlit Cloud redéploie ensuite tout seul ; si un module modifié n'est pas pris en compte, menu ⋮ > Reboot.
- Dépôt **public** : ne jamais committer de secret (`git add -A` envoie tout fichier non ignoré).
- L'appli se met en veille sans visite ; son cache DuckDB est distinct du cache local et peut être perdu au redémarrage.
- En local : `make up`, puis http://localhost:8501 (cache dans le volume Docker `bourse_data`).

## Système de scores (indicators/engine.py)

3 scores indépendants (0-100), combinés en score global pondéré :
- **Score technique** 40% : MACD (20) + RSI (15) + SuperTrend (20) + Ichimoku (20) + EMA Stack (15) + Stochastique (10) + Volumes (10), plafonné à 100
- **Score fondamental** 40% : PER valorisation (20) + PER vs secteur (20) + ROE+marge (20) + Croissance CA (20) + Dette/CP (10) + Rating analyste (10)
- **Score bougies** 20% : Contexte tendance/EMA50 (30) + Patterns fenêtre 5j (40) + Breakouts (30), plafonné à 100
- **Score anticipation** : Proximité EMA200 (20) + BB sup. (18) + Fib résistance (15) + Golden Cross (15) + EMA20>EMA50 (12) + BB Squeeze (10) + RSI zone élan (10). Bonus vélocité (+0 à +5 pts par niveau) si le prix s'approche activement du déclencheur (pente des 5 dernières bougies).
- **Score global** = `round(tech*0.4 + fund*0.4 + candle*0.2)`, plafonné à 100
- Benchmarks sectoriels PER dans `SECTOR_PE_BENCHMARKS` (engine.py)

## Calcul des points d'entrée (indicators/engine.py)

- `entry_low` plafonné à `current_price` (évite les entrées au-dessus du prix actuel)
- `target_1` = plus haut Fibonacci récent si au-dessus du prix, sinon `current_price + 2×ATR`
- `target_2` = extension Fibonacci 161.8% au-dessus du plus haut (`high + 0.618 × amplitude`)
- `entry_low` ≤ `entry_high` garanti (bornes triées)

## Sélecteurs Période / Timeframe (déplacés hors sidebar)

Les sélecteurs "Période" et "Timeframe" ont été retirés de la sidebar globale (peu clair : deux contrôles similaires sans lien évident) et déplacés dans les pages qui les utilisent réellement :
- **🔍 Analyse valeur** : sélecteur "Période" (1mo/3mo/6mo/1y/2y, `key="period_analyse"`) à côté des sélecteurs Marché/Valeur — utilisé pour `load_data`/le graphique du ticker analysé.
- **📰 Marché** : sélecteur "Période" (mêmes options, `key="period_marche"`) au-dessus du graphique CAC 40 — n'affecte que ce graphique (pas les métriques indices, fixées à 5j).
- **📊 Screener** : sélecteur "Timeframe" (Journalier 1d/6mo, Hebdomadaire 1wk/2y, Mensuel 1mo/5y, `key="tf_screener"`) à côté de Marchés/Score minimum — passé à `run_screener` → `scan_ticker` → `fetch_ohlcv`, et aux cartes opportunités/graphiques du Screener.
- **🏠 Accueil** : timeframe fixé en dur (journalier, 6mo/1d) pour les cartes Top PEA/CTO — pas de sélecteur, cohérent avec le libellé "Timeframe journalier" déjà affiché.

La période ne sert qu'à l'**affichage** : `fetch_ohlcv(ticker, interval)` télécharge toujours une profondeur fixe (`_HISTORY` : 1d → 2y, 1wk → 5y, 1mo → 10y), les indicateurs sont calculés dessus, puis `slice_period(df, period)` découpe le graphique. Ne jamais calculer d'indicateurs sur un historique déjà découpé (l'EMA200 demande 200 bougies).
Clé de cache DuckDB : `TICKER|interval` (ex. `AAPL|1d`).

## Univers de valeurs (config/universe.py)

Marchés disponibles dans le sélecteur "Marché"/"Marchés" (Analyse valeur, Screener) :
- 🇫🇷 CAC 40, 🇪🇺 Euro Stoxx 50, 🇺🇸 S&P 500 Top, 🚀 Nasdaq Tech (base historique)
- 🇩🇪 DAX 40 (39 valeurs) + 🇩🇪 MDAX (Mid Cap) (18 valeurs, équivalent allemand du SBF120)
- 🇮🇹 FTSE MIB (40 valeurs)
- 🇪🇸 IBEX 35 (35 valeurs, composition complète vérifiée juillet 2026)
- 🇵🇹 PSI (18 valeurs)
- 🇳🇱 AEX (25 valeurs)
- 🇧🇪 BEL 20 (20 valeurs)
- 🇨🇭 SMI (20 valeurs)

Point de vigilance : certains tickers pré-existants dans `EURO_STOXX50` (ex. `ALVG.DE`, `BASFN.DE`, `BAYER.DE`, `MUVGn.DE`, `RWEG.DE`, `SIEGn.DE`, `VOWGn.DE`, `DTEGn.DE`, `TTEF.PA`, `PROSUS.AS`) ressemblent à des codes RIC Reuters plutôt qu'à des tickers yfinance valides — non corrigés (hors périmètre de la demande), à surveiller si des données ne se chargent pas pour ces valeurs.

## Fiabilité du screener (data/fetcher.py, screener/scanner.py)

- `_db_lock` (threading.Lock) dans `data/fetcher.py` sérialise tous les accès DuckDB (lecture cache + écriture) dans `fetch_ohlcv`/`fetch_fundamentals`. Nécessaire car `run_screener` interroge jusqu'à 8 threads en parallèle sur le même fichier DuckDB — sans verrou, les connexions concurrentes pouvaient entrer en conflit et faire échouer silencieusement une majorité des tickers (bug découvert après extension de l'univers à 262+ valeurs).
- Écriture du cache en bloc (DataFrame enregistré dans DuckDB), pas de `executemany` (environ 80× plus lent). `fetched_at` est toujours écrit explicitement : `INSERT OR REPLACE` ne le renouvelle pas tout seul.
- Donnée fondamentale absente = `None` → "N/D" et 0 point, jamais traitée comme 0. `dividend_yield` est stocké en fraction (yfinance donne `dividendYield` en %).
- Page Marché : un indice injoignable affiche "Indisponible", jamais de valeur simulée.
- `requirements.txt` : `numpy>=2` nécessaire au `pyarrow` installé avec Streamlit.
- Les appels réseau yfinance restent hors verrou (seuls les accès disque DuckDB sont sérialisés) pour ne pas perdre le bénéfice du parallélisme.
- Page Screener (app.py) : si `run_screener` renvoie un DataFrame vide, un `st.error` explicite s'affiche désormais (au lieu du `st.success "0 valeurs analysées"` silencieux d'avant).

## Navigation mobile (bottom nav)

- `[data-testid="stToolbar"] { display: none !important; }` (CSS globale) masque aussi le bouton natif d'ouverture de la sidebar sur mobile — la sidebar (nav + réglages) reste donc inaccessible en dessous de 768px tant que cette règle n'est pas ajustée séparément (hors périmètre de la demande initiale, qui portait uniquement sur la navigation entre pages).
- Ajout d'une barre de navigation fixe en bas d'écran (`.mobile-bottom-nav`), visible uniquement sous 768px via media query, avec 4 liens (Accueil/Analyse/Screener/Marché).
- Chaque lien recharge la page avec `?nav=accueil|analyse|screener|marche` ; ce paramètre est lu tout en haut du script (avant la sidebar), copié dans `st.session_state["nav_page"]`, puis supprimé de `st.query_params` (pour ne pas écraser un choix ultérieur fait via le radio desktop).
- Le radio de navigation de la sidebar utilise désormais `key="nav_page"` pour rester synchronisé avec la barre mobile.
- `padding-bottom` ajouté au conteneur principal sous 768px pour que le contenu ne soit pas masqué par la barre fixe.

## Pages

- **🏠 Accueil** : Top 5 PEA (CAC40+EuroStoxx) et Top 5 CTO (SP500+Nasdaq), scan auto au chargement, cache 15 min en session_state. Bouton "Actualiser" pour forcer le refresh.
- **🔍 Analyse valeur** : analyse détaillée d'un ticker
- **📊 Screener** : scan configurable avec filtres. Sélecteur T/F/B/A pour choisir le type d'analyse. Bouton "🧪 Évaluer les KPIs" : corrélation score vs rendement J+10 sur 90j, verdict par score, scatter plot, top/bottom 25% perf. Score `display_score` calculé dynamiquement selon sélection (T+F+B=40/40/20, T+F=50/50, T+B=70/30, F+B=70/30, T+F+B+A=30/30/20/20, seul=100%). Filtre "Score minimum" et tri appliqués sur `display_score`. Pas de filtre "Signaux" — supprimé au profit des scores directs.
- **📰 Marché** : vue d'ensemble des indices

## Cartes opportunités

- Score global affiché en haut à droite (couleur selon seuil)
- 3 mini-barres de progression (T=bleu, F=violet, B=jaune)
- Badges marché (drapeau + indice, via `TICKER_MARKET` dans `config/universe.py`) + secteur + market cap
- `TICKER_MARKET` : dict ticker → libellé de marché, construit à partir de `MARKET_GROUPS` ; si un ticker existe dans plusieurs groupes, le premier groupe rencontré (ordre de `MARKET_GROUPS`) est retenu
- Boutons "📈 Graphique" (dialog chart) et "ℹ️ Détails" (dialog fondamentaux + calendrier)
- Pas de badges de retournement sur les cartes (uniquement dans l'onglet Retournements)
- Badges "📡 triggers" verts sur les cartes : distance en % aux prochains déclencheurs (EMA200, BB sup., Fibonacci)
- Fonction réutilisable `_render_opp_card()` dans app.py
