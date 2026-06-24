import os
import sys

# Use in-memory SQLite before any app imports
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.database import Base, get_db, get_engine, get_session_factory
from app.main import app
from app.models import Issue

get_engine.cache_clear()
get_session_factory.cache_clear()


@pytest.fixture
def db_session() -> Session:
    engine = get_engine()
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    session = get_session_factory()()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client(db_session: Session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def sample_issue(db_session: Session):
    issue = Issue(
        title="Test login failure",
        description="Users cannot log in",
        service_name="auth-service",
        environment="production",
        category="bug",
        severity="critical",
        status="open",
        affected_users=500,
        is_customer_facing=True,
        is_recurring=False,
    )
    db_session.add(issue)
    db_session.commit()
    db_session.refresh(issue)
    return issue


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


def test_list_issues_empty(client):
    response = client.get("/issues")
    assert response.status_code == 200
    assert response.json() == []


def test_get_issue(client, sample_issue):
    response = client.get(f"/issues/{sample_issue.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Test login failure"
    assert data["priority_score"] > 0
    assert data["priority_tier"] in ("low", "medium", "high", "critical")
    assert len(data["priority_explanation"]) > 0
    assert data["recommended_action"]


def test_get_issue_not_found(client):
    response = client.get("/issues/9999")
    assert response.status_code == 404


def test_update_status(client, sample_issue):
    response = client.patch(
        f"/issues/{sample_issue.id}/status",
        json={"status": "in_progress"},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "in_progress"


def test_summary(client, sample_issue):
    response = client.get("/issues/summary")
    assert response.status_code == 200
    data = response.json()
    assert data["total_open"] == 1
    assert data["critical_issues"] == 1
    assert data["production_issues"] == 1
    assert data["customer_facing_issues"] == 1
    assert data["average_priority_score"] > 0


def test_top_priority(client, sample_issue):
    response = client.get("/issues/top-priority")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["id"] == sample_issue.id


def test_filter_by_status(client, db_session, sample_issue):
    resolved = Issue(
        title="Resolved issue",
        description="Already fixed",
        service_name="billing-service",
        environment="staging",
        category="bug",
        severity="low",
        status="resolved",
        affected_users=0,
        is_customer_facing=False,
        is_recurring=False,
    )
    db_session.add(resolved)
    db_session.commit()

    response = client.get("/issues", params={"status": "open"})
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["status"] == "open"


def test_sort_by_priority(client, db_session):
    low = Issue(
        title="Low priority",
        description="Minor",
        service_name="auth-service",
        environment="development",
        category="bug",
        severity="low",
        status="open",
        affected_users=0,
        is_customer_facing=False,
        is_recurring=False,
    )
    high = Issue(
        title="High priority",
        description="Major",
        service_name="auth-service",
        environment="production",
        category="security",
        severity="critical",
        status="open",
        affected_users=2000,
        is_customer_facing=True,
        is_recurring=True,
    )
    db_session.add_all([low, high])
    db_session.commit()

    response = client.get("/issues", params={"sort_by": "priority_score", "sort_order": "desc"})
    assert response.status_code == 200
    scores = [i["priority_score"] for i in response.json()]
    assert scores == sorted(scores, reverse=True)
