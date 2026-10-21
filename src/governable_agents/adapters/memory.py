import asyncio
from copy import deepcopy
from governable_agents.core.errors import Conflict
from governable_agents.domain.models import RunRecord, ApprovalRecord, AuditEvent, utcnow

class InMemoryRunRepository:
    def __init__(self): self.data={}; self.lock=asyncio.Lock()
    async def create(self, run):
        async with self.lock: self.data[run.run_id]=deepcopy(run)
        return deepcopy(run)
    async def get(self, run_id): return deepcopy(self.data.get(run_id))
    async def save(self, run, expected_version):
        async with self.lock:
            current=self.data.get(run.run_id)
            if not current or current.version!=expected_version: raise Conflict("Run version conflict")
            run.version+=1; run.updated_at=utcnow(); self.data[run.run_id]=deepcopy(run)
        return deepcopy(run)

class InMemoryApprovalRepository:
    def __init__(self): self.data={}
    async def create(self,a): self.data[a.approval_id]=deepcopy(a); return deepcopy(a)
    async def get(self,i): return deepcopy(self.data.get(i))
    async def save(self,a): self.data[a.approval_id]=deepcopy(a); return deepcopy(a)

class InMemoryAuditSink:
    def __init__(self): self.events=[]
    async def append(self,e): self.events.append(deepcopy(e))
    async def list_for_run(self,run_id): return [deepcopy(x) for x in self.events if x.run_id==run_id]

class LoggingNotificationPort:
    def __init__(self): self.notifications=[]
    async def approval_requested(self,approval,run): self.notifications.append({"approval_id":approval.approval_id,"run_id":run.run_id})
