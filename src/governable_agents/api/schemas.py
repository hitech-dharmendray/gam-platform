from pydantic import BaseModel, Field
from governable_agents.domain.models import ToolRequest, ApprovalDecision

class CreateRunRequest(BaseModel):
    prompt: str = Field(min_length=1,max_length=8000)
    requester_id: str
    requester_roles: set[str] = Field(default_factory=set)
    tool_request: ToolRequest

class ApprovalDecisionRequest(BaseModel):
    decision: ApprovalDecision
    approver_id: str
    approver_roles: set[str] = Field(default_factory=set)
    comments: str | None = Field(default=None,max_length=2000)
