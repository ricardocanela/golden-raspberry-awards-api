"""Business logic: consecutive win intervals per producer."""
from collections import defaultdict
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Movie, MovieProducer


def get_producer_win_intervals(db: Session) -> tuple[list[dict], list[dict]]:
    """
    Calculate intervals between consecutive wins per producer.
    Returns (min_list, max_list):
    - min_list: producers with the shortest interval (fastest consecutive wins);
    - max_list: producers with the longest interval.
    Only movies with winner=True are considered.
    """
    # All movies that won, with their producers
    q = (
        select(Movie.year, MovieProducer.producer)
        .join(MovieProducer, Movie.id == MovieProducer.movie_id)
        .where(Movie.winner == True)
        .order_by(MovieProducer.producer, Movie.year)
    )
    rows = db.execute(q).all()

    # producer -> sorted list of unique win years (dedupe in case of duplicate loads)
    wins_by_producer: dict[str, list[int]] = defaultdict(list)
    for year, producer in rows:
        wins_by_producer[producer].append(year)
    wins_by_producer = {p: sorted(set(years)) for p, years in wins_by_producer.items()}

    # Build intervals: for each producer with >= 2 wins, consecutive pairs
    all_intervals: list[tuple[str, int, int, int]] = []  # (producer, interval, prev, following)
    for producer, years in wins_by_producer.items():
        if len(years) < 2:
            continue
        for i in range(1, len(years)):
            prev, following = years[i - 1], years[i]
            interval = following - prev
            all_intervals.append((producer, interval, prev, following))

    if not all_intervals:
        return [], []

    min_interval = min(iv[1] for iv in all_intervals)
    max_interval = max(iv[1] for iv in all_intervals)

    min_list = [
        {"producer": p, "interval": i, "previousWin": prev, "followingWin": fol}
        for p, i, prev, fol in all_intervals
        if i == min_interval
    ]
    max_list = [
        {"producer": p, "interval": i, "previousWin": prev, "followingWin": fol}
        for p, i, prev, fol in all_intervals
        if i == max_interval
    ]

    return min_list, max_list
