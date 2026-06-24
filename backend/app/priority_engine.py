"""Deterministic priority scoring for operational issues."""

from dataclasses import dataclass

SEVERITY_WEIGHTS = {
    "low": 10,
    "medium": 25,
    "high": 50,
    "critical": 80,
}

ENVIRONMENT_WEIGHTS = {
    "development": 0,
    "staging": 5,
    "production": 20,
}

STATUS_MULTIPLIERS = {
    "open": 1.0,
    "in_progress": 0.85,
    "resolved": 0.2,
    "ignored": 0.1,
}

TIER_THRESHOLDS = [
    (75, "critical"),
    (50, "high"),
    (25, "medium"),
    (0, "low"),
]


@dataclass
class PriorityResult:
    priority_score: float
    priority_tier: str
    explanation: list[str]
    recommended_action: str


def _user_impact_score(affected_users: int) -> tuple[float, str | None]:
    if affected_users >= 1000:
        return 15.0, f"High user impact: {affected_users:,} affected users"
    if affected_users >= 100:
        return 10.0, f"Moderate user impact: {affected_users:,} affected users"
    if affected_users >= 10:
        return 5.0, f"Limited user impact: {affected_users:,} affected users"
    if affected_users > 0:
        return 2.0, f"Minimal user impact: {affected_users} affected user(s)"
    return 0.0, None


def _tier_from_score(score: float) -> str:
    for threshold, tier in TIER_THRESHOLDS:
        if score >= threshold:
            return tier
    return "low"


def _recommended_action(
    tier: str,
    environment: str,
    is_customer_facing: bool,
    is_recurring: bool,
    status: str,
    severity: str,
) -> str:
    if status in ("resolved", "ignored"):
        return "No action required: issue is closed or deprioritized."

    if tier == "critical" or (environment == "production" and is_customer_facing and severity in ("critical", "high")):
        return "Prioritize immediately: production customer-facing issue."

    if is_recurring and severity in ("medium", "high", "critical"):
        return "Investigate recurrence: this issue has happened multiple times."

    if tier == "high":
        return "Address soon: high operational impact detected."

    if tier == "medium":
        return "Schedule for current sprint: moderate priority issue."

    return "Can be scheduled later: low severity and not customer-facing."


def calculate_priority(
    severity: str,
    environment: str,
    affected_users: int,
    is_customer_facing: bool,
    is_recurring: bool,
    status: str,
) -> PriorityResult:
    explanation: list[str] = []

    severity_score = SEVERITY_WEIGHTS.get(severity, 10)
    explanation.append(f"Severity ({severity}): +{severity_score} points")

    env_score = ENVIRONMENT_WEIGHTS.get(environment, 0)
    if env_score:
        explanation.append(f"Environment ({environment}): +{env_score} points")

    user_score, user_note = _user_impact_score(affected_users)
    if user_note:
        explanation.append(f"{user_note}: +{user_score} points")

    customer_score = 10.0 if is_customer_facing else 0.0
    if is_customer_facing:
        explanation.append("Customer-facing impact: +10 points")

    recurring_score = 8.0 if is_recurring else 0.0
    if is_recurring:
        explanation.append("Recurring issue: +8 points")

    base_score = severity_score + env_score + user_score + customer_score + recurring_score
    multiplier = STATUS_MULTIPLIERS.get(status, 1.0)
    final_score = round(base_score * multiplier, 1)

    if multiplier < 1.0:
        explanation.append(f"Status ({status}): score adjusted by ×{multiplier}")

    tier = _tier_from_score(final_score)
    action = _recommended_action(
        tier, environment, is_customer_facing, is_recurring, status, severity
    )

    return PriorityResult(
        priority_score=final_score,
        priority_tier=tier,
        explanation=explanation,
        recommended_action=action,
    )
