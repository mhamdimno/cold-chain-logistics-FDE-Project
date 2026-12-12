# Najm Cold Chain Logistics — Red Sea & Gulf Operations
## Standard Operating Procedure (SOP): Cold-Chain & Transit Anomalies
**Version:** 2.4 | **Effective Date:** Jan 2021 | **Confidentiality:** Internal Operations Only

### 1. Temperature Control & Spoilage Prevention (Cold-Chain)
All refrigerated fleets must maintain strict IoT temperature compliance to prevent cargo spoilage.
* **Fresh Perishables:** IoT temperature must remain between 0.0°C and 4.0°C.
* **Critical Breach:** If `IOT_TEMP_VAL_C` exceeds **4.0°C**, an immediate cold-chain breach is declared.
* **Mitigation Protocol:** The dispatcher must immediately contact the driver to restart the auxiliary cooling unit. If ETA delay is greater than 1 hour, divert the vehicle to the nearest emergency cold-storage facility (Jeddah, Riyadh or Dammam hub).

### 2. Route Congestion & Diversion Tactics
Port congestion heavily impacts SLA compliance.
* **King Abdullah Port / Jeddah Islamic Port (Red Sea):** If port congestion level (`PRT_CNG_LVL`) exceeds a severity index of **7.0**, standard routing is suspended.
* **King Abdulaziz Port, Dammam (Arabian Gulf):** If congestion exceeds **7.0**, reroute Gulf-bound freight via the Riyadh dry port.
* **Mitigation Protocol:** Do not hold freight at the port. Divert all active shipments to the nearest inland overflow depot (Riyadh Dry Port or the Sudair logistics hub) for cross-docking.

### 3. Risk Classification Triggers
Any shipment classified as **"High Risk"** (`RISK_CLS_TXT` = High Risk) combined with a delay probability (`DELAY_PROB_DEC`) greater than **0.65** must be escalated to the Tier 2 Logistics Manager.

### 4. Regulatory & Audit Compliance
Cold-chain food and pharmaceutical cargo must comply with **SFDA** (Saudi Food & Drug Authority) storage-temperature requirements. Temperature logs must be retained and made available for audit. Port operations are overseen by **Mawani** (Saudi Ports Authority).

### 5. Escalation Ladder
* **Tier 1 — Dispatcher:** applies the standard mitigation playbook for a single shipment (contact driver, restart cooling, log the event).
* **Tier 2 — Logistics Manager:** required when a shipment is High Risk **and** delay probability exceeds 0.65, or when Tier 1 mitigation fails. Approves diversions and cross-shipment decisions.