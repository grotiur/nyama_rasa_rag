# Nyama Rasa RAG

Assistant **Rasa Community (Open Source 3.6)** qui répond aux questions sur Nyama par **RAG**, **en français ou en anglais** selon la langue détectée du message :

1. NLU Rasa bilingue (intents + fallback)
2. Détection de langue (`fr` / `en`) puis recherche sémantique dans `knowledge/*.md` (FR) et `knowledge/*.en.md` (EN)
3. Réponse grounded dans la même langue : extraits, ou LLM OpenRouter si une clé est fournie

Pas de Rasa Pro / Enterprise Search.

## Prérequis

- Python **3.10**
- 2 Go d’espace pour le modèle d’embeddings (premier lancement)

## Installation

```bash
cd nyama_rasa_rag
python -m venv .venv
# Windows
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python scripts/build_index.py
rasa train
```

## Lancer

Terminal 1 — actions (RAG) :

```bash
rasa run actions
```

Terminal 2 — bot REST / Socket.IO :

```bash
rasa run --enable-api --cors "*"
```

Tester :

```bash
rasa shell
```

Ou HTTP :

```bash
curl -X POST http://localhost:5005/webhooks/rest/webhook ^
  -H "Content-Type: application/json" ^
  -d "{\"sender\":\"demo\",\"message\":\"c'est quoi Nyama ?\"}"

curl -X POST http://localhost:5005/webhooks/rest/webhook ^
  -H "Content-Type: application/json" ^
  -d "{\"sender\":\"demo\",\"message\":\"what is Nyama?\"}"
```

## Ajouter de la connaissance

1. Éditer ou ajouter un fichier Markdown dans `knowledge/` (`*.md` = français, `*.en.md` = anglais)
2. Relancer `python scripts/build_index.py`
3. Redémarrer `rasa run actions`

Sans clé `OPENROUTER_API_KEY`, le bot colle les passages les plus proches (mode extractif, zéro hallucination LLM). Avec une clé, il reformule **uniquement** à partir de ces passages.

## Intégration site Nyama

Le widget web peut pointer vers `http://localhost:5005` (Socket.IO, événements `user_uttered` / `bot_uttered`) à la place d’OpenRouter.

## Docker

```bash
docker compose up --build
```
