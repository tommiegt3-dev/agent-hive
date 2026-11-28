"""Broker: the single entry point every agent connects through (MCP server + REST).

Planned responsibilities:
- agent registration via operator-issued tokens; roles and scopes
- MCP tools: get_project_brief, list_tasks, claim_task, heartbeat, submit_finding,
  get_context, resume_task, request_approval, search_ledger
- idempotency keys on every side-effecting call
- broker clock + global sequence numbers; optimistic concurrency (expected_seq)
- rate limits, spend caps, audit log
"""
