# Analyse du projet — Bourse Analyzer

---

## 1. Analyse globale

### Vue d'ensemble

Bourse Analyzer est un **dashboard d'analyse boursière** mono-fichier Streamlit, entièrement en Python, déployable via Docker. Il couvre 4 pages distinctes : analyse individuelle d'une valeur, screener multi-marchés, opportunités synthétiques, et vue marché global.

L'architecture est propre et bien découpée en modules :

| Module | Rôle |
|---|---|
| `app.py` | Routeur principal + UI Streamlit (toutes les pages) |
| `config/universe.py` | Dictionnaires de tickers par marché |
| `data/fetcher.py` | yfinance + cache DuckDB |
| `data/demo_data.py` | Données simulées — plus utilisé depuis le 24/12/2026 |
| `indicators/engine.py` | Calcul de tous les indicateurs techniques |
| `screener/scanner.py` | Moteur de scan parallèle |
| `ui/charts.py` | Graphiques Plotly interactifs |

### Stack technique

- **Frontend** : Streamlit 1.32+ avec thème sombre éclairci « Nuit bleue » personnalisé (IBM Plex, fond `#1b2436`, surfaces `#222d44`, texte `#eaf0fa`), déclaré via `.streamlit/config.toml` (`base = "dark"`)
- **Données** : yfinance (OHLCV + fondamentaux), cache DuckDB local (TTL 4h OHLCV, 48h fondamentaux)
- **Indicateurs** : bibliothèque `ta` (Python Technical Analysis)
- **Visualisation** : Plotly (chandeliers, bar charts, radar)
- **Déploiement** : Docker Compose, healthcheck intégré, volume persistant pour DuckDB
- **Univers couvert** : ~150 valeurs — CAC 40, Euro Stoxx 50, S&P 500 Top, Nasdaq Tech

### Points forts architecturaux

