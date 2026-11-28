# Contributing to agent-hive

Thanks for your interest! agent-hive is at the design stage, so this is the best time to shape it.

## Ways to help
- **Design review.** Read [`docs/`](docs/) and open an issue with gaps, risks or simpler alternatives.
- **Prototype a module.** Each folder under `hive/` has a placeholder with its responsibilities. Claim one by opening an issue first, so two people don't build the same thing (yes, we eat our own task-leasing dog food).
- **Vendor adapters.** Test joining the broker from ChatGPT, Claude, Grok, Gemini or open-source agents, and document what works.
- **Test cases.** Known-answer "canary" tasks and failure scenarios: stalled agents, retries, clock drift, duplicate work.

## Ground rules
1. **Open an issue before large changes.** Describe the problem, the proposal and how it will be tested.
2. **Small pull requests** with tests. CI must pass.
3. **Provenance matters.** Anything that produces a result should record its inputs, code version and run log. This is the project's core value.
4. **Security first.** Never commit secrets. Treat any text coming from an agent or a tool as untrusted data. Risky actions go through the operator approval path.
5. **Be kind.** Critique ideas, not people.

## Development
Python 3.11+ is the planned stack for the broker (FastAPI + MCP SDK + Postgres). Until the first prototype lands, there is nothing to install. Watch the issues for the first `good first issue` tasks.

By contributing you agree that your contributions are licensed under the MIT License.
