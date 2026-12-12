# LinkedIn Post — Najm Cold Chain (ready to paste)

---

Shipping my newest Forward Deployed Engineering portfolio project: **Najm Cold Chain** 🧊

A Saudi refrigerated-logistics operator runs its fleet on a legacy SQL Server. Dispatchers
juggle live temperatures, port congestion across Jeddah / King Abdullah / Dammam, and a pile
of SOP rules — under time pressure, with food safety and money on the line.

**What I built:** an agentic operations copilot that answers dispatcher questions and grounds
every answer in real data and real policy.

How it works 👇

• **Legacy-safe integration** — I didn't rewrite the 2000s-era database. I exposed a sanitized
  read-only view and left the production schema frozen.
• **Least privilege by design** — the agent connects as a low-privilege SQL login that can read
  the view but is *denied* the raw table. The demo proves it.
• **Retrieval over guessing** — SOPs are chunked and embedded in Qdrant; the agent quotes the
  exact clause it used instead of inventing policy.
• **A real tool loop** — a LangGraph agent picks and chains three live tools: SQL telemetry, a
  live weather API, and SOP vector search.
• **Grounded decisions** — asked about a fleet near Jeddah, it correctly flagged shipments
  running ~9–10 °C *below* the safe band (a freeze risk, not a heat breach) and escalated the
  ones meeting the High-Risk + delay>0.65 rule.
• **Human oversight + audit** — every tool call and answer is written to an audit table and
  visible in the console.
• **Actually deployed** — Docker + systemd + a GitHub Actions pipeline to a cloud VM.

The part I care about most: when asked about an escalation rule the SOP *doesn't* define, it
said so — instead of hallucinating a threshold. In operations, a confident wrong answer is
worse than no answer.

Stack: Python · LangGraph · Qdrant · SQL Server · Streamlit · DeepSeek V4.1 Flash (free tier) ·
Docker · GitHub Actions.

Case study ↓
[link]

#ForwardDeployedEngineer #AI #LLM #Agents #LangGraph #RAG #SupplyChain #ColdChain #SaudiArabia #FDE

---

## Short version (mobile-friendly)

🧊 New portfolio project: **Najm Cold Chain** — an agentic copilot for a (fictional) Saudi
cold-chain operator.

I layered AI onto a messy legacy SQL Server *without touching it*: a read-only view + least-
privilege login, SOPs in a vector store, and a LangGraph agent with three live tools (SQL,
weather, policy search). It cites the policy it uses, escalates correctly, and audits every step.

When it didn't have a rule, it said so — no hallucinated thresholds.

Python · LangGraph · Qdrant · SQL Server · Streamlit · DeepSeek. Case study: [link]

#ForwardDeployedEngineer #AI #Agents #ColdChain #SaudiArabia

---

### Posting checklist
- [ ] Replace `[link]` with the case-study URL: `https://mhamdimno.github.io/mywebsite/projects/najm-cold-chain/`
- [ ] Attach the social-preview image (`docs/images/social-preview.png`)
- [ ] Optionally tag/mention the free-model provider
- [ ] Best time to post: Sun–Thu morning (Saudi/GCC working week)