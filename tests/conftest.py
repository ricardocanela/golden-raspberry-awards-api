"""Pytest configuration and fixtures."""
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    """Test client - use as context manager so lifespan (CSV load) runs before requests."""
    with TestClient(app) as c:
        yield c
