import psycopg

from app.db import DATABASE_URL, save_pins
from app.pinterest import parse_export


def main():
    pins = parse_export("data/pinterest_export/pins")
    print(f"parsed {len(pins)} pins")

    # Safe to rerun: pins already in the table are skipped
    save_pins(pins)

    with psycopg.connect(DATABASE_URL) as conn:
        total = conn.execute("SELECT COUNT(*) FROM pins").fetchone()[0]
    print(f"{total} pins in the database")


if __name__ == "__main__":
    main()