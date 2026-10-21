# Implementation Guide

## Implemented flow

The reference service implements deterministic governance around tool calls. It does not let a model directly commit side effects. An orchestrator validates safety, registry membership, authorization, policy, approval, freshness, segregation of duties, and idempotency before a write is committed.

## Component mapping

- `api/`: HTTP contracts and operational endpoints.
- `services/orchestrator.py`: governed state transitions.
- `services/policy.py`: action classification and approval threshold.
- `services/safety.py`: baseline injection screening and safety adapter seam.
- `services/registry.py`: approved tool resolution.
- `adapters/tools.py`: MCP-style read/write reference tools.
- `adapters/memory.py`: deterministic local repositories for tests.
- `domain/`: contracts and versioned business records.
- `infra/bicep/`: Azure Container Apps reference deployment.

## Production adapter work

Before production, replace reference adapters with approved implementations for:

1. Entra token validation and represented-user authorization.
2. Accredited MCP gateway/client transport.
3. Cosmos DB run, state, approval, and idempotency repositories.
4. Service Bus or Event Grid approval events.
5. Teams or approved portal notification endpoint.
6. Azure AI Content Safety and approved Azure AI Foundry evaluation pipeline.
7. Azure Monitor/OpenTelemetry exporter and immutable evidence archive.
8. Real downstream finance APIs with reconciliation support.

## Troubleshooting

- **403 authorization_denied:** verify requester role, downstream scope, user context, and SoD.
- **409 conflict:** verify idempotency key, approval freshness, and optimistic concurrency version.
- **pending_approval never resumes:** verify approval status, expiry, approver role, and notification/event delivery.
- **tool not registered:** verify exact name/version and environment registry promotion.
- **write executed twice:** stop traffic, inspect idempotency store and downstream transaction reconciliation; writes must not retry without checking final transaction status.
- **missing trace:** verify W3C trace propagation and exporter configuration; high-impact writes should fail closed if mandatory audit evidence cannot be recorded.
