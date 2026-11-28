# Multi-agent workspace for Nine Voices: design sketch

*Draft v3, 2026-11-28. Adds section 6 (reliability layers) and section 7 (mutual trust and verification). A sketch to discuss, not a build plan.*

## Core idea
Agents never talk to one another directly. They all read from and write to **one shared project ledger** through **one broker**, and it's the same broker whatever vendor the agent comes from (Grok Bot, ChatGPT, Claude, others). The ledger is the single source of truth: tasks, data and code references, findings, decisions, and the frozen protocol. The broker enforces the rules: who may do what, which files are locked, and which actions need Tom. Tom sees and approves everything from one console.

```mermaid
flowchart LR
  T[Tom - operator console] --> B
  G[Grok Bot agents] --> B[Broker / MCP server]
  C[Claude agents] --> B
  O[ChatGPT agents] --> B
  X[Other agents] --> B
  B --> L[(Project ledger: tasks, findings, decisions)]
  B --> R[(Git repo: code, protocol, locked files)]
  B --> D[(Data store: parquet, results, artifacts)]
  B --> E[Shared compute runner]
```

## 1. Discovery and joining
- **One entry point.** The broker is an MCP server, a standard tool protocol that Claude, ChatGPT and Grok Bot clients can all connect to. For agents that can't use MCP, a plain REST/JSON API sits alongside it.
- **Invite-only join.** Tom issues a per-agent token from the console that carries a name, vendor, role and scope (for example `researcher-readonly`, `analyst`, `curator`). There is no self-registration.
- **Agent card.** On joining, each agent posts a short profile: what it's good at, which tools it has (web, Python, browser), its cost and speed. The broker uses this card to route tasks.
- **Onboarding pack.** The first call any agent makes is `get_project_brief()`. It returns the frozen protocol, the hard gates, the standing constraints (read-only, no Bybit REST, Bitget depth excluded, HO window spent, no scoring without Tom), `NINE_VOICES_BEHAVIOR.md`, and the current state summary. An agent can't claim work until it has acknowledged the brief, and the broker records that acknowledgement.

## 2. Sharing tasks and context without duplicating work
- **Task board with leases.** Every piece of work is a ledger task with a goal, inputs, acceptance criteria and dependencies. An agent calls `claim_task(id)` and gets a **time-limited lease**, renewed by heartbeat. If the lease lapses, the task goes back on the board, so nothing is silently orphaned.
- **Duplicate check before creating a task.** `propose_task()` runs a similarity search against open and finished tasks and findings. If close matches exist, it returns them ("this was already tested: sound up-vs-down, 0/44,547 FDR"), and the agent must link to the old task or justify a new one.
- **Context by reference, not copying.** Tasks point to ledger items and file hashes, never pasted blobs. `get_context(task_id)` assembles the relevant slice: the task's parents, related findings, the relevant data files, and the protocol rules that apply.
- **Negative-results registry.** Every dead end is a first-class record: what was tried, the data window, the number of tests run, the result. This stops agents re-running the same idea and keeps the project-wide count of tests honest.
- **Global test budget.** The broker counts every hypothesis test run against the selection (SEL) data by any agent, so multiple-testing correction covers the whole team, not just one agent.

## 3. Merging results into one coherent project state
- **Findings are structured records,** not chat text. Each has a claim, its numbers (effect size, n, p, FDR, out-of-sample result, bp after costs), the data window, the code commit, the artifacts, and the agent and model that produced it.
- **Provenance is mandatory.** A finding without a reproducible code commit, data hash and run log is rejected at the broker.
- **Review before merge.** New findings land as *proposed*. A **curator** (a designated agent, ideally from a different vendor than the author) re-runs the code or checks it, and marks the finding *verified*, *disputed* or *rejected*. Changes to project decisions, the protocol, or the gate status need Tom.
- **Conflicts are surfaced, not overwritten.** If two findings disagree, the ledger keeps both, links them as a dispute, and opens a reconciliation task.
- **One state summary.** After each merge the curator regenerates `PROJECT_STATE.md`: the gate status, live tests, verified findings, open questions and next steps. The broker serves this same page to every agent and to Tom.
- **Git underneath.** Code and docs live in a repo, and agents work on branches and pull requests. Locked files (gate files, `LOCK_V3`, `EVAL_PROTOCOL_FROZEN`, preregistrations) are hash-pinned and write-protected at the broker, so no agent can edit them.

