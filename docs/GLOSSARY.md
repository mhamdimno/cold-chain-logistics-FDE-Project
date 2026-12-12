# Glossary

## Domain (cold chain & Saudi logistics)

- **Reefer** — a refrigerated container or trailer.
- **Cold chain** — the temperature-controlled supply chain for perishable/pharma goods.
- **SOP** — Standard Operating Procedure; the governing policy rules.
- **SLA** — Service Level Agreement; the delivery-time commitment to a customer.
- **Saudi corridors** — the two logistics axes used here: **Red Sea** (Jeddah Islamic
  Port, King Abdullah Port) and the **Arabian Gulf** (King Abdulaziz Port, Dammam).
- **Riyadh Dry Port / Sudair hub** — inland overflow facilities used for cross-docking
  when ports are congested.
- **SFDA** — Saudi Food & Drug Authority; regulates food and pharmaceutical storage.
- **Mawani** — the Saudi Ports Authority; oversees the Kingdom's ports.
- **SAR** — Saudi Riyal, the currency (100 halalas).

## Engineering

- **FDE (Forward Deployed Engineer)** — an engineer embedded with the customer who
  integrates systems and ships working solutions, not just models.
- **RAG (Retrieval-Augmented Generation)** — grounding an LLM's answer in retrieved
  documents (here, SOP clauses from Qdrant).
- **Embedding** — a numeric vector representing text meaning, used for similarity
  search. This project uses `BAAI/bge-m3` (1024-d) and `all-MiniLM-L6-v2` (384-d).
- **Vector store** — a database for embeddings; here **Qdrant**.
- **Agent / tool loop** — an LLM that can call tools, observe results, and decide the
  next step. Implemented with **LangGraph**.
- **HITL (Human-in-the-loop)** — a human reviews/approves consequential actions.
- **Least privilege** — granting the minimum access needed; the agent reads only a
  sanitized view.
- **MSSQL / T-SQL** — Microsoft SQL Server and its query language.
- **ODBC Driver 18** — the driver used by `pyodbc` to reach SQL Server.
- **TokenHarbor** — the OpenAI-compatible provider serving the free DeepSeek V4.1
  Flash model used by the agent.
- **Streamlit** — the Python framework used for the web console.