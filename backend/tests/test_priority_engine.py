from app.priority_engine import calculate_priority


def test_critical_production_customer_facing():
    result = calculate_priority(
        severity="critical",
        environment="production",
        affected_users=2000,
        is_customer_facing=True,
        is_recurring=False,
        status="open",
    )
    assert result.priority_tier in ("high", "critical")
    assert result.priority_score >= 75


def test_low_staging_no_impact():
    result = calculate_priority(
        severity="low",
        environment="staging",
        affected_users=0,
        is_customer_facing=False,
        is_recurring=False,
        status="open",
    )
    assert result.priority_tier == "low"
    assert result.priority_score < 25


def test_recurring_boosts_score():
    one_time = calculate_priority(
        severity="medium",
        environment="production",
        affected_users=50,
        is_customer_facing=False,
        is_recurring=False,
        status="open",
    )
    recurring = calculate_priority(
        severity="medium",
        environment="production",
        affected_users=50,
        is_customer_facing=False,
        is_recurring=True,
        status="open",
    )
    assert recurring.priority_score > one_time.priority_score


def test_resolved_reduces_score():
    open_result = calculate_priority(
        severity="high",
        environment="production",
        affected_users=100,
        is_customer_facing=True,
        is_recurring=False,
        status="open",
    )
    resolved = calculate_priority(
        severity="high",
        environment="production",
        affected_users=100,
        is_customer_facing=True,
        is_recurring=False,
        status="resolved",
    )
    assert resolved.priority_score < open_result.priority_score