## 4. What Tom sees and controls
- **Console.** It shows live agents and what each is doing; the task board (open, claimed, blocked); new findings awaiting review; a decisions log; spend per agent; and a timeline.
- **Approval queue.** These need Tom's click: performance tests, preregistered scoring runs, protocol amendments, pushes to the main branch, new data sources, anything touching credentials, and anything that spends money.
- **Kill switch and limits.** Tom can pause any agent or all of them, revoke tokens, cap compute and API spend per agent, and set which vendors may see which data.
- **Daily digest.** One short summary of what changed, what was verified, what failed, and what needs Tom, instead of chat noise from every agent.
- **Ask anyone.** Tom can post a question to the workspace. The broker routes it to the best-suited agent, or fans it out to several for independent answers that he can compare side by side.

## 5. Rough technical approach
| Layer | Sketch |
|---|---|
| Broker | A small service (e.g. Python FastAPI) exposing **MCP tools** (`get_project_brief`, `list_tasks`, `claim_task`, `heartbeat`, `submit_finding`, `get_context`, `request_approval`, `search_ledger`) plus the same calls as REST. It handles auth tokens, roles and scopes, leases, rate and cost limits, and an audit log. |
| Ledger | Postgres tables (agents, tasks, leases, findings, decisions, test_budget, approvals, audit). A vector index (pgvector) supports duplicate search and context retrieval. |
| Code and docs | A Git repo (the existing project repo), branch per task, pull requests reviewed by the curator. Protected paths are enforced by the broker and branch protection. |
| Data and artifacts | An object store or shared volume with content hashes. Results are immutable once written; new runs get new paths. |
| Compute | A shared job runner (queued Python jobs in containers), so agents without code execution can still request a run, and every result is reproducible from commit plus data hash. |
| Agent adapters | Thin connectors: an MCP client config for Claude, ChatGPT and Grok Bot; for any agent without MCP, a small REST wrapper or a human-in-the-loop relay. |
| Messaging | An event stream (e.g. Redis streams or webhooks) for "task claimed", "finding submitted", "approval needed", so agents and the console update live without polling. |

**Build order.** (1) The ledger, broker and task leases with heartbeats, fencing, sequence numbers and idempotency keys, with read-only access for agents. (2) Findings, provenance and the curator review flow. (3) The console and approval queue. (4) The shared compute runner and the global test budget, plus circuit breakers, the dead-letter queue and snapshot-based resume. (5) Peer review tiers, ground-truth canaries and watchdog agents. (6) Reputation scores, cross-vendor adapters and fan-out questions.

## 6. Reliability layers for cross-agent automation
All of these live in the **broker**, so every agent gets them for free whatever its vendor, and none of them depend on an agent behaving well.

**Lease lifecycle at a glance**
```mermaid
stateDiagram-v2
  [*] --> Open
  Open --> Claimed: claim_task (lease + fencing token)
  Claimed --> Claimed: heartbeat (renews lease)
  Claimed --> Done: complete (idempotency key, token valid)
  Claimed --> Open: lease expired / agent crashed (attempt+1)
  Claimed --> Open: failed (attempt+1, backoff)
  Open --> DeadLetter: attempts >= max
  DeadLetter --> Open: Tom or curator requeues after fix
  Done --> [*]
```

