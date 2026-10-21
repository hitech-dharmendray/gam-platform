# Governable Multi-Agent Platform - Python Reference Implementation

This repository implements the core control flow defined in the requirements document:

1. Authenticate and correlate a user request.
2. Screen the request before tool selection.
3. Resolve only registered tools.
4. Validate the MCP-style tool contract.
5. Authorize the workload and represented user.
6. Evaluate policy and risk.
7. Execute low-risk reads immediately.
8. Persist and suspend approval-required writes.
9. Revalidate and resume an approved request.
10. Execute writes idempotently and emit audit events.

The code is intentionally adapter-driven. Local in-memory adapters make the control logic testable. Azure adapters are represented by interfaces and deployment configuration so product teams can connect approved Azure AI Foundry, Cosmos DB, Service Bus, Key Vault, Azure Monitor, and accredited MCP gateway implementations.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn governable_agents.main:app --reload
pytest
```

## Primary endpoints

- `GET /health/live`
- `GET /health/ready`
- `POST /v1/runs`
- `GET /v1/runs/{run_id}`
- `POST /v1/approvals/{approval_id}/decision`
- `GET /v1/audit/{run_id}`

See `docs/IMPLEMENTATION_GUIDE.md`, `docs/API_EXAMPLES.md`, and the companion Word document.
