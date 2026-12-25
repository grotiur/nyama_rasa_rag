# Nyama Rasa RAG

Assistant **Rasa Community (Open Source 3.6)** qui répond aux questions sur Nyama par **RAG**, **en français ou en anglais** selon la langue détectée du message :

1. NLU Rasa bilingue (intents + fallback), avec garde-fous si une question produit est prise pour une salutation
2. Dans une même session, salutations et au revoir ne se répètent pas mot pour mot
3. Détection de langue (`fr` / `en`) puis recherche hybride (sens + mots-clés) dans `knowledge/*.md` (FR) et `knowledge/*.en.md` (EN)
4. Réponse grounded dans la même langue, formulée en messages courts, avec le profil de l'utilisateur (métier, compte) et une invitation à créer un compte ou demander une démo. Si une clé OpenRouter est fournie, le LLM reformule uniquement à partir des passages récupérés

Pas de Rasa Pro / Enterprise Search.

## Prérequis

- Python **3.10**
- 2 Go d’espace pour le modèle d’embeddings (premier lancement)

## Installation

```bash
cd nyama_rasa_rag
# python -m venv .venv
conda create -n rasa_venv python=3.10.16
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
rasa run actions --port 5056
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
2. Relancer `python scripts/build_index.py` pour reconstruire l’index
3. Redémarrer `rasa run actions --port 5056`

Sans clé `OPENROUTER_API_KEY`, le bot répond à partir des passages récupérés, en phrases courtes et dans la langue de l'utilisateur. Avec une clé, il reformule **uniquement** à partir de ces passages. Au fil de la conversation, il retient le métier et si la personne a déjà un compte, pour adapter la suite.

## Intégration site Nyama (WebChat)

L’assistant de la landing (`nyama_web`) appelle le canal **REST** Rasa, pas OpenRouter.

1. Dans `nyama_rasa_rag` : `rasa run actions --port 5056` puis `rasa run --enable-api --cors "*"`
2. Dans `nyama_web/.env` :

```
VITE_RASA_URL=http://localhost:5005
```

En développement, Vite proxifie aussi `/rasa` → `localhost:5005`.

Le widget envoie `POST {VITE_RASA_URL}/webhooks/rest/webhook` avec `{ sender, message }`. Un `sender` est stocké en `sessionStorage` pour garder le dialogue Rasa.

Alternative widget `rasa-webchat` (Socket.IO) :

```
socketUrl: http://localhost:5005
socketPath: /socket.io/
```

## Docker

```bash
docker compose up --build
```
