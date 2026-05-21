import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from difflib import get_close_matches
import re 
import unicodedata

from database import init_db, get_db
from ins_data import INSTITUTIONS 


# Create the FastAPI application object.
app = FastAPI()

# Configure CORS so the browser can call this backend from another origin.
# In development, the frontend may run from a different port than the backend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialise the database on startup
init_db()

# Request model defines the expected JSON shape from the frontend.
class AnswerRequest(BaseModel):
    answer: str
    country: str = "uk" 

class SaveScoreRequest(BaseModel):
    anon_id: str
    country: str
    score: int
    total: int
    timezone: str | None = None
    screen_width: int | None = None

# ── Helpers ────────────────────────────────────────────────────────────────────
def normalize(text: str) -> str:
    """Convert accented characters to ASCII equivalent."""
    return unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode('ascii').lower()

def strip_abbrev(text: str) -> str:
    """Remove parenthetical abbreviations e.g. 'Wuhan University (WHU)' → 'Wuhan University'."""
    return re.sub(r'\s*\(.*?\)', '', text).strip()

def extract_abbrev(text: str) -> str | None:
    """Extract abbreviation from parentheses e.g. 'Wuhan University (WHU)' → 'whu'."""
    match = re.search(r'\(([^)]+)\)', text)
    return match.group(1).lower() if match else None


def check_answer(answer: str, institutions: list[str]) -> dict:
    answer_norm = normalize(answer.strip())

    # Step 0: exact full-name match
    exact_matches = [u for u in institutions if normalize(strip_abbrev(u)) == answer_norm]
    if len(exact_matches) == 1:
        return {"correct": True, "answer": exact_matches[0], "message": f"Correct! You found {exact_matches[0]}."}

    # Step 0b: abbreviation match
    abbrev_matches = [u for u in institutions if extract_abbrev(u) == answer_norm]
    if len(abbrev_matches) == 1:
        return {"correct": True, "answer": abbrev_matches[0], "message": f"Correct! You found {abbrev_matches[0]}."}

    # Step 1: substring match
    substring_matches = [u for u in institutions if answer_norm in normalize(strip_abbrev(u))]
    if len(substring_matches) == 1:
        return {"correct": True, "answer": substring_matches[0], "message": f"Correct! You found {substring_matches[0]}."}
    elif len(substring_matches) > 1:
        exact_substring = [u for u in substring_matches if normalize(strip_abbrev(u)) == answer_norm]
        if len(exact_substring) == 1:
            return {"correct": True, "answer": exact_substring[0], "message": f"Correct! You found {exact_substring[0]}."}
        return {"correct": False, "answer": answer_norm, "message": "Too ambiguous."}

    # Step 2: fuzzy match — only for single words to catch typos
    # Multi-word inputs are specific enough that fuzzy matching causes false positives
    if len(answer_norm.split()) == 1:
        lower_map = {normalize(strip_abbrev(u)): u for u in institutions}
        close_matches = get_close_matches(answer_norm, lower_map.keys(), n=3, cutoff=0.6)
        if len(close_matches) == 1:
            u = lower_map[close_matches[0]]
            return {"correct": True, "answer": u, "message": f"Correct! You found {u}."}
        elif len(close_matches) > 1:
            return {"correct": False, "answer": answer_norm, "message": "Too ambiguous."}

    return {"correct": False, "answer": answer_norm, "message": "Not in the list."}

#  quiz endpoints 

@app.get("/")
async def read_root():
    # A simple health endpoint to verify the backend is running.
    return {"message": "Hello from Top Institutions Quiz backend"}

@app.get("/api/institutions")
def get_institutions(country: str = "uk"):
    """Return the institution list for a given country code."""
    institutions = INSTITUTIONS.get(country.lower())
    if institutions is None:
        raise HTTPException(status_code=404, detail=f"Country '{country}' not found.")
    return {"country": country, "institutions": institutions}

@app.post("/api/check")
def check(req: AnswerRequest):
    """Check a user's answer for the given country."""
    institutions = INSTITUTIONS.get(req.country.lower())
    if institutions is None:
        raise HTTPException(status_code=404, detail=f"Country '{req.country}' not found.")
    return check_answer(req.answer, institutions)

#  scores and plays endpoints

@app.post("/api/scores")
def save_score(req: SaveScoreRequest):
    if not req.anon_id or len(req.anon_id) > 64:
        raise HTTPException(status_code=400, detail="Invalid anon_id.")

    with get_db() as db:
        db.execute("""
            INSERT INTO plays (country, count) VALUES (%s, 1)
            ON CONFLICT (country) DO UPDATE SET count = plays.count + 1
        """, (req.country.lower(),))

        db.execute(
            "INSERT INTO scores (anon_id, country, score, total, timezone, screen_width) VALUES (%s, %s, %s, %s, %s, %s)",
            (req.anon_id, req.country.lower(), req.score, req.total, req.timezone, req.screen_width)
        )

    return {"ok": True}
 
 
@app.get("/api/scores/{anon_id}")
def get_scores(anon_id: str):
    """Return best scores and history for a given anon_id."""
    with get_db() as db:
        db.execute("""
            SELECT country, MAX(score) as best, total
            FROM scores WHERE anon_id = %s
            GROUP BY country, total
        """, (anon_id,))
        bests = db.fetchall()
 
        db.execute("""
            SELECT country, score, total, played_at
            FROM scores WHERE anon_id = %s
            ORDER BY played_at DESC
            LIMIT 50
        """, (anon_id,))
        history = db.fetchall()
 
    return {
        "bests": [dict(r) for r in bests],
        "history": [dict(r) for r in history],
    }
 
 
@app.get("/api/plays")
def get_plays():
    """Return global play counts for all countries."""
    with get_db() as db:
        db.execute("SELECT country, count FROM plays")
        rows = db.fetchall()
    return {"plays": {row["country"]: row["count"] for row in rows}}