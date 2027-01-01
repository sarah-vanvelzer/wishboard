import numpy as np
import psycopg
from fastapi import FastAPI
from psycopg.rows import dict_row
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.db import DATABASE_URL
from app.wishlist import group_gifts

app = FastAPI()
app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/")
def home():
    return FileResponse("app/static/index.html")

@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/themes")
def list_themes():
    # taking dict_row makes each row come back as a dictionary
    # fastAPI turns dictionaries into straight JSON
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        return conn.execute(
            "SELECT id, name, giftability, reason, size, score FROM themes ORDER BY score DESC"
        ).fetchall()


PINS_PER_THEME = 6


def get_theme_pins(conn, cluster):
    # Get the 100 pins closest to the theme's average (repeated images count once)
    rows = conn.execute("""
        SELECT image_url, AVG(embedding)::real[] AS vector FROM pins
        WHERE cluster = %(cluster)s AND image_url IS NOT NULL AND embedding IS NOT NULL
        GROUP BY image_url
        ORDER BY MIN(embedding <=> (SELECT AVG(embedding) FROM pins WHERE cluster = %(cluster)s))
        LIMIT 100
    """, {"cluster": cluster}).fetchall()
    if not rows:
        return []

    vectors = np.array([r["vector"] for r in rows])
    vectors = vectors / np.linalg.norm(vectors, axis=1, keepdims=True)

    # Start with the most typical pin, then keep adding the one least like those already picked
    picked = [0]
    while len(picked) < min(PINS_PER_THEME, len(rows)):
        similarity = (vectors @ vectors[picked].T).max(axis=1)
        similarity[picked] = np.inf
        picked.append(int(similarity.argmin()))
    return [rows[i]["image_url"] for i in picked]


@app.get("/wishlist")
def wishlist():
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        # Combine the two tables (matching theme_id to theme's id)
        rows = conn.execute("""
            SELECT t.id AS theme_id, t.name AS theme, t.cluster, t.giftability, t.reason, t.size,
                   g.name, g.why, g.link
            FROM gifts g
            JOIN themes t ON t.id = g.theme_id
            ORDER BY t.score DESC
        """).fetchall()
        themes = group_gifts(rows)
        for theme in themes:
            theme["pins"] = get_theme_pins(conn, theme["cluster"])
    return themes