# ─── Bourse Analyzer — Commandes Docker ───────────────────────────────────

.PHONY: build up dev down restart logs shell clean rebuild ship

## Construire l'image
build:
	docker compose build

## Démarrer (build si nécessaire)
up:
	docker compose up -d
	@echo ""
	@echo "✅ Bourse Analyzer démarré !"
	@echo "👉 Ouvrez http://localhost:8501"

## Démarrer en mode foreground (voir les logs)
dev:
	docker compose up

## Arrêter
down:
	docker compose down

## Redémarrer
restart:
	docker compose restart

## Voir les logs en temps réel
logs:
	docker compose logs -f

## Ouvrir un shell dans le container
shell:
	docker compose exec bourse-analyzer bash

## Supprimer container + image + données (reset complet)
clean:
	docker compose down -v --rmi local
	@echo "🧹 Nettoyage terminé"

## Rebuild complet (force)
rebuild:
	docker compose down
	docker compose build --no-cache
	docker compose up -d
	@echo "✅ Rebuild terminé — http://localhost:8501"

## Envoyer les modifications sur GitHub (Streamlit Cloud se met à jour ensuite)
## Usage : make ship m="mon message"
ship:
	@test -n "$(m)" || (echo "Usage : make ship m=\"mon message\"" && exit 1)
	git add -A
	git status --short
	git commit -m "$(m)"
	git push origin main
