from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Environment = Literal["development", "staging", "production"]
Category = Literal["bug", "performance", "reliability", "deployment", "data", "security"]
Severity = Literal["low", "medium", "high", "critical"]
Status = Literal["open", "in_progress", "resolved", "ignored"]
PriorityTier = Literal["low", "medium", "high", "critical"]
SortField = Literal["created_at", "severity", "priority_score", "affected_users"]
SortOrder = Literal["asc", "desc"]


class IssueBase(BaseModel):
    title: str
    description: str
    service_name: str
    environment: Environment
    category: Category
    severity: Severity
    status: Status = "open"
    affected_users: int = Field(ge=0)
    is_customer_facing: bool = False
    is_recurring: bool = False


class IssueCreate(IssueBase):
    pass


class IssueResponse(IssueBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    priority_score: float
    priority_tier: PriorityTier
    priority_explanation: list[str]
    recommended_action: str
    created_at: datetime
    updated_at: datetime


class StatusUpdate(BaseModel):
    status: Status


class IssueSummary(BaseModel):
    total_open: int
    critical_issues: int
    production_issues: int
    customer_facing_issues: int
    average_priority_score: float


class HealthResponse(BaseModel):
    status: str
    database: str
