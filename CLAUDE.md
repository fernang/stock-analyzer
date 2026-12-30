# Bourse Analyzer — CLAUDE.md

## Règles de collaboration

- **Confirmation obligatoire** : Toujours demander une confirmation explicite avant toute modification (création, édition, suppression de fichier ou de code).
- **Mise à jour du CLAUDE.md** : Après chaque changement confirmé, mettre à jour ce fichier pour refléter l'état du projet.

## Projet

Dashboard de suivi boursier avec screeners d'actions mondiaux basés sur des analyses techniques et macroéconomiques.

### Pages
- Accueil, Explorer (screener), Marché (indices)
- Prévu : screener macro, watchlist

## Stack technique

- Python / Streamlit >= 1.50.0
- Plotly (graphiques), DuckDB (cache), yfinance (données)

## Hébergement et déploiement

- Appli en ligne sur **Streamlit Community Cloud** (https://share.streamlit.io, connexion GitHub `fernang`), déployée depuis `fernang/stock-analyzer`, branche `main`, fichier `app.py`.
- `make ship m="mon message"` : `git add -A` + commit + push sur `main`. Streamlit Cloud redéploie ensuite tout seul ; si un module modifié n'est pas pris en compte, menu ⋮ > Reboot.
- Dépôt **public** : ne jamais committer de secret (`git add -A` envoie tout fichier non ignoré).
- L'appli se met en veille sans visite ; son cache DuckDB est distinct du cache local et peut être perdu au redémarrage.
- En local : `make up`, puis http://localhost:8501 (cache dans le volume Docker `bourse_data`).

## Système de scores (indicators/engine.py)

5 scores indépendants (0-100). Score global = moyenne pondérée `combine_scores()` avec `SCORE_WEIGHTS` (tendance 0,40, fondamental 0,40, bougies 0,20, anticipation 0,20, rebond 0,20), ramenée aux scores cochés et disponibles. Par défaut : T+F+B = 40/40/20.
- **Tendance** (`score_tech`) : moyennes mobiles (25) + SuperTrend (20) + Ichimoku (20) + MACD (15) + RSI (10) + Volume (10). La survente n'y rapporte rien.
- **Rebond** (`score_rebound`) : excès de baisse sur 5 bougies (RSI 25, stochastique 15, Bollinger 15), puis reprise (15+15) et EMA200 (15), comptées seulement s'il y a eu un excès.
- **Fondamental** : PER vs repère secteur (25) + croissance CA (25) + ROE (15) + dette (15, ignorée pour le secteur financier) + marge (10) + analystes (10). Ramené aux critères connus ; `None` (affiché "N/D") si moins de 3.
- **Bougies** : contexte (30) + figures sur 5 bougies (40) + breakouts (30).
- **Anticipation** : proximité des déclencheurs haussiers, avec bonus de vélocité.
- Volume : toujours celui de la dernière bougie **terminée** (`_volume_ratio`), comparé aux 20 précédentes.
- Seuils de signal uniques : `signal_from_score()` (70 / 55 / 40 / 25). Dans Explorer, liste, signal et tri utilisent le même score.
- Benchmarks sectoriels PER dans `SECTOR_PE_BENCHMARKS`.

## Calcul des points d'entrée (indicators/engine.py)

- `entry_low` plafonné à `current_price` (évite les entrées au-dessus du prix actuel)
- `target_1` = plus haut Fibonacci récent si au-dessus du prix, sinon `current_price + 2×ATR`
- `target_2` = extension Fibonacci 161.8% au-dessus du plus haut (`high + 0.618 × amplitude`)
- `entry_low` ≤ `entry_high` garanti (bornes triées)

## Période et unité de temps

La période ne sert qu'à l'**affichage** : `fetch_ohlcv(ticker, interval)` télécharge toujours une profondeur fixe (`_HISTORY` : 1d → 2y, 1wk → 5y, 1mo → 10y), les indicateurs sont calculés dessus, puis `slice_period(df, period)` découpe le graphique. Ne jamais calculer d'indicateurs sur un historique déjà découpé (l'EMA200 demande 200 bougies).
Clé de cache DuckDB : `TICKER|interval` (ex. `AAPL|1d`).

## Univers de valeurs (config/universe.py)

