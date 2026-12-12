# Architecture

## Overview

Najm is an **agentic operations copilot** layered onto a legacy cold-chain data
platform. The legacy system is left untouched; a secured, read-only surface is added;
the agent grounds every answer in that surface plus a vector store of SOPs.

```
┌─────────────────────────────────────────────────────────────────────────┐
│  Legacy MSSQL (Docker, mcr.microsoft.com/mssql/server:2022-latest)        │
│  dbo.TBL_SC_FLEET_HIST_RAW          ← messy 2000s schema, 32,065 rows      │
│  FDE_VIEWS.VW_ACTIVE_FLEET          ← sanitized view (friendly names)      │
│  FDE_VIEWS.AgentAuditLog            ← agent execution audit trail          │
│  USR_FDE_RO                         ← read-only login (SELECT on view)     │
└───────────▲───────────────────────────────────────────┬──────────────────┘
            │ SELECT only                                │ INSERT (audit)
┌───────────┴──────────────────────────┐    ┌────────────▼──────────────────┐
│  LangGraph orchestrator (src/)        │    │  FDE_VIEWS.AgentAuditLog      │
│  StateGraph: reasoner ⇄ tools         │    └───────────────────────────────┘
│  tools:                               │
│   1. query_telemetry_db  → MSSQL view │
│   2. fetch_corridor_conditions → API  │
│   3. search_compliance_sop → Qdrant   │
│  LLM: DeepSeek V4.1 Flash (TokenHarbor)│
└───────────▲──────────────────────────┘
            │
┌───────────┴──────────────┐      ┌────────────────────────────┐
│  Streamlit console (src/ui)│      │  Qdrant (Docker)           │
│  dispatch chat + audit view│      │  SOP chunks (vector search) │
└──────────────────────────┘      └────────────────────────────┘
```

## Components

| Component | File | Responsibility |
|---|---|---|
| Legacy ingest | `scripts/ingest_legacy_data.py` | Load the public synthetic CSV into the messy `TBL_SC_FLEET_HIST_RAW` schema |
| Security setup | `scripts/setup_security_and_view.sql` | Create `FDE_VIEWS`, the sanitized view, the read-only login, and the audit table |
| SOP ingest | `scripts/ingest_sop_qdrant.py` | Chunk + embed the SOP into Qdrant (dimension auto-detected) |
| Agent tools | `src/agent_tool.py` | The three LangChain tools bound to the agent |
| Orchestrator | `src/orchestrator.py` | LangGraph state machine; LLM routing (TokenHarbor / OpenAI / Ollama) |
| Console | `src/ui.py` | Streamlit dispatch chat + audit-log viewer |
| Deploy | `.github/workflows/deploy.yml` | Manual GitHub Actions deploy to the EC2 host |

## Data flow (one question)

1. A dispatcher asks a question in the console.
2. The **reasoner** node decides which tools to call (often several at once).
3. The **tools** node executes them and returns observations.
4. The reasoner synthesises a grounded, cited answer; the loop ends.
5. Every tool call and the final answer are written to `AgentAuditLog` and shown in
   the audit viewer.

## Engineering decisions that mattered

- **Expose a view, not the table.** The agent never touches the legacy schema. A
  view is the cheapest safe integration seam and it *is* the data contract.
- **Least privilege by construction.** The agent connects as `USR_FDE_RO`, which is
  granted `SELECT` on the view only. A direct read of the raw table is denied — a
  property verified in the demo.
- **Split "language" from "decision."** The LLM chooses tools and writes prose; the
  numbers come from the database and the SOP. Keep the deterministic parts
  deterministic.
- **Retrieval over memorisation.** SOP rules live in Qdrant and are quoted back with
  their source, so answers cite policy instead of inventing it.
- **Auto-detected embedding dimension.** The vector pipeline reads the dimension
  straight from the model, so the same code runs with `bge-m3` (1024-d) on a laptop
  and `all-MiniLM-L6-v2` (384-d) on a 4 GB cloud host — no code change.
- **Provider-agnostic LLM.** The reasoner is a plain OpenAI-compatible client; the
  free TokenHarbor DeepSeek endpoint, OpenAI, or a local Ollama fallback all plug in
  through `.env`.