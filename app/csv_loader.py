"""Load the Movielist CSV into the database on application startup."""
import csv
import re
from pathlib import Path

from sqlalchemy.orm import Session

from app.database import engine
from app.models import Base, Movie, MovieProducer


def _parse_producers(producers_str: str) -> list[str]:
    """Split a producers string into individual names (e.g. 'A, B and C' -> ['A','B','C'])."""
    if not producers_str or not producers_str.strip():
        return []
    # Split by comma or " and " (with possible spaces)
    parts = re.split(r",\s*|\s+and\s+", producers_str.strip())
    return [p.strip() for p in parts if p.strip()]


def load_movielist_into_db(csv_path: str | Path) -> None:
    """Read the CSV and insert movies and producers into the database. Drops and recreates tables (supports multiple startups, e.g. tests)."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"CSV not found: {csv_path}")

    with Session(engine) as session:
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f, delimiter=";")
            for row in reader:
                year_str = row.get("year", "").strip()
                if not year_str or not year_str.isdigit():
                    continue
                year = int(year_str)
                title = (row.get("title") or "").strip()
                studios = (row.get("studios") or "").strip() or None
                winner = (row.get("winner") or "").strip().lower() == "yes"
                producers_str = row.get("producers") or ""

                movie = Movie(year=year, title=title, studios=studios, winner=winner)
                session.add(movie)
                session.flush()  # get movie.id

                for name in _parse_producers(producers_str):
                    session.add(MovieProducer(movie_id=movie.id, producer=name))
        session.commit()
