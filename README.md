# Najm Cold Chain — Agentic Cold-Chain Operations Copilot

*An independent Forward Deployed Engineering portfolio project. **Najm Cold Chain
Logistics** is a fictional Saudi refrigerated-logistics operator; every shipment,
sensor reading and document is **synthetic**. Nothing here is real client work or a
production deployment.*

> **Status — read first**
> - **What it is:** a self-initiated, end-to-end **portfolio / demonstration** project
>   showing how a Forward Deployed Engineer would build an AI operations copilot on
>   top of a messy, legacy cold-chain data platform.
> - **What it is not:** a production system or real client work.
> - **What is genuinely built and runs:** the Dockerised legacy MSSQL database, the
>   secured read-only view, the Qdrant SOP vector store, the LangGraph agent with
>   three live tools, the Streamlit dispatch console, the audit trail, and a GitHub
>   Actions deploy pipeline — all real.

---

## The problem

A Saudi refrigerated-logistics operator runs its fleet on a legacy SQL Server whose
raw table is a 2000s-era schema: cryptic column names, no access control, and no
sane surface for an AI agent to query. Dispatchers must watch temperatures, port
congestion (Jeddah / King Abdullah / Dammam), and SOP rules at the same time — under
time pressure, with money and food safety on the line.

**Najm** is the FDE solution: an agentic copilot that answers operational questions
by grounding every answer in live telemetry and the governing SOP, while the legacy
system stays untouched and read-only.

## Architecture at a glance

```
            ┌──────────────────────────────────────────────────────────┐
            │  Legacy MSSQL  (Docker)  — messy 2000s schema             │
            │  dbo.TBL_SC_FLEET_HIST_RAW                               │
            │     └─ FDE_VIEWS.VW_ACTIVE_FLEET  (sanitized view)        │
            │        granted SELECT to USR_FDE_RO (read-only login)     │
            └───────────────▲───────────────────────────┬─────────────┘
                            │ SELECT (agent)             │ writes audit
   ┌────────────────────────┴───────────┐    ┌──────────▼───────────────────┐
   │ LangGraph agent (src/orchestrator) │    │ FDE_VIEWS.AgentAuditLog       │
   │ tools:                             │    └──────────────────────────────┘
   │  • query_telemetry_db              │
   │  • fetch_corridor_conditions       │◄──── live weather API
   │  • search_compliance_sop           │◄──── Qdrant (SOP vectors)
   │ LLM: DeepSeek V4.1 Flash (TokenHarbor, free tier)
   └────────────────▲───────────────────┘
                    │
            ┌───────┴────────────┐
            │ Streamlit console  │  dispatch chat + audit-log viewer
            └────────────────────┘
```

## What it demonstrates

- **Legacy integration:** ship on top of a messy MSSQL schema without a rewrite —
  expose a sanitized view instead of touching the legacy table.
- **Least privilege:** a read-only SQL login used by the agent, denied direct access
  to the raw table (verified in the demo).
- **Retrieval-augmented reasoning:** SOPs chunked and embedded into Qdrant; the agent
  cites the clause it used.
- **Tool-using agents:** LangGraph state machine with SQL, live-weather and
  vector-search tools and a proper tool loop.
- **Human oversight & audit:** every tool call and final answer is written to an
  audit table and viewable in the console.
- **Real deployment:** Docker + systemd + a manual GitHub Actions deploy pipeline.

## Stack

| Layer | Choice |
|---|---|
| Database | Microsoft SQL Server 2022 (Docker), ODBC Driver 18 |
| Vector store | Qdrant |
| Agent framework | LangGraph + LangChain |
| LLM | DeepSeek V4.1 Flash via TokenHarbor (OpenAI-compatible, free tier) |
| Embeddings | `BAAI/bge-m3` (1024-d) locally / `all-MiniLM-L6-v2` (384-d) on small hosts |
| UI | Streamlit |
| Deployment | Docker, systemd, GitHub Actions |

## Quick start

```bash
# 1. Legacy database
docker run -e "ACCEPT_EULA=Y" -e "MSSQL_SA_PASSWORD=FdeEnterprisePass123!" \
  -p 1433:1433 --name legacy-mssql -d mcr.microsoft.com/mssql/server:2022-latest

# 2. Vector store
docker run -p 6333:6333 -p 6334:6334 -v qdrant_storage:/qdrant/storage -d --name qdrant qdrant/qdrant

# 3. Python env + deps
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# 4. Load data, apply security, embed SOPs
python scripts/ingest_legacy_data.py
# run scripts/setup_security_and_view.sql as admin (see docs/instructions.md)
python scripts/ingest_sop_qdrant.py

# 5. Run the copilot
streamlit run src/ui.py
```

Configuration lives in `.env` (see `.env.example`-style keys in the docs). The LLM
can run on the free TokenHarbor DeepSeek endpoint, OpenAI, or a local Ollama
fallback.

## Documentation

- [`docs/PROBLEM.md`](docs/PROBLEM.md) — the business problem and context
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — components, data flow, decisions
- [`docs/CASE_STUDY.md`](docs/CASE_STUDY.md) — the engagement narrative and results
- [`docs/SCOPE.md`](docs/SCOPE.md) — what is and isn't real
- [`docs/SECURITY.md`](docs/SECURITY.md) — security model and limitations
- [`docs/GLOSSARY.md`](docs/GLOSSARY.md) — terms and Saudi context

## Disclaimer

Najm Cold Chain Logistics, its people, shipments and data are fictional. The dataset
is a public synthetic telemetry set with its GPS columns remapped to Saudi corridors.
Any resemblance to real organisations is coincidental.