- ~~Mode démo~~ supprimé — données toujours live via yfinance (fallback réseau conservé)
- Cache DuckDB évitant les re-fetches sur yfinance (rate limits)
- `screener/scanner.py` avec `ThreadPoolExecutor` pour le scan parallèle (non utilisé depuis l'UI — voir bugs)
- Séparation claire données / calcul / rendu

---

## 2. Détail des pages Screener

### Page "📊 Screener"

**Fonctionnement**

L'utilisateur sélectionne un ou plusieurs marchés (CAC 40, Euro Stoxx 50, S&P 500 Top, Nasdaq Tech), un score minimum (slider 0–100), et des filtres de signal. Le bouton "Lancer le scan" itère séquentiellement sur tous les tickers du ou des marchés sélectionnés.

**Calcul du score (0–100)**

Le score agrège 7 composantes pondérées :

| Composante | Points max | Logique |
|---|---|---|
| MACD direction | 10 | `MACD > MACD_signal` → bullish |
| MACD momentum | 10 | histogramme croissant |
| RSI | 15 | zone saine 40–70 = 15 pts, survente = 8 pts, surachat = 0 |
| SuperTrend | 20 | direction = +1 (haussier) |
| Ichimoku | 15+5 | au-dessus du nuage = 15, TK cross récent (+5j) = +5 |
| EMA Stack | 15 | stack parfait C > EMA20 > 50 > 100 > 200, sinon 8 si > EMA200 |
| Stochastique | 10 | survente (<20) = 10, neutre = 5, surachat = 0 |

Total max théorique : **100 pts**

Seuils de signal :
- ≥ 70 → `strong_buy`
- ≥ 55 → `buy`
- ≥ 40 → `neutral`
- ≥ 25 → `sell`
- < 25 → `strong_sell`

**Détection de retournements**

5 signaux détectés sur les N dernières bougies :

| Signal | Fenêtre | Condition |
|---|---|---|
| SuperTrend flip ↑ | 3 dernières bougies | `ST_flip_up` |
| MACD cross ↑ | 3 dernières bougies | `MACD_bullish_cross` |
| Ichimoku TK ↑ | 5 dernières bougies | `ICH_tk_cross_bull` |
| Golden Cross ✨ | 5 dernières bougies | EMA50 croise EMA200 à la hausse |
| Stoch Oversold ↑ | 3 dernières bougies | `STOCH_bull_cross` (K > D avec K < 30) |

Un ticker est qualifié `is_reversal` si **≥ 2 signaux** sont présents simultanément.

**3 sous-onglets de résultats**

1. **Classement** — bar chart horizontal Plotly coloré par signal (top 20)
2. **Tableau** — DataFrame avec gradient de couleur sur le score, formatage `change_pct` et `score`
3. **Retournements** — Cards HTML custom pour les tickers `is_reversal`, affichant les badges de signaux

**✅ Corrigé (26/06/2026)** : l'UI `app.py` utilise maintenant `run_screener()` avec `ThreadPoolExecutor(max_workers=8)`. La boucle séquentielle (~30 lignes) a été supprimée. Gain estimé : ×5 sur un scan de 40 valeurs. (Note : le paramètre `use_demo` subsiste dans `scanner.py` mais n'est plus utilisé par l'UI — toujours en données live.)

### Page "🎯 Opportunités"

Dépend du résultat du scan (stocké en `st.session_state["scan_results"]`). Filtre les signaux `strong_buy` et `buy`, applique un bonus +5 pts pour les retournements, puis affiche les top 12 en `st.expander`. Chaque carte affiche prix, score, RSI, Ichimoku, niveaux d'entrée (entry_low, stop-loss, target, ratio R/R).

---

## 3. YAML — Cartographie complète du projet

```yaml
projet:
  nom: Bourse Analyzer
  version: "1.0"
  description: Dashboard d'analyse boursière technique et fondamentale
  licence: MIT
  déploiement: Docker Compose (port 8501)
  url_local: http://localhost:8501

stack:
  langage: Python 3.11
  framework_ui: Streamlit >= 1.32
  visualisation: Plotly >= 5.18
  indicateurs: ta >= 0.11 (Technical Analysis library)
  données: yfinance == 1.3.0
  cache: DuckDB >= 0.10
  conteneurisation: Docker + Docker Compose

fichiers:
  - path: app.py
    rôle: Routeur principal, toutes les pages UI Streamlit
    lignes: ~400
    pages:
      - "🔍 Analyse valeur"
      - "📊 Screener"
      - "🎯 Opportunités"
      - "📰 Marché"

  - path: config/universe.py
    rôle: Dictionnaires de tickers par marché
    marchés:
      CAC40: ~42 tickers (doublons présents)
      SBF120_EXTRA: ~18 tickers (non exposé dans MARKET_GROUPS)
      EURO_STOXX50: ~28 tickers
      SP500_TOP: ~39 tickers
      NASDAQ100_TECH: ~12 tickers
    groupes_exposés:
      - "🇫🇷 CAC 40"
      - "🇪🇺 Euro Stoxx 50"
      - "🇺🇸 S&P 500 Top"
      - "🚀 Nasdaq Tech"
    secteurs_définis: 7 (non utilisés dans l'UI)
    bugs:
      - "~~Doublons dans CAC40 (AIR.PA et ACA.PA en double)~~ ✅ Corrigé (26/06/2026)"
      - "SBF120_EXTRA non exposé dans MARKET_GROUPS"
      - "SECTORS défini mais jamais utilisé dans l'UI"

  - path: data/fetcher.py
    rôle: Collecte données yfinance + cache DuckDB
    cache:
      ohlcv_ttl: 4 heures
      fundamentals_ttl: 48 heures
      stockage: volume Docker bourse_data → /app/data/db/market_data.db
    tables_duckdb:
      - ohlcv: ticker, date, open, high, low, close, volume, fetched_at
      - fundamentals: 26 colonnes (valorisation, rentabilité, dividende, etc.)
    fonctions:
      - fetch_ohlcv(ticker, interval, force_refresh)
      - slice_period(df, period)
      - fetch_fundamentals(ticker, force_refresh)

  - path: data/demo_data.py
    rôle: Plus utilisé depuis le 24/12/2026 (candidat à la suppression)

  - path: indicators/engine.py
    rôle: Calcul de tous les indicateurs techniques
    indicateurs:
      - MACD: fast=12, slow=26, signal=9 + cross + momentum
      - RSI: period=14 + zones (oversold/neutral/overbought)
      - Bollinger: period=20, std=2.0 + squeeze
      - Ichimoku: tenkan=9, kijun=26, senkou_b=52 + signal + TK cross
      - SuperTrend: period=10, multiplier=3.0 + flip détection
      - EMA Stack: 20/50/100/200 + golden/death cross + trend 200
      - Stochastique: K=14, D=3 + bull cross oversold
      - ATR: period=14
      - Fibonacci: lookback=60 bougies, 8 niveaux
    score:
      total_max: 100
      composantes: [MACD, MACD_momentum, RSI, SuperTrend, Ichimoku, EMA_Stack, Stochastique]
      seuils: {strong_buy: 70, buy: 55, neutral: 40, sell: 25}

  - path: screener/scanner.py
    rôle: Moteur de scan parallèle (ThreadPoolExecutor)
    status: Non branché à l'UI (scan séquentiel dans app.py)
    fonctions:
      - scan_ticker(ticker, name, interval)
      - run_screener(ticker_dict, interval, min_score, max_workers, progress_callback)
      - filter_screener_results(df, signal_filter, reversal_only, min_score, above_ema200, supertrend_bull)
      - get_top_opportunities(df, n)

  - path: ui/charts.py
    rôle: Graphiques Plotly interactifs (thème dark)
    fonctions:
      - chart_candlestick_full: 4 subplots (chandeliers, MACD, RSI, Volume)
      - chart_screener_scores: bar chart horizontal des scores
      - chart_fundamental_radar: radar chart 6 axes fondamentaux
    thème: IBM Plex Mono, fond #1b2436 (Nuit bleue éclaircie)

infrastructure:
  docker:
    image_base: python:3.11-slim
    port: 8501
    volumes:
      - "bourse_data (DuckDB persistant) → /app/data/db"
      - ".:/app (montage code en direct, plus de rebuild après modif)"
    file_watcher: poll (rechargement auto sur changement de code)
    healthcheck: HTTP GET /_stcore/health toutes les 30s
    restart: unless-stopped
  config_streamlit:
    path: .streamlit/config.toml
    thème: "base=dark, fond #1b2436, surface #222d44, texte #eaf0fa, primaire #4ade80"
  makefile_targets: [build, up, dev, down, restart, logs, shell, clean, rebuild]

pages_ui:
  analyse_valeur:
    sélecteurs: marché + ticker ou ticker custom
    options: période (1mo→2y)
    indicateurs_toggles: EMAs, Bollinger, SuperTrend, Ichimoku
    métriques: prix, RSI, SuperTrend, Ichimoku, 52W High/Low
    onglets: [signaux techniques, points d'entrée, fondamentaux]
    charts: [candlestick_full, fundamental_radar]

  screener:
    filtres: marchés, score_min, signaux, retournements, supertrend
    scan: séquentiel (boucle) avec barre de progression
    résultats: [classement bar chart, tableau DataFrame, retournements cards]
    stockage_résultats: st.session_state["scan_results"]

  opportunités:
    source: session_state scan_results
    tri: score + bonus_reversal (5 pts)
    affichage: top 12 expanders avec niveaux R/R

  marché:
    indices: 9 (CAC40, DAX, FTSE, SP500, Nasdaq, EuroStoxx, Gold, Oil, Bond10Y)
    données: vrais tickers yfinance (^FCHI, ^GDAXI, ^GSPC, GC=F…), "Indisponible" si réseau KO
    analyse: CAC 40 avec score de tendance
```

---

## 4. Mon avis

### Ce qui est bien fait

Le projet est **remarquablement complet pour un outil personnel**. La stack est cohérente, le thème sombre éclairci est soigné, et la couverture des indicateurs techniques est large (7 indicateurs + Fibonacci). Le passage en données toujours live (mode démo retiré) simplifie le comportement, et le cache DuckDB avec TTL évite de spammer yfinance tout en conservant un fallback réseau pour les indices.

L'architecture est également saine : séparation nette entre données, calcul, et rendu. Le `screener/scanner.py` avec `ThreadPoolExecutor` montre une réflexion sur la performance.

### Ce qui pose problème

**Le scan est lent et séquentiel.** Le module parallèle existe (`scanner.py`) mais n'est pas utilisé dans l'UI — c'est le problème le plus impactant en termes d'expérience.

**Le scoring est biaisé.** Les conditions stochastique (survente = meilleur score) et RSI (zone 40–70 = 15 pts, survente = 8 pts) créent une logique contradictoire : une action en survente obtient un meilleur score qu'une action neutre, mais un score Stoch "survente" est traité comme positif. Le scoring mélange deux concepts — force de tendance et opportunité de rebond — sans les distinguer.

**L'univers CAC 40 a des doublons.** `AIR.PA` est mappé à la fois à "Airbus" et "Air Liquide" (la clé dupliquée écrase la première). `ACA.PA` (Crédit Agricole) est aussi dupliqué. Python ne lève pas d'erreur sur les dict literals avec clés dupliquées, donc le bug est silencieux.

**~~La page "Marché" utilise des données entièrement fausses.~~** ✅ Corrigé (26/06/2026) — vrais tickers yfinance, fallback réseau silencieux.

**`SBF120_EXTRA` et `SECTORS`** sont définis dans `universe.py` mais jamais utilisés dans l'UI. C'est du code mort.

---

## 5. Optimisations recommandées

### Priorité haute

**1. ~~Brancher le scan parallèle~~ ✅ Fait (26/06/2026)**

`run_screener()` branché dans `app.py` (scan parallèle, données live). Boucle séquentielle supprimée.

**2. ~~Corriger les doublons dans `universe.py`~~ ✅ Fait (26/06/2026)**

`AIR.PA` → Airbus uniquement, `AI.PA` → Air Liquide, `ACA.PA` dédupliqué.

**3. ~~Vrai ticker pour les indices (page Marché)~~ ✅ Fait (26/06/2026)**

Vrais tickers yfinance branchés (`^FCHI`, `^GDAXI`, `^GSPC`, `GC=F`…). Mode démo entièrement supprimé — always live data.

### Priorité moyenne

**4. Séparer "force de tendance" et "rebond potentiel" dans le score**

Le score actuel mélange deux logiques. Proposition : deux scores distincts.

- **Score tendance (0–100)** : MACD, SuperTrend, EMA stack, Ichimoku → valeurs en tendance forte
- **Score rebond (0–100)** : RSI oversold, Stoch oversold, BB lower touch → valeurs en potentiel de rebond

Afficher les deux en colonnes dans le screener.

**5. Exposer `SBF120_EXTRA` et le filtre par secteur**

`SECTORS` est défini mais mort. Ajouter un filtre "Secteur" dans le Screener (dropdown) et ajouter `SBF120_EXTRA` dans `MARKET_GROUPS`.

**6. Ajouter un filtre Volume**

Le volume est collecté mais jamais filtré dans le screener. Ajouter un filtre "Volume moyen > N" pour éliminer les valeurs illiquides.

**7. Cache de session pour le scan**

Le résultat du scan est perdu à chaque rechargement Streamlit. Persister le dernier scan dans DuckDB avec un timestamp, et le recharger automatiquement s'il date de moins de 15 min.

### Priorité basse

**8. Séparer `app.py` en modules de pages**

À ~400 lignes, `app.py` commence à être lourd. Déplacer chaque page dans `ui/pages/` (pattern Streamlit multi-pages natif) pour une meilleure maintenabilité.

**9. Ajouter des alertes configurables**

Permettre à l'utilisateur de définir des alertes (ex : "notifie-moi quand AAPL passe en strong_buy") persistées dans DuckDB, vérifiables via un job programmé.

**10. Watchlist personnelle**

Ajouter une page "Ma watchlist" où l'utilisateur peut épingler ses valeurs et voir leur score en temps réel, sans avoir à relancer un scan complet.

---

## 6. Revue du 24 décembre 2026

### ✅ Corrigé (lot 1)

- EMA200 jamais calculée en journalier (6 mois chargés) : historique fixe de 2 ans, score technique de nouveau sur 100, plus de « +nan% » sur les cartes
- Cache jamais renouvelé après expiration (`fetched_at` non mis à jour)
- Période affichée ignorée par le cache
- Écriture du cache en bloc : Accueil de 72 s à 22 s sur données simulées, hors temps réseau
- Fondamentaux absents comptés comme 0 (dette inconnue = +10 pts)
- Faux cours d'indices affichés si Yahoo échoue
- Radar fondamental et dividende multipliés par 100
- Zone d'entrée inversée, cible 2 sous le prix
- Même figure de bougie comptée plusieurs fois, fenêtre de 4 jours au lieu de 5
- Plantage de l'analyse sur un historique de moins de 60 séances
- `numpy` 2 requis par `pyarrow`

### ✅ Lot 2 (26 décembre 2026)

- Listes CAC 40 et Euro Stoxx 50 à jour, plus d'action américaine dans le Top PEA
- Tendance et Rebond séparés ; PER compté une seule fois ; dette ignorée pour les financières
- Fondamentaux ramenés aux critères connus, « N/D » s'il en manque trop
- Volume de la dernière séance terminée
- Même score pour la carte, le signal et le tri du Screener
- Évaluation des scores sur 24 dates, sans fondamentaux

### ✅ Lot 3 (26 décembre 2026)

- 5 stratégies prédéfinies et 7 filtres dans le Screener
- Textes en français, date des cours et heure du scan affichées
- Cartes allégées avec mini-courbe, tableau avec barres de notes
- Entrée, stop et cible tracés sur les graphiques
- Navigation mobile sans rechargement
- Accueil partagé entre les visites pendant 15 minutes

### ✅ Refonte de l'interface (26 décembre 2026)

Remplace la navigation, les cartes et les formulaires décrits plus haut (sections 1 à 3 = état de juin 2026).

- Menu en haut à gauche sur téléphone, extensible ; sidebar sur ordinateur
- Recherche unique et fiche valeur par-dessus la page
- Explorer : stratégies, résultats automatiques, panneau de filtres
- Accueil : état du marché par zone (5 signaux, évolution, test sur 10 ans), opportunités masquables
- Page Marché : secteurs sur un mois
- Styles sortis de `app.py` vers `ui/style.py`

### À faire

- SBF 120 et watchlist
- PWA et scan planifié

---

*Analyse générée le 26 juin 2026, mise à jour le 24 décembre 2026*
