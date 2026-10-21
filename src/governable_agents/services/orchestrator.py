from __future__ import annotations
import hashlib, json
from datetime import timedelta
from governable_agents.core.errors import AuthorizationDenied, Conflict, NotFound, PolicyDenied
from governable_agents.domain.contracts import RunRepository, ApprovalRepository, AuditSink, NotificationPort
from governable_agents.domain.models import *
from .policy import PolicyService
from .registry import ToolRegistry
from .safety import PromptSafetyService

class GovernedOrchestrator:
    def __init__(self, runs: RunRepository, approvals: ApprovalRepository, audit: AuditSink, notifications: NotificationPort, registry: ToolRegistry, policy: PolicyService, safety: PromptSafetyService):
        self.runs=runs; self.approvals=approvals; self.audit=audit; self.notifications=notifications
        self.registry=registry; self.policy=policy; self.safety=safety

    async def _audit(self, run: RunRecord, action: str, outcome: str, **metadata):
        await self.audit.append(AuditEvent(run_id=run.run_id, trace_id=run.correlation_id, actor=run.requester.subject_id, action=action, resource=run.tool_request.tool_name, outcome=outcome, policy_version=run.policy.policy_version if run.policy else None, metadata=metadata))

    @staticmethod
    def _request_hash(run: RunRecord) -> str:
        payload={"run_id":run.run_id,"request":run.tool_request.model_dump(mode="json"),"requester":run.requester.subject_id,"policy":run.policy.model_dump(mode="json") if run.policy else None}
        return hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()

    async def start(self, prompt: str, user: UserContext, tool_request: ToolRequest) -> RunRecord:
        run=await self.runs.create(RunRecord(requester=user,prompt=prompt,tool_request=tool_request,status=RunStatus.RUNNING))
        await self._audit(run,"run.started","success")
        safe=await self.safety.evaluate(prompt)
        if not safe.allowed:
            run.status=RunStatus.REJECTED; run.error={"code":"unsafe_prompt","reasons":safe.reasons}
            run=await self.runs.save(run,run.version)
            await self._audit(run,"safety.prompt","blocked",reasons=safe.reasons)
            return run
        tool=self.registry.resolve(tool_request.tool_name,tool_request.tool_version)
        if not await tool.authorize(user,tool_request):
            await self._audit(run,"tool.authorize","denied")
            raise AuthorizationDenied("The represented user or workload is not authorized")
        run.policy=await self.policy.evaluate(tool_request,is_write=tool.write_operation)
        await self._audit(run,"policy.evaluate",run.policy.disposition,risk=run.policy.risk,reasons=run.policy.reasons)
        if run.policy.disposition==ActionDisposition.PROHIBITED:
            run.status=RunStatus.REJECTED; run.error={"code":"policy_prohibited","reasons":run.policy.reasons}
            run=await self.runs.save(run,run.version)
            return run
        if run.policy.disposition==ActionDisposition.APPROVAL_REQUIRED:
            approval=ApprovalRecord(run_id=run.run_id,request_hash=self._request_hash(run),expires_at=utcnow()+timedelta(hours=24))
            approval=await self.approvals.create(approval)
            run.approval_id=approval.approval_id; run.status=RunStatus.PENDING_APPROVAL
            run=await self.runs.save(run,run.version)
            await self.notifications.approval_requested(approval,run)
            await self._audit(run,"approval.requested","pending",approval_id=approval.approval_id)
            return run
        return await self._execute(run,tool)

    async def decide(self, approval_id: str, decision: ApprovalDecision, approver: UserContext, comments: str | None) -> RunRecord:
        approval=await self.approvals.get(approval_id)
        if not approval: raise NotFound("Approval not found")
        if approval.status!="pending": raise Conflict("Approval is no longer pending")
        if approval.expires_at<=utcnow():
            approval.status="expired"; await self.approvals.save(approval)
            run=await self._required_run(approval.run_id); run.status=RunStatus.EXPIRED
            return await self.runs.save(run,run.version)
        run=await self._required_run(approval.run_id)
        if approver.subject_id==run.requester.subject_id or "finance_approver" not in approver.roles:
            raise AuthorizationDenied("Approver is not authorized or segregation of duties failed")
        if approval.request_hash!=self._request_hash(run): raise Conflict("Approval is stale because the governed request changed")
        approval.decision=decision; approval.decided_by=approver.subject_id; approval.decided_at=utcnow(); approval.comments=comments
        approval.status=decision.value; await self.approvals.save(approval)
        await self._audit(run,"approval.decided",decision.value,approver=approver.subject_id)
        if decision!=ApprovalDecision.APPROVE:
            run.status=RunStatus.REJECTED; run.error={"code":"approval_not_granted","decision":decision.value}
            return await self.runs.save(run,run.version)
        tool=self.registry.resolve(run.tool_request.tool_name,run.tool_request.tool_version)
        if not await tool.authorize(run.requester,run.tool_request): raise AuthorizationDenied("Authorization changed before resume")
        refreshed=await self.policy.evaluate(run.tool_request,is_write=tool.write_operation)
        if refreshed.disposition==ActionDisposition.PROHIBITED: raise PolicyDenied("Policy changed before resume")
        return await self._execute(run,tool)

    async def _execute(self, run: RunRecord, tool):
        result=await tool.execute(run.tool_request,run.requester)
        run.result=result; run.status=RunStatus.COMPLETED
        run=await self.runs.save(run,run.version)
        await self._audit(run,"tool.execute","success",idempotency_key=run.tool_request.idempotency_key)
        return run

    async def _required_run(self, run_id: str) -> RunRecord:
        run=await self.runs.get(run_id)
        if not run: raise NotFound("Run not found")
        return run
