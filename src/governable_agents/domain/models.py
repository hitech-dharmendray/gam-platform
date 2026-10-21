from __future__ import annotations
from datetime import datetime, timezone
from enum import StrEnum
from typing import Any
from uuid import uuid4
from pydantic import BaseModel, Field, ConfigDict


def utcnow() -> datetime:
    return datetime.now(timezone.utc)

class ActionDisposition(StrEnum):
    AUTO_ALLOWED = "auto_allowed"
    APPROVAL_REQUIRED = "approval_required"
    PROHIBITED = "prohibited"

class RunStatus(StrEnum):
    RECEIVED = "received"
    RUNNING = "running"
    PENDING_APPROVAL = "pending_approval"
    COMPLETED = "completed"
    REJECTED = "rejected"
    FAILED = "failed"
    EXPIRED = "expired"

class ApprovalDecision(StrEnum):
    APPROVE = "approve"
    REJECT = "reject"
    REQUEST_CHANGES = "request_changes"
    CANCEL = "cancel"

class ToolRisk(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class UserContext(BaseModel):
    subject_id: str
    tenant_id: str = "local"
    display_name: str | None = None
    roles: set[str] = Field(default_factory=set)
    claims: dict[str, Any] = Field(default_factory=dict)

class ToolRequest(BaseModel):
    tool_name: str
    tool_version: str = "1.0.0"
    operation: str
    arguments: dict[str, Any] = Field(default_factory=dict)
    idempotency_key: str | None = None

class PolicyDecision(BaseModel):
    disposition: ActionDisposition
    risk: ToolRisk
    reasons: list[str] = Field(default_factory=list)
    policy_version: str = "2026-10-12"

class ApprovalRecord(BaseModel):
    approval_id: str = Field(default_factory=lambda: str(uuid4()))
    run_id: str
    request_hash: str
    status: str = "pending"
    requested_at: datetime = Field(default_factory=utcnow)
    expires_at: datetime
    decided_at: datetime | None = None
    decided_by: str | None = None
    decision: ApprovalDecision | None = None
    comments: str | None = None

class RunRecord(BaseModel):
    model_config = ConfigDict(use_enum_values=True)
    run_id: str = Field(default_factory=lambda: str(uuid4()))
    correlation_id: str = Field(default_factory=lambda: str(uuid4()))
    thread_id: str = Field(default_factory=lambda: str(uuid4()))
    requester: UserContext
    prompt: str
    tool_request: ToolRequest
    status: RunStatus = RunStatus.RECEIVED
    policy: PolicyDecision | None = None
    approval_id: str | None = None
    result: dict[str, Any] | None = None
    error: dict[str, Any] | None = None
    created_at: datetime = Field(default_factory=utcnow)
    updated_at: datetime = Field(default_factory=utcnow)
    version: int = 1

class AuditEvent(BaseModel):
    event_id: str = Field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = Field(default_factory=utcnow)
    run_id: str
    trace_id: str
    actor: str
    action: str
    resource: str
    outcome: str
    policy_version: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
