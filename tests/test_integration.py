"""
Integration tests: ensure API data matches the CSV data provided.
"""
import csv
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.main import app


def test_producer_intervals_response_structure(client: TestClient):
    """Ensure the endpoint returns the specified format (min/max with producer, interval, previousWin, followingWin)."""
    response = client.get("/api/producers/intervals")
    assert response.status_code == 200
    data = response.json()
    assert "min" in data
    assert "max" in data
    assert isinstance(data["min"], list)
    assert isinstance(data["max"], list)

    for item in data["min"] + data["max"]:
        assert "producer" in item and isinstance(item["producer"], str)
        assert "interval" in item and isinstance(item["interval"], int)
        assert "previousWin" in item and isinstance(item["previousWin"], int)
        assert "followingWin" in item and isinstance(item["followingWin"], int)
        assert item["followingWin"] - item["previousWin"] == item["interval"]


def test_producer_intervals_min_from_csv(client: TestClient):
    """
    Ensure min data matches the CSV.
    Joel Silver won in 1990 (The Adventures of Ford Fairlane) and 1991 (Hudson Hawk) -> interval 1.
    """
    response = client.get("/api/producers/intervals")
    assert response.status_code == 200
    data = response.json()
    min_items = data["min"]
    assert len(min_items) >= 1
    # Minimum interval should be 1 (wins in consecutive years)
    intervals = [x["interval"] for x in min_items]
    assert min(intervals) >= 0
    assert 1 in intervals
    # Joel Silver: 1990 and 1991
    joel = next((x for x in min_items if x["producer"] == "Joel Silver"), None)
    assert joel is not None
    assert joel["interval"] == 1
    assert joel["previousWin"] == 1990
    assert joel["followingWin"] == 1991


def test_producer_intervals_max_consistency(client: TestClient):
    """Ensure max contains only maximum intervals and all entries are consistent."""
    response = client.get("/api/producers/intervals")
    assert response.status_code == 200
    data = response.json()
    min_items = data["min"]
    max_items = data["max"]
    assert len(max_items) >= 1
    max_interval = max_items[0]["interval"]
    for item in max_items:
        assert item["interval"] == max_interval
        assert item["followingWin"] - item["previousWin"] == item["interval"]
    min_interval_val = min(x["interval"] for x in min_items)
    assert max_interval >= min_interval_val


def test_producer_intervals_max_from_csv(client: TestClient):
    """
    Ensure max data matches the CSV.
    Matthew Vaughn won in 2002 (Swept Away) and 2015 (Fantastic Four) -> interval 13.
    """
    response = client.get("/api/producers/intervals")
    assert response.status_code == 200
    data = response.json()
    max_items = data["max"]
    matthew = next((x for x in max_items if x["producer"] == "Matthew Vaughn"), None)
    assert matthew is not None
    assert matthew["interval"] == 13
    assert matthew["previousWin"] == 2002
    assert matthew["followingWin"] == 2015


