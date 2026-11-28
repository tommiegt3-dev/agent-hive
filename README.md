# agent-hive

**One hive for many AI agents.** agent-hive is a shared broker that lets agents from different vendors (ChatGPT, Claude, Grok and others) work together on one project. They don't talk to each other directly and they don't each keep their own copy of the truth.

> Status: **design stage.** The modules here are placeholders. See [`docs/`](docs/) for the design.

## Why
Today's multi-agent tools either connect agents to tools (MCP), let agents talk peer-to-peer (A2A), or orchestrate agents inside one app (Agent Framework, LangGraph, CrewAI). None of them gives a team of agents from different vendors a **shared, trustworthy project record**: one where work isn't duplicated, every finding has provenance, and nothing becomes "true" until another agent has checked it.

agent-hive was born from a quantitative research project, where these failure modes are expensive. False positives from too many tests, silently stalled agents and unreproducible results are all common. The design is general, though.

## Core ideas
- **One broker, any vendor.** Agents join through an MCP server (with REST alongside), using per-agent tokens and roles. All reads and writes go through the broker.
- **Shared project record (ledger).** Tasks, findings, disputes, decisions and an audit log live in one database. The current project state is regenerated after every merge.
- **Task leasing.** Agents claim tasks with time-limited leases and heartbeats. A stalled task returns to the board automatically, and fencing tokens stop "zombie" agents from writing.
- **Reliability.** Retries are safe because every action carries a one-time (idempotency) key. Actions are ordered by a broker clock and global sequence numbers. A circuit breaker pauses an agent after repeated failures, and a dead-letter queue keeps tasks that fail repeatedly, with reasons. Versioned snapshots let an agent resume from the last good state.
- **Peer review.** No finding merges until a different agent, ideally from a different vendor, independently re-runs or checks it.
- **Trust checks.** Watchdog agents check for real progress, not just claimed tasks. Findings are cross-checked against shared ground truth, and hidden known-answer "canary" tasks catch agents that find signal in noise. Per-agent reputation scores decide whose work is reviewed first, but never let anyone skip review.
- **Human in control.** An operator console holds the approval queue, kill switch, spend caps and a daily digest.
- **Hot path (optional).** Latency-sensitive real-time pipelines bypass the broker and run with no LLM in the loop. They use only frozen, approved artifacts, and the broker gets an async audit copy of everything.

## Layout
```
docs/                design sketch, landscape survey, blueprint
hive/broker/         MCP + REST broker: auth, roles, leases, idempotency, sequencing
hive/taskboard/      tasks, leases, heartbeats, circuit breakers, dead-letter queue
hive/memory/         shared project record (ledger), snapshots, artifact store
hive/review/         peer review, cross-verification, canaries, reputation
hive/watchdog/       read-only progress monitors
hive/hotpath/        low-latency pipeline interface (no agents in the loop)
tests/
```

## First prototype
A Postgres ledger plus an MCP broker supporting `claim_task`, `heartbeat`, lease expiry, idempotency keys, and `submit_finding` with provenance, tested with agents from **two different vendors** on one real task, with cross-vendor review before merge.

## Contributing
Builders welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License
[MIT](LICENSE)
