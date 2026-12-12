# Case Study — Najm Cold Chain Operations Copilot

*Independent FDE portfolio project · Saudi cold-chain simulation · 2026*

## The engagement in one paragraph

A Saudi refrigerated-logistics operator ("Najm Cold Chain Logistics") runs its fleet
on a legacy SQL Server that has no safe surface for AI. I built an agentic operations
copilot that answers dispatcher questions by grounding every answer in live telemetry
and the governing SOP — without a rewrite of the legacy system, and without weakening
its access control. The deliverable runs end-to-end: a Dockerised MSSQL database, a
secured read-only view, a Qdrant SOP vector store, a LangGraph agent with three live
tools, a Streamlit console, an audit trail, and a GitHub Actions deploy pipeline.

## Discovery — what actually mattered

Talking to the "operations team" (modelled from real cold-chain practice) made three
constraints clear:

1. **The legacy system is untouchable.** No schema change, no new service on the
   critical path. Integration must be additive.
2. **Food safety is non-negotiable.** Answers must cite the SOP; a plausible-sounding
   hallucinated threshold is worse than no answer.
3. **There is already an escalation culture.** The tool has to respect Tier 1 vs
   Tier 2, not flatten it.

## What I built

- **Legacy ingest** into a deliberately messy 2000s schema (`TBL_SC_FLEET_HIST_RAW`,
  32,065 rows, cryptic column names) to prove the integration story end-to-end.
- **A security layer**: `FDE_VIEWS.VW_ACTIVE_FLEET` (friendly column names) plus a
  read-only login `USR_FDE_RO` granted `SELECT` on the view only — the raw table is
  denied.
- **A retrieval layer**: the SOP chunked and embedded into **Qdrant**; the agent
  quotes the exact clause it used.
- **The copilot**: a **LangGraph** state machine with three tools — SQL telemetry,
  a live weather API, and SOP vector search — running on a free, OpenAI-compatible
  **DeepSeek V4.1 Flash** endpoint (TokenHarbor).
- **A console**: a Streamlit dispatch chat and an admin audit-log viewer.
- **A deploy pipeline**: manual GitHub Actions → EC2, with a systemd-managed app.

## Results (synthetic data)

- **32,065 shipments** loaded and exposed through a secured, read-only view.
- **Three live tools** composed per question; the agent chooses and chains them.
- **Grounded answers**: an LA→Saudi rebranded telemetry query correctly identified a
  fleet running **~9–10 °C below** the fresh-perishable band (a freeze risk, not a
  heat breach) and escalated shipments meeting the High-Risk + delay>0.65 rule.
- **Policy honesty**: when asked about a Tier 1 threshold that the SOP does not
  define, the agent said so instead of inventing one.
- **Auditability**: every tool call and final answer is written to
  `FDE_VIEWS.AgentAuditLog` and visible in the console.

## Engineering decisions that mattered

- **The view is the contract.** It gave the agent a stable, safe interface while the
  legacy schema stayed frozen.
- **Least privilege is a feature, not a footnote.** Verifying that the agent *cannot*
  read the raw table is part of the demo.
- **Grounded, cited answers beat fluent ones.** Retrieval + a strict system prompt
  keep the model inside the SOP.
- **Portability cheaply earned.** Auto-detecting the embedding dimension let the same
  code run a 1024-d model in development and a 384-d model on a 4 GB cloud host.

## What I would do with more time

- Real authentication on the console; per-dispatcher roles.
- Streaming token output and a map view of the corridors.
- An evaluation harness for answer faithfulness against the SOP (the Tawseem project
  has one; this project would benefit from the same rigour).