"""Watchdog agents: read-only monitors of real progress.

Planned responsibilities:
- detect leases held without new artifacts/commits/snapshots
- verify claimed jobs are actually alive
- detect loops, churn, scope drift and claims without evidence
- raise flags / trip circuit breakers; never edit or merge
"""
