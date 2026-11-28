"""Hot path: interface for latency-sensitive real-time pipelines that bypass the broker.

No LLM agents in the loop. Only frozen, operator-approved artifacts promoted from
verified findings run here. Local risk limits and kill switch. The broker receives an
asynchronous audit copy of all events, never in-line.
"""
