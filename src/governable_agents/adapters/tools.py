from __future__ import annotations
from typing import Any
from governable_agents.core.errors import Conflict
from governable_agents.domain.models import ToolRequest, UserContext

class AccountHistoryTool:
    name="account.history.read"; version="1.0.0"; write_operation=False
    async def authorize(self,user:UserContext,request:ToolRequest)->bool:
        return "customer_service" in user.roles or "finance_approver" in user.roles
    async def execute(self,request:ToolRequest,user:UserContext)->dict[str,Any]:
        account_id=str(request.arguments.get("account_id","unknown"))
        return {"account_id":account_id,"prior_credit_count":0,"source":"reference-adapter","retrieved_by":user.subject_id}

class CreditAdjustmentTool:
    name="finance.credit.create"; version="1.0.0"; write_operation=True
    def __init__(self): self.outcomes={}
    async def authorize(self,user:UserContext,request:ToolRequest)->bool:
        return "customer_service" in user.roles
    async def execute(self,request:ToolRequest,user:UserContext)->dict[str,Any]:
        key=request.idempotency_key
        if not key: raise Conflict("Write operations require an idempotency key")
        payload=(str(request.arguments.get("account_id")),float(request.arguments.get("amount",0)))
        if key in self.outcomes:
            if self.outcomes[key]["payload"]!=payload: raise Conflict("Idempotency key reused with different payload")
            return self.outcomes[key]["result"]
        result={"transaction_id":f"credit-{len(self.outcomes)+1}","status":"posted","account_id":payload[0],"amount":payload[1]}
        self.outcomes[key]={"payload":payload,"result":result}
        return result
