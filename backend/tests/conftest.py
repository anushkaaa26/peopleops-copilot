"""Shared pytest fixtures for PeopleOps Copilot backend tests."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.seeds.init_all import init_all_data


@pytest.fixture(scope="session", autouse=True)
def bootstrap_test_data():
    init_all_data(force=True)
    yield


@pytest.fixture()
def client() -> TestClient:
    with TestClient(app) as c:
        yield c
