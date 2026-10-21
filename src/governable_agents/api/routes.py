from fastapi import APIRouter, Request
from governable_agents.core.errors import NotFound
from governable_agents.domain.models import UserContext
from .schemas import CreateRunRequest, ApprovalDecisionRequest

router=APIRouter()

def get_container(request): return request.app.state.container

@router.get("/health/live")
async def live(): return {"status":"live"}

@router.get("/health/ready")
async def ready(): return {"status":"ready","dependencies":{"reference_adapters":"available"}}

@router.post("/v1/runs")
async def create_run(body:CreateRunRequest, request: Request):
    c=get_container(request)
    user=UserContext(subject_id=body.requester_id,roles=body.requester_roles)
    return await c.orchestrator.start(body.prompt,user,body.tool_request)

@router.get("/v1/runs/{run_id}")
async def get_run(run_id:str, request: Request):
    run=await get_container(request).runs.get(run_id)
    if not run: raise NotFound("Run not found")
    return run

@router.post("/v1/approvals/{approval_id}/decision")
async def decide(approval_id:str,body:ApprovalDecisionRequest,request: Request):
    user=UserContext(subject_id=body.approver_id,roles=body.approver_roles)
    return await get_container(request).orchestrator.decide(approval_id,body.decision,user,body.comments)

@router.get("/v1/audit/{run_id}")
async def audit(run_id:str,request: Request): return await get_container(request).audit.list_for_run(run_id)
