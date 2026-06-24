"""Seed the database with realistic demo issues."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.database import Base, get_engine, get_session_factory
from app.models import Issue

SEED_ISSUES = [
    {
        "title": "Login failures increased after deployment",
        "description": "Users report 401 errors when signing in via OAuth after the v2.4.1 auth deployment. Error rate spiked from 0.1% to 4.2% in production.",
        "service_name": "auth-service",
        "environment": "production",
        "category": "deployment",
        "severity": "critical",
        "status": "open",
        "affected_users": 1250,
        "is_customer_facing": True,
        "is_recurring": False,
    },
    {
        "title": "Billing webhook retries are failing",
        "description": "Stripe webhook handler returns 500 on invoice.paid events. Retries exhausted for 47 pending invoices.",
        "service_name": "billing-service",
        "environment": "production",
        "category": "reliability",
        "severity": "high",
        "status": "in_progress",
        "affected_users": 47,
        "is_customer_facing": True,
        "is_recurring": True,
    },
    {
        "title": "Report generation timeout",
        "description": "Monthly analytics reports fail to generate for accounts with >10k records. Query exceeds 30s timeout.",
        "service_name": "reporting-service",
        "environment": "production",
        "category": "performance",
        "severity": "medium",
        "status": "open",
        "affected_users": 23,
        "is_customer_facing": True,
        "is_recurring": False,
    },
    {
        "title": "Notification queue delay",
        "description": "Email and push notifications delayed by 15-30 minutes. Queue depth at 12,000 messages.",
        "service_name": "notification-service",
        "environment": "production",
        "category": "performance",
        "severity": "high",
        "status": "open",
        "affected_users": 890,
        "is_customer_facing": True,
        "is_recurring": True,
    },
    {
        "title": "Data sync job failed for large accounts",
        "description": "Nightly sync worker OOM on accounts with >500k records. 8 accounts affected last run.",
        "service_name": "data-sync-worker",
        "environment": "production",
        "category": "data",
        "severity": "high",
        "status": "open",
        "affected_users": 8,
        "is_customer_facing": False,
        "is_recurring": True,
    },
    {
        "title": "High API latency in production",
        "description": "P95 response time for user profile endpoints exceeds 800ms. No errors, but degraded UX.",
        "service_name": "user-management-service",
        "environment": "production",
        "category": "performance",
        "severity": "medium",
        "status": "in_progress",
        "affected_users": 3200,
        "is_customer_facing": True,
        "is_recurring": False,
    },
    {
        "title": "Staging auth token refresh bug",
        "description": "Refresh tokens expire immediately in staging after config change. Blocks QA testing.",
        "service_name": "auth-service",
        "environment": "staging",
        "category": "bug",
        "severity": "medium",
        "status": "open",
        "affected_users": 5,
        "is_customer_facing": False,
        "is_recurring": False,
    },
    {
        "title": "Dev environment database migration failed",
        "description": "Alembic migration 0042_add_audit_log fails on fresh dev setup due to missing extension.",
        "service_name": "user-management-service",
        "environment": "development",
        "category": "deployment",
        "severity": "low",
        "status": "open",
        "affected_users": 0,
        "is_customer_facing": False,
        "is_recurring": False,
    },
    {
        "title": "Rate limiting misconfiguration",
        "description": "API gateway rate limits set too aggressively for billing endpoints. Legitimate requests throttled.",
        "service_name": "billing-service",
        "environment": "staging",
        "category": "security",
        "severity": "low",
        "status": "resolved",
        "affected_users": 0,
        "is_customer_facing": False,
        "is_recurring": False,
    },
    {
        "title": "Report export CSV encoding issue",
        "description": "Non-ASCII characters corrupted in exported CSV files for international customers.",
        "service_name": "reporting-service",
        "environment": "production",
        "category": "bug",
        "severity": "medium",
        "status": "open",
        "affected_users": 156,
        "is_customer_facing": True,
        "is_recurring": False,
    },
    {
        "title": "Notification duplicate sends",
        "description": "Some users receive the same push notification 2-3 times due to retry logic bug.",
        "service_name": "notification-service",
        "environment": "production",
        "category": "bug",
        "severity": "low",
        "status": "ignored",
        "affected_users": 34,
        "is_customer_facing": True,
        "is_recurring": True,
    },
    {
        "title": "TLS certificate expiring soon",
        "description": "Internal service mesh certificate for data-sync-worker expires in 7 days.",
        "service_name": "data-sync-worker",
        "environment": "production",
        "category": "security",
        "severity": "medium",
        "status": "open",
        "affected_users": 0,
        "is_customer_facing": False,
        "is_recurring": False,
    },
]


def seed():
    engine = get_engine()
    Base.metadata.create_all(bind=engine)
    db = get_session_factory()()
    try:
        existing = db.query(Issue).count()
        if existing > 0:
            print(f"Database already has {existing} issues. Skipping seed.")
            return

        for data in SEED_ISSUES:
            db.add(Issue(**data))
        db.commit()
        print(f"Seeded {len(SEED_ISSUES)} issues.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
