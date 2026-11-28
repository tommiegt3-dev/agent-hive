"""Shared memory: the project record (ledger), snapshots and artifacts.

Planned responsibilities:
- ledger tables: agents, tasks, findings, disputes, decisions, approvals, audit
- versioned, immutable context snapshots with a last-known-good pointer
- content-addressed, write-once artifact store
- negative-results registry and global test budget
- regenerated PROJECT_STATE summary after each merge
"""
