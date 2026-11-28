# Multi-agent tools survey

*Surveyed 2026-11-28 from live official docs and announcements. Written against the Nine Voices workspace sketch in `MULTI_AGENT_WORKSPACE_SKETCH.md`: a single broker that every vendor’s agent talks to, a shared ledger of tasks and findings, leases so work is not duplicated, mandatory provenance, curator review, operator approval, and a global test budget.*

Nothing on the market is that ledger. What exists are protocols to connect agents to tools or to each other, frameworks that orchestrate agents inside one process, memory products that store conversational facts, and commercial hubs that put agents in chat or in a vendor’s enterprise suite. Gaps below are judged only against our research needs: reproducibility and provenance, preventing duplicate work, merging findings, operator approval, cross-vendor support, and multiple-testing discipline.

## A. Protocols

**1. Model Context Protocol (MCP).** The open standard for connecting one agent to tools, data and skills. Created by Anthropic, now hosted by the [Agentic AI Foundation](https://aaif.io/projects) under the Linux Foundation. The current spec is [`2026-07-28`](https://blog.modelcontextprotocol.io/posts/2026-07-28/), which makes the core request/response and easier to load-balance. Official docs list [Claude and ChatGPT](https://modelcontextprotocol.io/docs/2026-07-28/getting-started/intro) as example clients; [xAI’s API also supports remote MCP tools](https://docs.x.ai/developers/tools/remote-mcp) (Streamable HTTP and SSE). *Does well:* this is the natural join path in our sketch — one MCP server can be the broker that Claude, ChatGPT and Grok attach to. *Gap:* MCP does not define a project ledger, task leases, finding records, curator review, approvals or a test budget. Those remain application logic behind the tools.

**2. Agent2Agent (A2A).** The open standard for agents to discover one another (via a signed Agent Card), delegate tasks and exchange results across frameworks and vendors. Google launched it in April 2025; [v1.0 shipped in March 2026](https://aaif.io/blog/a2a-joins-aaif); it is now an [AAIF hosted project](https://aaif.io/projects), with [150+ supporting organizations](https://a2a-protocol.org/latest/partners/) and native hosting in [Google Cloud, Azure AI Foundry / Copilot Studio, and AWS Bedrock AgentCore](https://www.linuxfoundation.org/press/a2a-protocol-surpasses-150-organizations-lands-in-major-cloud-platforms-and-sees-enterprise-production-use-in-first-year). Official guidance treats [MCP and A2A as complementary](https://a2a-protocol.org/latest/topics/a2a-and-mcp/): MCP is agent-to-tool, A2A is agent-to-agent. *Does well:* real cross-vendor handoff without a custom integration per pairing; identity on the card; task state machine. *Gap:* A2A is peer-to-peer, which is the opposite of “agents never talk directly.” It has no structured findings schema, no provenance gate (commit + data hash + run log), no FDR or global test budget, and no operator approval queue. Useful as an *adapter* for A2A-only agents, not as the source of truth.

**3. IBM Agent Communication Protocol (ACP).** IBM Research’s REST protocol for agent messaging, launched March 2025 for BeeAI. It is **not** an independent standard anymore: [ACP merged into A2A in August 2025](https://lfaidata.foundation/communityblog/2025/08/29/acp-joins-forces-with-a2a-under-the-linux-foundations-lf-ai-data/), development was wound down, and [IBM’s own project page](https://research.ibm.com/projects/agent-communication-protocol) now points people to A2A. BeeAI talks A2A via `A2AServer` / `A2AAgent`. *Do not start new work on ACP.* A2A 1.0 kept a REST/HTTP+JSON binding, so the REST style ACP championed still exists inside A2A.

**4. AGNTCY.** An [open-source “Internet of Agents” stack](https://agntcy.org/) (Cisco-origin, Linux Foundation) for [directory/discovery, identity, OASF schemas, and SLIM messaging](https://docs.agntcy.org/). SLIM is a [name-routed, optionally MLS-encrypted transport](https://datatracker.ietf.org/doc/html/draft-mpsb-agntcy-slim) that can carry A2A and MCP sessions. *Does well:* discovery, identity and secure transport underneath the protocols we already want. *Gap:* it is infrastructure, not a research workspace. It will not merge findings, count tests, or enforce our hard gates.

## B. Orchestration frameworks

These run *your* agents in one application. They can usually call models from more than one vendor. That is not the same as letting Grok Bot, ChatGPT and Claude — each in its own product — share one project.

**5. Microsoft Agent Framework.** Microsoft’s current SDK ([overview](https://learn.microsoft.com/en-us/agent-framework/overview/)), generally available as of April 2026, and the official successor to AutoGen and Semantic Kernel. It supports agents, a “Harness Agent,” and graph workflows, plus [MCP clients and many model providers](https://learn.microsoft.com/en-us/agent-framework/integrations/) (Foundry, Azure OpenAI, OpenAI, Anthropic, Bedrock, Gemini, Ollama, Mistral). Microsoft documents interoperability via MCP and A2A. *Does well:* multi-provider models, typed workflows, middleware, telemetry, and human-in-the-loop checkpoints. *Gap:* this is one app you write, not a shared workspace that independent vendor agents join. No research ledger, no global test budget, no curator-of-a-different-vendor rule. **Do not start new work on AutoGen:** the [repository is archived](https://github.com/microsoft/autogen), Microsoft provides no further fixes, and it [points new users to Agent Framework](https://learn.microsoft.com/en-us/agent-framework/migration-guide/from-autogen/).

**6. LangGraph and LangSmith Agent Server.** LangGraph is a durable graph runtime (checkpoints, interrupts, long-running jobs). LangSmith’s Agent Server can [expose an A2A v1.0 JSON-RPC endpoint](https://docs.langchain.com/langsmith/server-a2a) per assistant and keep traces on one thread when `contextId` is reused. Graphs can call many model providers through LangChain integrations. *Does well:* the closest off-the-shelf substrate for *reproducible runs* — durable state, traces, a place to host a job and hand it to another agent over A2A. *Gap:* traces are not findings. There is no lease-based task board, no mandatory data-hash provenance, no FDR accounting, and no operator approval console for our hard gates.

**7. CrewAI.** A role-based multi-agent framework with Flows. Official docs show [per-agent `provider/model-id` configuration across vendors](https://docs.crewai.com/en/concepts/llms), first-class [A2A client and server agents](https://docs.crewai.com/en/learn/a2a-agent-delegation), and MCP tools. *Does well:* quick role/delegation patterns and mixed models inside one crew. *Gap:* same class of product as the others — an in-process orchestrator, not a cross-product research ledger. Duplicate-work checks and test-budget discipline would still be ours to build.

**8. OpenAI Agents SDK.** A [code-first loop](https://developers.openai.com/api/docs/guides/agents/sdk) (Python and TypeScript) with tools, handoffs, guardrails and human review. Official Python docs support [non-OpenAI models through a LiteLLM adapter](https://openai.github.io/openai-agents-python/models/). MCP tools are supported. *Does well:* a thin, well-documented way to run tool-using agents, including mixed models if you add LiteLLM. *Gap:* OpenAI is still the default and best-supported path; hosted tools and the managed Agents API are OpenAI-specific. I did not find first-class A2A in the official Python SDK docs. It does not give us a shared ledger or a place for Claude or Grok Bot to join as peers.

**9. CAMEL-AI (and MetaGPT).** [CAMEL](https://docs.camel-ai.org/key_modules/workforce) is an actively maintained research framework (Workforce: decompose, assign, run in parallel). Useful for experiments in multi-agent role play, not as production project infrastructure. [MetaGPT](https://github.com/FoundationAgents/MetaGPT) still exists as a “software company” pipeline, but it is not a current foundation for this project — do not start new work there. *Gap for both:* no cross-product join, no provenance or test-budget features of the kind we need.

## C. Shared memory and knowledge layers

**10. Mem0.** A [persistent memory layer](https://docs.mem0.ai/introduction) (hosted or self-hosted) that stores and retrieves facts across sessions, with many framework integrations and an MCP path. *Does well:* “remember this about the user or project” so agents do not start from a blank chat. *Gap:* memories are unstructured or semi-structured facts, not findings with effect sizes, data hashes and code commits. It will not stop two agents running the same test, and it will not count tests for FDR.

**11. Letta (formerly MemGPT).** Long-lived agents with their own memory filesystem, plus [Git-backed shared memory repositories](https://docs.letta.com/concepts/shared-memory) that several *Letta Cloud* agents can attach to, commit and pull. *Does well:* the closest “shared working folder” among memory products; skills can live in the repo. *Gap:* only Letta-hosted agents attach; it is files in Git, not a typed findings ledger with review states; no leases, approvals or test budget.

**12. Zep.** A [temporal Context Graph](https://help.getzep.com/agent-memory-solution) (and the Graphiti engine) that turns conversations and business data into time-stamped entities and facts, then returns a context block for the next model call. *Does well:* retrieval of what changed over time for a user or a domain graph. *Gap:* agent memory, not a merge-and-review workflow for scientific claims. Zep itself says memory does not authorize actions — approvals stay in the application.

## D. Commercial workspaces and agent hubs

**13. Slack’s agentic Work OS.** Slack positions itself as a [model-agnostic place to run agents in the same channels as people](https://slack.com/blog/news/scalable-agentic-work-os). It has an MCP server (agents can read Slack context) and Slackbot as an MCP client, and the official post describes deploying Claude, ChatGPT, Gemini, Cursor, Devin, Perplexity and Agentforce in one workspace, with human approval in-thread. *Does well:* the closest commercial *front door* for several vendors’ agents plus a human operator, with visible conversation history. *Gap:* the source of truth is chat, not a structured ledger. No provenance gate, no lease/duplicate check, no global test budget, no curator merge flow. Fine as a notification and approval surface; not as the project record.

**14. SandboxAQ Switch.** A [self-hostable room layer](https://www.sandboxaq.com/press/sandboxaq-open-sources-switch-bring-any-ai-agent-into-any-team-chat) ([GitHub](https://github.com/sandbox-quantum/switch)) that puts existing agents (the announcement names Claude Code, Google ADK, LangChain, OpenAI and others) into Slack, Microsoft Teams, Discord and similar, with per-room context, via MCP, APIs and adapters. Licensed Apache 2.0 **plus Commons Clause** (source-available; commercial resale is restricted). *Does well:* the closest self-hosted “bring any agent into the chat we already use.” *Gap:* shared rooms and history, not findings, leases, FDR or hard-gate enforcement.

**15. Microsoft Copilot Studio and Azure AI Foundry.** Copilot Studio can [add an external A2A agent as a connected agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/add-agent-to-agent) from its agent card (no auth, API key, or OAuth 2.0). Foundry’s [A2A tool is generally available for protocol v1.0](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent). Strong Microsoft 365 / Teams / Dataverse governance. *Does well:* enterprise identity, audit, and cross-agent delegation if we already lived in Microsoft’s stack. *Gap:* the workspace is Copilot/Foundry, not our repo and protocol. No research-style provenance or test-budget features. Connecting third-party agents still leaves data-handling and approval policy to us.

**16. Gemini Enterprise (Google).** Google’s current agent platform ([April 2026 announcement](https://cloud.google.com/blog/products/ai-machine-learning/the-new-gemini-enterprise-one-platform-for-agent-development); [docs](https://docs.cloud.google.com/gemini-enterprise-agent-platform)) combines Agent Platform (ADK, Agent Studio, A2A, MCP, Memory Bank, identity and a gateway) with a Gemini Enterprise app (Agent Gallery, Projects, Inbox). Partner agents (the post names Salesforce, ServiceNow, Adobe, Workday and others) can be requested through a governed gallery. *Does well:* Google-stack orchestration, grounding, and IT-style governance. *Gap:* Google-centred; “Projects” are team context, not a scientific ledger; no FDR or hard-gate equivalents for a trading-signal protocol.

**17. Salesforce Agentforce.** [Multi-agent orchestration](https://www.salesforce.com/agentforce/multi-agent-orchestration/) is generally available: a primary agent routes to specialist agents via the Atlas engine, with observability, and official A2A support for third-party agents. *Does well:* CRM-grounded specialist routing and a single customer-facing conversation. *Gap:* built for sales/service records, not for reproducible quant research. We would still have to build the ledger and the gates.

**18. Cursor Projects and Devin.** [Cursor Projects (multiplayer, Nov 2026)](https://cursor.com/blog/projects-multiplayer) gives a team plus Cursor agents a shared context, task board and agent-to-agent coordination inside Cursor. [Devin can manage a team of Devins](https://cognition.com/blog/devin-can-now-manage-devins), each in its own VM, with a coordinator compiling results. *Does well:* software-engineering fleets with shared tasks and PRs (Cursor) or parallel isolated workers (Devin). *Gap:* each is a single-vendor coding product. Neither is a place where Grok Bot, ChatGPT and Claude jointly maintain a research ledger. Cursor’s task board is a useful *shape* to copy, not a system we can join from other vendors.

*(AWS [Bedrock AgentCore](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-a2a-protocol-contract.html) is not a workspace; it is a managed runtime that can host MCP or A2A servers. Relevant only if we later need a cloud place to run an adapter.)*

## Closest existing option

The closest existing option is MCP as the join path — Claude, ChatGPT and Grok already speak it — with our broker and ledger still to be built; Slack or Switch is the closest shared-workspace UX, and no product we found provides provenance, leases, curator review, operator approval or a global test budget.

## Recommended practical stack

**Adopt**

- **MCP** as the agent-facing API of the broker, exactly as the sketch has it, with a plain REST/JSON API beside it for anyone who cannot speak MCP. Invite-only tokens stay ours.
- **A2A only as an adapter**, not as the conversation bus. If an enterprise agent can only be reached over A2A, a thin gateway on our side translates A2A tasks into ledger tasks. Agents still do not write findings to each other.
- **Git, branch protection and hash-pinned locked files**, already in the sketch.
- **Optional traces:** LangSmith (or equivalent OpenTelemetry traces) for run logs, not as the system of record.
- **Optional compute:** a small job runner; LangGraph is reasonable later if we want durable, interruptible analysis graphs. Microsoft Agent Framework is a reasonable alternative if we want a typed workflow SDK with many model providers — it would run *behind* the broker, not replace it.
- **Optional front door:** Slack (and/or Switch) for Tom’s digest, alerts and “please approve this” messages. The ledger remains the source of truth.
- **Optional edge:** an MCP gateway (AAIF’s Agent Router / agentgateway, or similar) in front of the broker for auth, routing and rate limits.

**Do not adopt as the workspace**

- Copilot Studio, Agentforce, or Gemini Enterprise as the shared project (wrong domain, vendor gravity).
- AutoGen (archived) or standalone ACP (merged into A2A).
- Mem0, Letta or Zep as the findings store (they can later sit beside the ledger for chat context, not in place of it).
- Cursor Projects or Devin as the multi-vendor research hub.

**Still build ourselves**

The parts that do not exist off the shelf, and that are the actual design of the sketch:

1. The **ledger** (tasks, time-limited leases, findings, disputes, decisions, audit).
2. **Duplicate checks** and a **negative-results registry**.
3. A **provenance gate**: no merge without a code commit, a data hash and a run log.
4. **Curator review** (ideally a different vendor than the author) and conflict handling that keeps both sides of a dispute.
5. Tom’s **approval queue**, kill switch and spend caps — especially for scoring, protocol changes and anything that spends money.
6. A **global test budget** so FDR is counted across every agent, not per chat.
7. Regeneration of a single **project state** page after each merge.

That is a small broker plus a database, not a platform migration. The protocols and commercial hubs get agents into the room; they do not run the research discipline.
