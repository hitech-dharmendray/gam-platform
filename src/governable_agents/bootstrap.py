from dataclasses import dataclass
from governable_agents.core.config import get_settings
from governable_agents.adapters.memory import InMemoryRunRepository,InMemoryApprovalRepository,InMemoryAuditSink,LoggingNotificationPort
from governable_agents.adapters.tools import AccountHistoryTool,CreditAdjustmentTool
from governable_agents.services.policy import PolicyService
from governable_agents.services.safety import PromptSafetyService
from governable_agents.services.registry import ToolRegistry
from governable_agents.services.orchestrator import GovernedOrchestrator

@dataclass
class Container:
    runs: InMemoryRunRepository
    approvals: InMemoryApprovalRepository
    audit: InMemoryAuditSink
    notifications: LoggingNotificationPort
    orchestrator: GovernedOrchestrator

def build_container()->Container:
    settings=get_settings(); runs=InMemoryRunRepository(); approvals=InMemoryApprovalRepository(); audit=InMemoryAuditSink(); notifications=LoggingNotificationPort()
    registry=ToolRegistry([AccountHistoryTool(),CreditAdjustmentTool()])
    orchestrator=GovernedOrchestrator(runs,approvals,audit,notifications,registry,PolicyService(settings),PromptSafetyService())
    return Container(runs,approvals,audit,notifications,orchestrator)