def test_health(client: TestClient):
    """Health check returns 200."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


# --- Edge case tests using temporary CSV files ---


def _make_temp_csv(rows: list[dict]) -> Path:
    """Create a temporary CSV file with the given rows and return its path."""
    tmp = tempfile.NamedTemporaryFile(
        mode="w", suffix=".csv", delete=False, newline="", encoding="utf-8"
    )
    writer = csv.DictWriter(tmp, fieldnames=["year", "title", "studios", "producers", "winner"], delimiter=";")
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    tmp.close()
    return Path(tmp.name)


def _client_with_csv(csv_path: Path) -> TestClient:
    """Return a TestClient that loads the given CSV instead of the default one."""
    with patch("app.main._get_csv_path", return_value=csv_path):
        with TestClient(app) as c:
            yield c


@pytest.fixture
def empty_csv_client():
    """Client backed by an empty CSV (header only, no data rows)."""
    path = _make_temp_csv([])
    yield from _client_with_csv(path)
    path.unlink(missing_ok=True)


@pytest.fixture
def no_winners_client():
    """Client backed by a CSV where no movie is a winner."""
    rows = [
        {"year": "2000", "title": "Movie A", "studios": "Studio", "producers": "Producer X", "winner": ""},
        {"year": "2001", "title": "Movie B", "studios": "Studio", "producers": "Producer X", "winner": ""},
        {"year": "2002", "title": "Movie C", "studios": "Studio", "producers": "Producer Y", "winner": ""},
    ]
    path = _make_temp_csv(rows)
    yield from _client_with_csv(path)
    path.unlink(missing_ok=True)


@pytest.fixture
def single_win_client():
    """Client backed by a CSV where producers have only one win each (no intervals possible)."""
    rows = [
        {"year": "2000", "title": "Movie A", "studios": "Studio", "producers": "Producer X", "winner": "yes"},
        {"year": "2001", "title": "Movie B", "studios": "Studio", "producers": "Producer Y", "winner": "yes"},
        {"year": "2002", "title": "Movie C", "studios": "Studio", "producers": "Producer Z", "winner": "yes"},
    ]
    path = _make_temp_csv(rows)
    yield from _client_with_csv(path)
    path.unlink(missing_ok=True)


@pytest.fixture
def multiple_intervals_client():
    """Client backed by a CSV with known multiple-win producers for controlled assertions."""
    rows = [
        {"year": "2000", "title": "Movie A", "studios": "Studio", "producers": "Alpha", "winner": "yes"},
        {"year": "2005", "title": "Movie B", "studios": "Studio", "producers": "Alpha", "winner": "yes"},
        {"year": "2001", "title": "Movie C", "studios": "Studio", "producers": "Beta", "winner": "yes"},
        {"year": "2002", "title": "Movie D", "studios": "Studio", "producers": "Beta", "winner": "yes"},
        {"year": "2010", "title": "Movie E", "studios": "Studio", "producers": "Gamma", "winner": "yes"},
    ]
    path = _make_temp_csv(rows)
    yield from _client_with_csv(path)
    path.unlink(missing_ok=True)


def test_empty_csv_returns_empty_lists(empty_csv_client: TestClient):
    """An empty CSV should return empty min and max lists."""
    response = empty_csv_client.get("/api/producers/intervals")
    assert response.status_code == 200
    data = response.json()
    assert data == {"min": [], "max": []}


def test_no_winners_returns_empty_lists(no_winners_client: TestClient):
    """A CSV with no winners should return empty min and max lists."""
    response = no_winners_client.get("/api/producers/intervals")
    assert response.status_code == 200
    data = response.json()
    assert data == {"min": [], "max": []}


def test_single_win_per_producer_returns_empty_lists(single_win_client: TestClient):
    """Producers with only one win each should return empty min and max lists (no intervals)."""
    response = single_win_client.get("/api/producers/intervals")
    assert response.status_code == 200
    data = response.json()
    assert data == {"min": [], "max": []}


def test_multiple_intervals_correct_min_max(multiple_intervals_client: TestClient):
    """With controlled data: Beta has interval 1 (min), Alpha has interval 5 (max)."""
    response = multiple_intervals_client.get("/api/producers/intervals")
    assert response.status_code == 200
    data = response.json()

    # Min: Beta (2001 -> 2002, interval 1)
    assert len(data["min"]) == 1
    assert data["min"][0]["producer"] == "Beta"
    assert data["min"][0]["interval"] == 1
    assert data["min"][0]["previousWin"] == 2001
    assert data["min"][0]["followingWin"] == 2002

    # Max: Alpha (2000 -> 2005, interval 5)
    assert len(data["max"]) == 1
    assert data["max"][0]["producer"] == "Alpha"
    assert data["max"][0]["interval"] == 5
    assert data["max"][0]["previousWin"] == 2000
    assert data["max"][0]["followingWin"] == 2005
