"""Simulate incoming operational issues by inserting random records."""

import argparse
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.database import Base, get_engine, get_session_factory
from app.models import Issue

SERVICES = [
    "auth-service",
    "billing-service",
    "notification-service",
    "reporting-service",
    "user-management-service",
    "data-sync-worker",
]

ENVIRONMENTS = ["development", "staging", "production"]
CATEGORIES = ["bug", "performance", "reliability", "deployment", "data", "security"]
SEVERITIES = ["low", "medium", "high", "critical"]
STATUSES = ["open", "in_progress", "resolved", "ignored"]

TITLES = [
    "Elevated error rate detected",
    "Memory usage spike on worker nodes",
    "Database connection pool exhausted",
    "Cache invalidation lag",
    "Slow query on user lookup",
    "Failed health check on pod restart",
    "Message consumer lag increasing",
    "Disk space warning on log volume",
    "Intermittent 503 from load balancer",
    "Schema validation failure on ingest",
    "Dead letter queue growing",
    "Cross-region replication delay",
]

DESCRIPTIONS = [
    "Automated monitoring detected an anomaly. Investigation required.",
    "On-call engineer reported degraded performance during peak hours.",
    "Alert fired from observability stack. Threshold exceeded for 10+ minutes.",
    "Customer support ticket cluster suggests a systemic issue.",
    "Deployment canary showed regression; rollback may be needed.",
    "Batch job runtime exceeded SLA by 3x.",
]


def generate_issue() -> Issue:
    severity = random.choices(SEVERITIES, weights=[30, 35, 25, 10])[0]
    environment = random.choices(ENVIRONMENTS, weights=[15, 25, 60])[0]
    is_customer_facing = random.random() < (0.6 if environment == "production" else 0.2)

    if severity == "critical":
        affected = random.randint(500, 5000)
    elif severity == "high":
        affected = random.randint(50, 800)
    elif severity == "medium":
        affected = random.randint(5, 200)
    else:
        affected = random.randint(0, 20)

    return Issue(
        title=random.choice(TITLES),
        description=random.choice(DESCRIPTIONS),
        service_name=random.choice(SERVICES),
        environment=environment,
        category=random.choice(CATEGORIES),
        severity=severity,
        status=random.choices(STATUSES, weights=[50, 25, 15, 10])[0],
        affected_users=affected,
        is_customer_facing=is_customer_facing,
        is_recurring=random.random() < 0.25,
    )


def main(count: int):
    engine = get_engine()
    Base.metadata.create_all(bind=engine)
    db = get_session_factory()()
    try:
        for _ in range(count):
            db.add(generate_issue())
        db.commit()
        print(f"Generated {count} issue(s).")
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate random operational issues")
    parser.add_argument("-n", "--count", type=int, default=5, help="Number of issues to create")
    args = parser.parse_args()
    main(args.count)
