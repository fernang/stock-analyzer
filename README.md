# 📈 Bourse Analyzer

Dashboard d'analyse boursière personnel — **100% gratuit & open source**

Analyse technique et fondamentale des valeurs **françaises (CAC 40)**, **européennes (Euro Stoxx 50)** et **américaines (S&P 500 / Nasdaq)**.

---

## 🐳 Démarrage avec Docker (recommandé — rien à installer)

### Pré-requis
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Windows / macOS / Linux)
- C'est tout ✅

### Lancer le projet

```bash
# Extrayez le ZIP puis entrez dans le dossier
cd stock_analyzer

# Construire et démarrer (première fois ~2 min)
docker compose up -d

# Ouvrez http://localhost:8501 dans votre navigateur
```

### Commandes utiles

```bash
docker compose up -d        # Démarrer en arrière-plan
docker compose down         # Arrêter
docker compose logs -f      # Voir les logs
docker compose restart      # Redémarrer

# Avec Make (Linux/macOS) :
make up        # Démarrer
make down      # Arrêter
make logs      # Logs en temps réel
make rebuild   # Reconstruire entièrement
make clean     # Reset complet + suppression données
```

> **Données persistantes** : la base DuckDB est dans un volume Docker `bourse_data`. Elle survit aux redémarrages.

---

## 💻 Sans Docker (alternative Python)

```bash
cd stock_analyzer
python -m venv venv
source venv/bin/activate   # Linux/macOS  |  venv\Scripts\activate  (Windows)
pip install -r requirements.txt
streamlit run app.py
# Ouvrez http://localhost:8501
```

---

## 📊 Fonctionnalités

### 🔍 Analyse de valeur
- Graphique chandelier interactif (Plotly dark theme)
- Indicateurs : MACD, RSI, Bollinger, SuperTrend, Ichimoku, EMAs, Stochastique
- Score de tendance 0–100 avec détail de chaque signal
- Points d'entrée : zone d'achat, stop-loss, targets, ratio R/R
- Niveaux Fibonacci (23.6%, 38.2%, 50%, 61.8%, 78.6%)
- Analyse fondamentale : PER, P/B, EV/EBITDA, marges, ROE, croissance, dividende

### 📊 Screener
- Scan automatique : CAC 40, Euro Stoxx 50, S&P 500, Nasdaq Tech
- Détection de retournements : MACD cross, SuperTrend flip, Golden Cross, Ichimoku TK, Stoch oversold
- Filtres : score, signal, retournements, SuperTrend haussier

### 🎯 Opportunités
- Top des meilleures opportunités avec ratio R/R
- Points d'entrée suggérés

### 📰 Vue marché
- Indices mondiaux + matières premières
- Analyse technique CAC 40 intégrée

---

## 📡 Sources de données (gratuites)

| Source | Usage | Délai |
|--------|-------|-------|
| **Yahoo Finance** (yfinance) | OHLCV + historique | ~15 min |
| **Yahoo Finance** (fondamentaux) | PER, marges, dividendes | Journalier |
| **Cache DuckDB** | Stockage local | — |

> Cochez **"Mode démonstration" désactivé** dans la sidebar pour les vraies données.

---

## 📁 Structure

```
stock_analyzer/
├── Dockerfile
├── docker-compose.yml
├── Makefile
├── app.py                  ← Dashboard Streamlit (4 pages)
├── requirements.txt
├── config/universe.py      ← Univers de valeurs
├── data/fetcher.py         ← yfinance + cache DuckDB
├── data/demo_data.py       ← Mode démonstration
├── indicators/engine.py    ← Tous les indicateurs
├── screener/scanner.py     ← Moteur de screening
└── ui/charts.py            ← Graphiques Plotly
```

---

## ⚠️ Avertissement

Outil d'aide à la décision éducatif et personnel. Ne constitue pas un conseil en investissement. Les performances passées ne préjugent pas des performances futures.

---

## 📜 Licence
MIT — Usage libre et personnel.
