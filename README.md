# Institution Quiz

This is a timed quiz game where players attempt to name as many institutions within a selected country as possible before the clock runs out.

The game supports multiple countries and uses fuzzy matching to intelligently validate user inputs, allowing for minor spelling variations and real-world naming differences.

Players have access to anonymous, per-device score history, along with global statistics such as total play counts per country.

Each country dataset currently includes the top 100 institutions ranked by research output (2021–2025). These institutions are not limited to universities and also include companies, government research bodies, and hospitals, etc.

---

## What this repo contains

- `frontend/` — static UI files: `index.html` (country picker) and `quiz.html` (game page).
- `backend/` — FastAPI backend and data files:
    - `main.py` — FastAPI application exposing the quiz API (endpoints: `/api/institutions`, `/api/check`, `/api/scores`, `/api/scores/{anon_id}`, `/api/plays`).
    - `database.py` — simple SQLite helpers and initialization.
    - `ins_data.py` — in-memory institution lists keyed by country code.
    - `requirements.txt` — Python dependencies for the backend.


---

## Running locally

### Backend

1. Open a terminal and change into the `backend` folder:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

### Frontend

Serve the `frontend` folder from a simple static server (or open files directly). Example using Python's built-in server:

```powershell
cd frontend
python -m http.server 5500
```

Open `http://127.0.0.1:5500/index.html` in your browser. The frontend expects the backend at `http://127.0.0.1:8000` by default.

---

## API (summary)

- `GET /api/institutions?country={code}` — returns the institution list for `{code}` (e.g. `uk`, `us`, `cn`, `jp`, `de`, `in`).
- `POST /api/check` — JSON `{ answer, country }` → checks the submitted answer and returns match result.
- `POST /api/scores` — JSON `{ anon_id, country, score, total }` → saves a score and increments global plays.
- `GET /api/scores/{anon_id}` — returns best-per-country and recent history for the given device `anon_id`.
- `GET /api/plays` — returns global play counts per country.

---

## Answer matching behavior

The backend attempts matches in this order:

1. Exact full-name match (after normalizing accents)
2. Abbreviation match (e.g. `WHU` for `Wuhan University (WHU)`)
3. Substring match (e.g. `oxford` matches `University of Oxford`)
4. Fuzzy match using `difflib.get_close_matches` for common typos

If multiple candidates match the submitted text the API responds with a `Too ambiguous.` message.

---

## Adding a new country

1. Add the list to `backend/ins_data.py` using the country code as the key.
2. Add a country card to `frontend/index.html` and include the country in the frontend `COUNTRY_META`, `FLAGS`, and `NAMES` objects (in `quiz.html` and `index.html`).

---

## Notes

- The backend enables CORS for common local origins (`127.0.0.1:5500`, `localhost:3000`, etc.). If you serve the frontend from a different origin update the allowlist in `backend/main.py`.
- `requirements.txt` lives in `backend/` and should be used to install the backend dependencies.