Marchés disponibles dans le sélecteur "Marché"/"Marchés" (filtres d'Explorer) :
- 🇫🇷 CAC 40, 🇪🇺 Euro Stoxx 50, 🇺🇸 S&P 500 Top, 🚀 Nasdaq Tech (base historique)
- 🇩🇪 DAX 40 (39 valeurs) + 🇩🇪 MDAX (Mid Cap) (18 valeurs, équivalent allemand du SBF120)
- 🇮🇹 FTSE MIB (40 valeurs)
- 🇪🇸 IBEX 35 (35 valeurs, composition complète vérifiée juillet 2026)
- 🇵🇹 PSI (18 valeurs)
- 🇳🇱 AEX (25 valeurs)
- 🇧🇪 BEL 20 (20 valeurs)
- 🇨🇭 SMI (20 valeurs)

CAC 40 (40 valeurs) et Euro Stoxx 50 (50 valeurs) vérifiés le 26/12/2026 ; à revoir après chaque révision trimestrielle (mars, juin, septembre, décembre). Tickers au format Yahoo uniquement (`ALV.DE`, pas `ALVG.DE`).

## Fiabilité du screener (data/fetcher.py, screener/scanner.py)

- `_db_lock` (threading.Lock) dans `data/fetcher.py` sérialise tous les accès DuckDB (lecture cache + écriture) dans `fetch_ohlcv`/`fetch_fundamentals`. Nécessaire car `run_screener` interroge jusqu'à 8 threads en parallèle sur le même fichier DuckDB — sans verrou, les connexions concurrentes pouvaient entrer en conflit et faire échouer silencieusement une majorité des tickers (bug découvert après extension de l'univers à 262+ valeurs).
- Écriture du cache en bloc (DataFrame enregistré dans DuckDB), pas de `executemany` (environ 80× plus lent). `fetched_at` est toujours écrit explicitement : `INSERT OR REPLACE` ne le renouvelle pas tout seul.
- Donnée fondamentale absente = `None` → "N/D" et 0 point, jamais traitée comme 0. `dividend_yield` est stocké en fraction (yfinance donne `dividendYield` en %).
- Page Marché : un indice injoignable affiche "Indisponible", jamais de valeur simulée.
- `requirements.txt` : `numpy>=2` nécessaire au `pyarrow` installé avec Streamlit.
- Les appels réseau yfinance restent hors verrou (seuls les accès disque DuckDB sont sérialisés) pour ne pas perdre le bénéfice du parallélisme.

## État du marché (screener/market.py)

- Note 0-100 par zone (`ZONES` : Europe, France, États-Unis, Tech US) = moyenne simple de 5 signaux : tendance (moyennes 50/200 j), participation (% de valeurs > EMA200), nervosité (`^VIX`), crédit (`HYG`/`IEF`), plus hauts / plus bas d'un an. 3 signaux connus minimum.
- États : Favorable ≥ 60, Mitigé ≥ 40, Dégradé < 40. VIX et crédit sont américains et servent à toutes les zones.
- `compute_history()` calcule des séries quotidiennes sans regard vers l'avenir ; `summarize()` en tire l'état, l'évolution sur 5 séances et les changements.
- `evaluate_state()` : test sur 10 ans (gain et creux dans les 20 séances suivant chaque état), à la demande, cache 24 h.
- Formulation : l'appli décrit un état, elle ne dit jamais d'acheter ou de vendre.

## Interface (app.py, ui/style.py)

Principes : on part d'une valeur ou d'une stratégie, jamais d'un formulaire ; pas de gros titres ; une valeur = une ligne.

- **Navigation** : `PAGES` (app.py) est la seule liste des pages. Barre du haut fixe (`.st-key-topbar`) avec recherche et, sur téléphone, menu à gauche (`st.popover`). Rien en bas de l'écran : le logo de Streamlit Cloud y est affiché. Ordinateur : sidebar. La clé du popover dépend de la page pour que le menu se referme.
- **Recherche** en haut de chaque page (`_on_search`) : nom, code connu ou code Yahoo libre. Ouvre la fiche.
- **Fiche valeur** (`_sheet_body`, dans un `st.dialog`) : Graphique, Notes, Niveaux, Chiffres. Remplace l'ancienne page Analyse valeur. S'ouvre via `_open(ticker)` → `st.session_state["sheet"]`.
- **Ligne d'une valeur** (`show_row`) : `st.html` + bouton Streamlit transparent qui couvre la ligne.
- **Accueil** : état du marché (`show_market_state`), zones, puis opportunités masquables (`show_picks`, non calculées si masquées ; avertissement si la zone est dégradée).
- **Explorer** (ancien Screener) : stratégies (`STRATEGIES`), résultats automatiques sans bouton de scan, filtres dans un panneau (`_filter_dialog`, appliqués d'un coup), tableau et test de fiabilité en bas de page. État dans `st.session_state["explore"]`.
- **Marché** : un graphique par indice et variation des secteurs sur un mois.
- **Cache** : `_scan_market()` par marché et unité de temps, 15 min, partagé entre pages et visites ; les échecs ne sont pas mis en cache. « Actualiser les données » le vide.
- `IS_MOBILE` (User-Agent) réduit la hauteur des graphiques.
- `st.html` retire les balises `<svg>` : `sparkline_html()` passe par une image encodée.
- Textes en français. Les signaux décrivent une note ("Très favorable"), pas un conseil d'achat.
- Streamlit >= 1.50 (`width=`, `st.pills`, conteneurs horizontaux).