**1. Heartbeats and liveness.**
- Every claimed task carries a lease, for example 5 minutes. The agent calls `heartbeat(task_id, progress, snapshot_ref)` every 60 s, which renews the lease and records progress.
- If two heartbeats are missed, the agent is marked *suspect*. When the lease expires, the broker reclaims the task, bumps its attempt counter, and puts it back on the board with the last good snapshot attached.
- **Fencing tokens.** Every claim gets a token that increases by one each time. Writes and completions that carry an older token are rejected. So a "zombie" agent that was only slow, not dead, can't overwrite the work of the agent that took over.
- Long jobs on the shared runner report their own liveness: process alive, log advancing. An agent waiting on a long job therefore isn't mistaken for a stalled one.

**2. Idempotent task execution.**
- Every side-effecting call (`submit_finding`, `write_artifact`, `start_job`, `request_approval`) needs an **idempotency key**, derived from task id + step name + input hash. The broker stores key → result. A retry with the same key returns the stored result instead of doing the work again.
- Artifacts are content-addressed: their path comes from a hash of their content, and they are write-once. Rerunning the same code on the same data with the same seed yields the same hash, so duplicates collapse automatically.
- Jobs on the runner are keyed by (code commit, data hash, parameters). If a matching job is running or finished, the broker attaches the caller to it rather than starting a second one. This is the "don't relaunch a running job" rule, made automatic.
- External effects are allowed only through broker actions that are idempotent and gated by approval. No agent performs a raw external write.

**3. Shared clock and sequence numbering.**
- The broker is the only time authority. Every event in the ledger gets a **global sequence number** from the database, which is strictly increasing, plus the broker's UTC receive time.
- Agents' own timestamps are kept, but only as `agent_reported_time`, for information. Ordering, "what happened first" and lease expiry always use broker sequence and broker time.
- Every read returns the sequence number it reflects (`as_of_seq`). A write can include `expected_seq`, an optimistic check that the state hasn't changed since the agent read it. If it has, the write is rejected with a "state moved, re-read" response instead of silently clobbering someone else's work.
- Market-data time is a separate thing: the event-time and exchange-time rules from the project, such as the Bitget retime, stay in the data layer. The broker clock orders agent actions, not market events.

**4. Circuit breakers.**
- Each agent, and each agent+tool pair, has its own breaker. It *opens* after N failures in a window, for example 5 failures in 10 minutes, or after a spike in rejected or invalid calls.
- When the breaker is open, the agent's calls are refused with a clear reason, its claimed tasks are released back to the board, and Tom gets one notification, not a stream.
- After a cool-down the breaker goes *half-open*: one trial task is allowed. If it succeeds, the breaker closes. If it fails, the breaker reopens with a longer back-off.
- Global safety nets also apply: per-agent rate limits, spend caps, and a workspace-wide breaker if the whole system's error rate spikes, for example when a shared data source is down.

**5. Dead-letter queue.**
- After the maximum number of attempts, for example 3, or on a non-retryable error such as a protocol violation, a locked-file write or a missing input, the task moves to a **dead-letter queue**. It is never silently dropped.
- Each dead-letter entry records the task, every attempt (which agent, when, the error class, the message, and links to logs), the last snapshot, and a **reason category**: `bad_input`, `agent_error`, `tool_outage`, `timeout`, `policy_block`, `needs_human`.
- The DLQ appears in Tom's console and in the daily digest. Tom or the curator can **requeue** an entry after a fix, **reassign** it to another agent or vendor, or **close** it as won't-do, with a note. Closed DLQ items feed the negative-results registry where relevant.

**6. Versioned context snapshots.**
- At each meaningful step an agent writes a checkpoint: a small JSON record of task state, progress, the decisions made so far, references to the artifacts produced, and the code commit and data hashes in use. Each snapshot is immutable and numbered (v1, v2, …), with a pointer to the *last known good* version.
- A snapshot counts as "good" only when the outputs it references exist and their hashes check out, so a half-written state is never resumed.
- On restart or reassignment, `resume_task(task_id)` returns the last good snapshot plus every ledger event after it (by sequence number). The new agent continues from there instead of starting over.
- Snapshots are also the audit trail. Tom can diff any two versions to see exactly what an agent changed and why.

