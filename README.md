# Institution Quiz

This is a timed quiz game where players attempt to name as many institutions within a selected country as possible before the clock runs out.

The game supports multiple countries and uses fuzzy matching to intelligently validate user inputs, allowing for minor spelling variations and real-world naming differences.

Players have access to anonymous, per-device score history, along with global statistics such as total play counts per country.

Each country dataset currently includes the top 100 institutions ranked by research output (2021–2025). These institutions are not limited to universities and also include companies, government research bodies, and hospitals, etc.

---

## Live Demo
 
🌐 [institution-quiz.vercel.app](https://institution-quiz.vercel.app)
 
---
 
## What this repo contains
 
- `frontend/` — static UI files: `index.html` (country picker) and `quiz.html` (game page).
- `api/` — FastAPI backend and data files:
    - `main.py` — FastAPI application exposing the quiz API (endpoints: `/api/institutions`, `/api/check`, `/api/scores`, `/api/scores/{anon_id}`, `/api/plays`).
    - `database.py` — PostgreSQL helpers and table initialization using Neon.
    - `ins_data.py` — in-memory institution lists keyed by country code.
    - `requirements.txt` — Python dependencies for the backend.
---
 
## Running locally
 
### Prerequisites
 
- Python 3.10+
- A [Neon](https://neon.tech) Postgres database (free tier)

### Backend
 
1. Create a `.env` file in the `api/` folder:
    ```
    DATABASE_URL=postgresql://user:password@host/dbname?sslmode=require
    ```
 
2. Open a terminal from the project root:
```powershell
python -m venv .venv
.\.venv\Scripts\activate
cd api
pip install -r requirements.txt
uvicorn main:app --reload
```
 
The API will be available at `http://127.0.0.1:8000`.
 
### Frontend
 
Serve the `frontend` folder from a simple static server. Example using Python's built-in server:
 
```powershell
cd frontend
python -m http.server 5500
```
 
Open `http://127.0.0.1:5500/index.html` in your browser. 
 
---
 
## API (summary)
 
- `GET /api/institutions?country={code}` — returns the institution list for `{code}` (e.g. `uk`, `us`, `cn`, `jp`, `de`, `in`).
- `POST /api/check` — JSON `{ answer, country }` → checks the submitted answer and returns match result.
- `POST /api/scores` — JSON `{ anon_id, country, score, total, timezone, screen_width }` → saves a score and increments global plays.
- `GET /api/scores/{anon_id}` — returns best-per-country and recent history for the given device `anon_id`.
- `GET /api/plays` — returns global play counts per country.
---
 
## Answer matching behavior
 
The backend attempts matches in this order:
 
1. Exact full-name match (after normalizing accents e.g. `ü → u`)
2. Abbreviation match (e.g. `WHU` for `Wuhan University (WHU)`)
3. Substring match (e.g. `university of tokyo` matches `The University of Tokyo (UT)`)
4. Fuzzy match using `difflib.get_close_matches` — single-word inputs only, to catch typos like `oxfrd` without causing false positives on multi-word inputs
If multiple candidates match the submitted text the API responds with a `Too ambiguous.` message.
 
---
 
## Adding a new country
 
1. Add the list to `api/ins_data.py` using the country code as the key.
2. Add a country card to `frontend/index.html` and include the country in the frontend `COUNTRY_META`, `FLAGS`, and `NAMES` objects (in `quiz.html` and `index.html`).
---
 
## Deployment
 
- **Frontend + Backend:** [Vercel](https://vercel.com) — `vercel.json` routes `/api/*` requests to the FastAPI backend and serves `frontend/` as static files.
- **Database:** [Neon](https://neon.tech) Postgres (free tier) — set `DATABASE_URL` as an environment variable in Vercel under **Settings → Environment Variables**.
---
 

