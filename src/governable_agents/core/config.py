from dataclasses import dataclass
from functools import lru_cache
import os

@dataclass(frozen=True)
class Settings:
    app_env: str = "local"
    log_level: str = "INFO"
    approval_threshold: float = 500.0
    max_steps: int = 12
    max_tool_calls: int = 8
    max_run_seconds: int = 300
    otel_service_name: str = "governable-agents"
    applicationinsights_connection_string: str | None = None
    mcp_gateway_base_url: str | None = None
    entra_tenant_id: str | None = None
    entra_audience: str | None = None

@lru_cache
def get_settings() -> Settings:
    return Settings(
        app_env=os.getenv("APP_ENV","local"),
        log_level=os.getenv("LOG_LEVEL","INFO"),
        approval_threshold=float(os.getenv("APPROVAL_THRESHOLD","500")),
        max_steps=int(os.getenv("MAX_STEPS","12")),
        max_tool_calls=int(os.getenv("MAX_TOOL_CALLS","8")),
        max_run_seconds=int(os.getenv("MAX_RUN_SECONDS","300")),
        otel_service_name=os.getenv("OTEL_SERVICE_NAME","governable-agents"),
        applicationinsights_connection_string=os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING") or None,
        mcp_gateway_base_url=os.getenv("MCP_GATEWAY_BASE_URL") or None,
        entra_tenant_id=os.getenv("ENTRA_TENANT_ID") or None,
        entra_audience=os.getenv("ENTRA_AUDIENCE") or None,
    )