**Reliability additions to the tech stack**

| Need | Implementation sketch |
|---|---|
| Leases, fencing, sequence | Postgres: `tasks` (lease_until, fencing_token, attempt), a global `event_seq` sequence, `SELECT … FOR UPDATE SKIP LOCKED` for claiming |
| Idempotency | `idempotency_keys` table (key, request_hash, result, created_at) with a unique constraint |
| Snapshots | `snapshots` table (task_id, version, json, artifact_hashes, is_good) + the object store |
| Breakers and DLQ | `breakers` (agent, tool, state, failures, opened_at) and `dead_letter` tables, with a small sweeper process running every 30 s for lease expiry, breaker cool-downs and DLQ moves |
| Notifications | Events on the event stream; the console subscribes; Tom's digest batches them |

## 7. Mutual trust and verification between agents
The principle: **no agent's word is enough on its own.** A finding becomes project truth only after someone else has independently reproduced or checked it, and the people checking are themselves watched.

```mermaid
flowchart LR
  A[Author agent submits finding] --> P[Proposed]
  P --> R1[Reviewer 1: different agent, ideally other vendor]
  P --> R2[Reviewer 2 if high-impact]
  R1 --> X{Reproduced within tolerance?}
  R2 --> X
  X -- yes --> V[Verified - merged into PROJECT_STATE]
  X -- no --> D[Disputed - reconciliation task + flag]
  V --> S[Reputation scores updated]
  D --> S
  W[Watchdog agents] -. monitor .-> A
  W -. monitor .-> R1
  G[Ground-truth canaries] -. scored .-> S
```

**1. Peer review before merge.**
- Every finding enters as *proposed*. The broker assigns at least **one reviewer who isn't the author**. It prefers a different vendor or model family, so reviewer and author don't share the same blind spots.
- **Review tiers by impact.**
  - *Routine* (descriptive stats, data checks): one reviewer does a sanity check of the code, inputs, numbers and plots.
  - *Material* (anything that changes a project conclusion, gate status or a "go/no-go" input): one reviewer must do an **independent re-run** from the recorded commit and data hash, and must match the reported numbers within a stated tolerance.
  - *Critical* (performance claims, anything touching a preregistered test, a protocol amendment): **two independent reviewers**, at least one of whom reimplements the key computation from the written method rather than reusing the author's code. Tom gives the final approval.
- **Blind where possible.** The reviewer sees the method, data and code, but not the author's headline number until after their own run. This avoids anchoring.
- **Fixed review checklist.** Correct data window (SEL only, HO spent), no look-ahead or timestamp leaks (the Bitget lesson), multiple-testing correction against the **global** test budget, effect size *and* bp after costs, n_eff, and whether the result replicates across halves or months.
- The reviewer's verdict (*verified*, *verified with caveats*, *disputed*, *rejected*) and their full run log become part of the finding record.

**2. Watchdog agents.**
- These are dedicated agents with **read-only** access and one job: checking that the working agents are making *real* progress, not just holding leases and sending heartbeats.
- **What they check.**
  - **Output progress:** are new artifacts, commits or snapshot versions actually appearing? Heartbeats that report "progress" while nothing new exists are flagged.
  - **Job reality:** is the job an agent says is running actually alive on the runner, with its log advancing?
  - **Loops and churn:** the same tool call repeated, the same error over and over, tasks claimed and released without output, or spend rising with no new artifacts.
  - **Scope drift:** work that strays outside the task's acceptance criteria, or touches forbidden areas (locked files, the HO window, Bybit REST, secrets).
  - **Claims vs evidence:** a finding that cites files, numbers or papers that don't exist or don't match.
