# API Examples

## Read account history

```bash
curl -X POST http://localhost:8000/v1/runs -H 'Content-Type: application/json' -d '{
  "prompt":"Review account A100",
  "requester_id":"csr-1",
  "requester_roles":["customer_service"],
  "tool_request":{"tool_name":"account.history.read","operation":"read","arguments":{"account_id":"A100"}}
}'
```

## Request a high-value credit

```bash
curl -X POST http://localhost:8000/v1/runs -H 'Content-Type: application/json' -d '{
  "prompt":"Issue a $750 service credit",
  "requester_id":"csr-1",
  "requester_roles":["customer_service"],
  "tool_request":{"tool_name":"finance.credit.create","operation":"create","arguments":{"account_id":"A100","amount":750},"idempotency_key":"credit-A100-001"}
}'
```

Use the returned `approval_id` in the approval decision endpoint with a different authorized approver identity.
