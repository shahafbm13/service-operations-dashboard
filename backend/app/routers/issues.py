from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import (
    IssueResponse,
    IssueSummary,
    SortField,
    SortOrder,
    StatusUpdate,
)
from app.services import issue_service

router = APIRouter(prefix="/issues", tags=["issues"])


@router.get("", response_model=list[IssueResponse])
def list_issues(
    db: Annotated[Session, Depends(get_db)],
    status: str | None = None,
    severity: str | None = None,
    environment: str | None = None,
    category: str | None = None,
    service_name: str | None = None,
    is_customer_facing: bool | None = None,
    is_recurring: bool | None = None,
    sort_by: SortField = "created_at",
    sort_order: SortOrder = "desc",
):
    return issue_service.list_issues(
        db,
        status=status,
        severity=severity,
        environment=environment,
        category=category,
        service_name=service_name,
        is_customer_facing=is_customer_facing,
        is_recurring=is_recurring,
        sort_by=sort_by,
        sort_order=sort_order,
    )


@router.get("/summary", response_model=IssueSummary)
def get_summary(db: Annotated[Session, Depends(get_db)]):
    return issue_service.get_summary(db)


@router.get("/top-priority", response_model=list[IssueResponse])
def get_top_priority(
    db: Annotated[Session, Depends(get_db)],
    limit: Annotated[int, Query(ge=1, le=50)] = 5,
):
    return issue_service.get_top_priority(db, limit=limit)


@router.get("/{issue_id}", response_model=IssueResponse)
def get_issue(issue_id: int, db: Annotated[Session, Depends(get_db)]):
    issue = issue_service.get_issue(db, issue_id)
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")
    return issue


@router.patch("/{issue_id}/status", response_model=IssueResponse)
def update_status(
    issue_id: int,
    body: StatusUpdate,
    db: Annotated[Session, Depends(get_db)],
):
    issue = issue_service.update_issue_status(db, issue_id, body.status)
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")
    return issue
