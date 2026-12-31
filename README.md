# Wishboard 🎄
![CI](https://github.com/sarah-vanvelzer/wishboard/actions/workflows/ci.yml/badge.svg)

Turns 22,000+ saved Pinterest pins into themes and a ranked Christmas gift list,
using CLIP embeddings, clustering, and an LLM agent.

## How it works
1. **Parse**: reads the Pinterest data export (HTML) into a shared `Pin` format
2. **Store**: saves pins to PostgreSQL (deduplicated with a UNIQUE constraint)
3. **Embed**: CLIP turns each pin's image into a 512-d vector, stored with pgvector
4. **Cluster**: k-means groups similar pins into 20 themes
5. **Name & rank**: Gemini names each theme and scores how giftable it is (structured output)
6. **Find gifts**: an agent plans searches, suggests specific products, and verifies them with web search
7. **Serve**: FastAPI exposes `/themes` and `/wishlist`, plus a simple web page

## Try it with sample data
You need Python 3.12+ and PostgreSQL with the [pgvector](https://github.com/pgvector/pgvector) extension.
No Pinterest export or API key required. These commands assume Postgres is on port 5433, so change it if yours is different.

```bash
git clone https://github.com/sarah-vanvelzer/wishboard.git
cd wishboard
python3 -m venv venv
source venv/bin/activate
pip install -r requirements-api.txt

createdb -h localhost -p 5433 wishboard_demo
for f in schema 002_add_embeddings 003_add_themes 004_add_gifts sample_data; do
  psql -h localhost -p 5433 -d wishboard_demo -v ON_ERROR_STOP=1 -f db/$f.sql
done

DATABASE_URL=postgresql://localhost:5433/wishboard_demo uvicorn app.main:app
```

Then open http://localhost:8000.

## Run it on your own pins
1. Request your data from Pinterest and put the export's HTML files in `data/pinterest_export/pins/`.
2. Create a `.env` file containing `GEMINI_API_KEY=your-key`.
3. Install everything, create the database, and run the pipeline in order:

```bash
pip install -r requirements.txt

createdb -h localhost -p 5433 wishboard
for f in schema 002_add_embeddings 003_add_themes 004_add_gifts; do
  psql -h localhost -p 5433 -d wishboard -v ON_ERROR_STOP=1 -f db/$f.sql
done

export DATABASE_URL=postgresql://localhost:5433/wishboard
python -m app.load_pins      # save pins
python -m app.embed_all      # embed images with CLIP
python -m app.build_themes   # cluster, name, and rank themes
python -m app.build_gifts    # find gifts for the top themes
uvicorn app.main:app
```

## Results
- **22,911** unique pins parsed (6 duplicates removed automatically)
- **99%** of 6,913 missing board labels recovered by joining on board IDs
- **22,874** pins embedded (99.8%)
- Embedding time cut from **~6 hours to 32 minutes** (GPU inference + parallel downloads)

## Tech stack
Python, FastAPI, PostgreSQL, pgvector, CLIP (sentence-transformers), scikit-learn,
Gemini API, DuckDuckGo search

## Engineering notes
- Resumable batch jobs (chunked, skip already-processed rows)
- Retry with exponential backoff for temporary API errors; fail fast on permanent ones
- Request throttling for the search API
- LLM outputs constrained with Pydantic schemas; gift links come from real search results, not the LLM

## Known limitations / next steps
- Some gift links point to category or article pages; next: check links load and look like product pages
- Prefer Canadian retailers
- Check that each link matches the suggested gift
- Cloud deployment
