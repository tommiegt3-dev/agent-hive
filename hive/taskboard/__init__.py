"""Task board: tasks, time-limited leases, heartbeats and failure handling.

Planned responsibilities:
- claim with lease + monotonically increasing fencing token
- heartbeat renewal; lease expiry returns task to the board (attempt += 1)
- duplicate check on task creation (similarity search vs open/finished tasks)
- per-agent / per-tool circuit breakers (closed -> open -> half-open)
- dead-letter queue with reason categories and attempt history
"""
