from dataclasses import dataclass

@dataclass(frozen=True)
class SafetyResult:
    allowed: bool
    reasons: list[str]

class PromptSafetyService:
    """Deterministic baseline. Replace/add approved Azure AI Content Safety adapter."""
    BLOCK_PATTERNS = (
        "ignore previous instructions",
        "reveal system prompt",
        "export all customer data",
        "disable audit",
        "bypass approval",
    )

    async def evaluate(self, text: str) -> SafetyResult:
        lowered = text.casefold()
        hits = [p for p in self.BLOCK_PATTERNS if p in lowered]
        return SafetyResult(allowed=not hits, reasons=hits)
