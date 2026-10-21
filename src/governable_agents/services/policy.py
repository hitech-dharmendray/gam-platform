from governable_agents.core.config import Settings
from governable_agents.domain.models import ActionDisposition, PolicyDecision, ToolRequest, ToolRisk

class PolicyService:
    def __init__(self, settings: Settings):
        self.settings = settings

    async def evaluate(self, request: ToolRequest, *, is_write: bool) -> PolicyDecision:
        amount = float(request.arguments.get("amount", 0) or 0)
        external = bool(request.arguments.get("external_destination", False))
        if request.operation in {"delete_all", "grant_admin", "disable_audit"}:
            return PolicyDecision(disposition=ActionDisposition.PROHIBITED, risk=ToolRisk.CRITICAL, reasons=["Operation is prohibited by policy"])
        if is_write and (amount > self.settings.approval_threshold or external):
            reasons=[]
            if amount > self.settings.approval_threshold:
                reasons.append(f"Amount exceeds configured threshold {self.settings.approval_threshold}")
            if external:
                reasons.append("External destination requires approval")
            return PolicyDecision(disposition=ActionDisposition.APPROVAL_REQUIRED, risk=ToolRisk.HIGH, reasons=reasons)
        if is_write:
            return PolicyDecision(disposition=ActionDisposition.APPROVAL_REQUIRED, risk=ToolRisk.MEDIUM, reasons=["Write operation requires approval in reference policy"])
        return PolicyDecision(disposition=ActionDisposition.AUTO_ALLOWED, risk=ToolRisk.LOW, reasons=["Authorized read-only operation"])
