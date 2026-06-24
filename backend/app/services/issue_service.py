from sqlalchemy.orm import Session

from app.models import Issue
from app.priority_engine import PriorityResult, calculate_priority
from app.schemas import IssueCreate, IssueResponse, IssueSummary, SortField, SortOrder


def _to_response(issue: Issue) -> IssueResponse:
    priority: PriorityResult = calculate_priority(
        severity=issue.severity,
        environment=issue.environment,
        affected_users=issue.affected_users,
        is_customer_facing=issue.is_customer_facing,
        is_recurring=issue.is_recurring,
        status=issue.status,
    )
    return IssueResponse(
        id=issue.id,
        title=issue.title,
        description=issue.description,
        service_name=issue.service_name,
        environment=issue.environment,
        category=issue.category,
        severity=issue.severity,
        status=issue.status,
        affected_users=issue.affected_users,
        is_customer_facing=issue.is_customer_facing,
        is_recurring=issue.is_recurring,
        priority_score=priority.priority_score,
        priority_tier=priority.priority_tier,
        priority_explanation=priority.explanation,
        recommended_action=priority.recommended_action,
        created_at=issue.created_at,
        updated_at=issue.updated_at,
    )


def _severity_rank(severity: str) -> int:
    order = {"low": 1, "medium": 2, "high": 3, "critical": 4}
    return order.get(severity, 0)


def list_issues(
    db: Session,
    *,
    status: str | None = None,
    severity: str | None = None,
    environment: str | None = None,
    category: str | None = None,
    service_name: str | None = None,
    is_customer_facing: bool | None = None,
    is_recurring: bool | None = None,
    sort_by: SortField = "created_at",
    sort_order: SortOrder = "desc",
) -> list[IssueResponse]:
    query = db.query(Issue)

    if status:
        query = query.filter(Issue.status == status)
    if severity:
        query = query.filter(Issue.severity == severity)
    if environment:
        query = query.filter(Issue.environment == environment)
    if category:
        query = query.filter(Issue.category == category)
    if service_name:
        query = query.filter(Issue.service_name == service_name)
    if is_customer_facing is not None:
        query = query.filter(Issue.is_customer_facing == is_customer_facing)
    if is_recurring is not None:
        query = query.filter(Issue.is_recurring == is_recurring)

    issues = query.all()
    responses = [_to_response(issue) for issue in issues]

    reverse = sort_order == "desc"

    if sort_by == "priority_score":
        responses.sort(key=lambda r: r.priority_score, reverse=reverse)
    elif sort_by == "severity":
        responses.sort(key=lambda r: _severity_rank(r.severity), reverse=reverse)
    elif sort_by == "affected_users":
        responses.sort(key=lambda r: r.affected_users, reverse=reverse)
    else:
        responses.sort(key=lambda r: r.created_at, reverse=reverse)

    return responses


def get_issue(db: Session, issue_id: int) -> IssueResponse | None:
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        return None
    return _to_response(issue)


def update_issue_status(db: Session, issue_id: int, status: str) -> IssueResponse | None:
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        return None
    issue.status = status
    db.commit()
    db.refresh(issue)
    return _to_response(issue)


def get_summary(db: Session) -> IssueSummary:
    open_issues = db.query(Issue).filter(Issue.status.in_(["open", "in_progress"])).all()
    responses = [_to_response(i) for i in open_issues]

    critical = sum(1 for r in responses if r.severity == "critical")
    production = sum(1 for r in responses if r.environment == "production")
    customer_facing = sum(1 for r in responses if r.is_customer_facing)
    avg_score = (
        round(sum(r.priority_score for r in responses) / len(responses), 1)
        if responses
        else 0.0
    )

    return IssueSummary(
        total_open=len(responses),
        critical_issues=critical,
        production_issues=production,
        customer_facing_issues=customer_facing,
        average_priority_score=avg_score,
    )


def get_top_priority(db: Session, limit: int = 5) -> list[IssueResponse]:
    open_issues = db.query(Issue).filter(Issue.status.in_(["open", "in_progress"])).all()
    responses = [_to_response(i) for i in open_issues]
    responses.sort(key=lambda r: r.priority_score, reverse=True)
    return responses[:limit]


def create_issue(db: Session, data: IssueCreate) -> IssueResponse:
    issue = Issue(**data.model_dump())
    db.add(issue)
    db.commit()
    db.refresh(issue)
    return _to_response(issue)