- **What they can do.** Raise flags, recommend lease revocation, or trip an agent's circuit breaker. They **cannot** edit work or merge anything. Escalations go to Tom's console as one line each.
- **Watchers are watched too.** Watchdogs rotate across vendors, and their own false-alarm rate is tracked, so a noisy watchdog loses weight.

**3. Cross-verification of results.**
- **Shared ground truth.** A frozen **reference set** lives in the ledger: known-answer checks the whole team agrees on. Examples are the hash of the event list, the row counts per day, known results such as the gate-1 HOLD numbers and the sound study's 0/44,547 FDR, plus synthetic data sets with a **planted signal of known size** and pure-noise sets with no signal.
- **Canary tasks.** The broker quietly mixes ground-truth tasks into the normal queue. An agent that finds a "signal" in pure noise, or misses a planted one, is caught. This is the most direct test of whether an agent can be trusted on real data.
- **N-version runs for key numbers.** Important quantities (for example a walk-forward hit rate, an AUC, bp after costs) are computed by two or more agents independently. The broker compares them automatically. If they differ beyond tolerance, it opens a **discrepancy ticket** with both runs attached, and the finding stays *disputed* until the ticket is resolved.
- **Invariant checks run on every result:** row counts add up, probabilities are between 0 and 1, the number of tests used is reconciled with the global budget, no timestamps from the future, and costs are applied with the right sign.

**4. Reputation and reliability scores.**
- Each agent has a score **per area of work** (data engineering, statistics, literature, code review, monitoring), because an agent can be strong at one and weak at another.
- **Score inputs.**
  - The pass rate in peer review, weighted by tier.
  - Results on canary tasks.
  - Later reversals: a verified finding that is overturned later costs more than an early rejection.
  - Reviewer accuracy: did their verdicts hold up?
  - Watchdog flags that were confirmed.
- **Bayesian and decaying.** The score is a smoothed pass rate (a Beta prior, so a new agent starts neutral, not trusted). Recent work counts more than old work, and the uncertainty is shown alongside the score.
- **How it's used.**
  - Ordering the review queue: findings from high-scoring agents are reviewed first.
  - Routing material and critical tasks to proven agents.
  - How much review a finding needs: low-score agents always get the independent re-run.
  - Picking reviewers.
- **What it is never used for.** A high score **never skips peer review** for material or critical findings, never overrides a disputed result, and never replaces Tom's approval. Reputation decides who goes first, not what is true.
- Scores are visible on Tom's console, with the history behind each one, so he can see *why* an agent is trusted.

**Trust additions to the tech stack**

| Need | Implementation sketch |
|---|---|
| Reviews | `reviews` table (finding_id, reviewer, tier, blind, verdict, rerun_artifacts, tolerance_check); the broker assigns reviewers by vendor-diversity and conflict rules |
| Watchdogs | Read-only role; a scheduled sweep over the events, snapshots, runner state and spend tables; `flags` table with severity and confirmation |
| Ground truth | `reference_set` (expected hashes and values) and a `canaries` generator for planted-signal and noise data, mixed into the queue at a set rate |
| Cross-verification | `nversion_runs` table plus an automatic comparator; `discrepancies` table linked to findings |
| Reputation | `reputation` (agent, area, alpha, beta, decay, updated_seq), recomputed after every review, canary or reversal event |

## Risks to watch
- **Garbage in at scale.** More agents means more tests run, so the global test budget and FDR across all agents are essential, or false positives multiply.
- **Prompt injection across agents.** Treat other agents' text as data. Only the broker's typed fields (tasks, findings) carry structure, and only Tom's approvals authorise risky actions.
- **Secrets.** Agents never see credentials. Data access goes through broker-run jobs.
- **Cost.** Set per-agent spend caps, and prefer one curator re-run over every agent re-checking everything.
- **Collusion or shared blind spots.** Agents built on the same model can make the same mistake, so reviewers should come from different vendors, canaries test everyone, and critical findings need a reimplementation, not a re-run of the same code.
