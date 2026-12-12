# Scope & Honesty Notes

It is important to be clear about what is real in this repository and what is
simulation.

## Real and running

- The **legacy database layer**: Microsoft SQL Server 2022 in Docker, a deliberately
  messy raw table, a sanitized SQL view, a read-only login, and an audit table — all
  created and exercised by the scripts in this repo.
- The **security model**: the agent connects as a low-privilege login and can only
  read the view. This is verified, not asserted.
- The **retrieval layer**: SOPs are chunked, embedded, and stored in **Qdrant**;
  retrieval is live.
- The **agent**: a **LangGraph** state machine with three working tools and a real
  tool loop.
- The **LLM**: a real, hosted DeepSeek V4.1 Flash model over an OpenAI-compatible API.
- The **console**: a Streamlit app with a real audit trail.
- The **deployment**: a real GitHub Actions → EC2 pipeline with a systemd service.

## Synthetic / fictional

- **Najm Cold Chain Logistics**, its people, hubs, shipments and SOP are fictional.
- The **telemetry dataset** is a public synthetic supply-chain dataset. Its GPS
  columns have been **remapped to Saudi corridors** for this demo; the readings are
  simulated, not measured.
- The **weather tool** calls a public live API, so that part is real data, but for a
  fictional shipment.

## Not included (deliberately)

- **No real client data**, no production credentials, no connection to any real
  operator, port authority, or regulator system (SFDA/Mawani are referenced as
  context only).
- **No authentication** on the console — it is a demonstration, not a hardened app
  (see [`SECURITY.md`](SECURITY.md)).
- **No real money movement** or booking action; the agent only reads and explains.

## Retail-grade disclaimer

Any resemblance to real organisations, systems or individuals is coincidental. This
is a portfolio project intended to demonstrate engineering approach and judgement.