# The Problem

## Context

**Najm Cold Chain Logistics** is a fictional Saudi refrigerated-logistics operator
running fresh and pharmaceutical cargo across two corridors: the **Red Sea**
(Jeddah Islamic Port, King Abdullah Port) and the **Arabian Gulf** (King Abdulaziz
Port, Dammam), with inland hubs at Riyadh Dry Port and the Sudair logistics hub.

Cold-chain operations fail expensively. A reefer unit that drifts 5°C above setpoint
for a few hours can spoil a full truck of fresh produce; a shipment stuck at a
congested port blows through SLA windows and food-safety obligations. Dispatchers
have to hold three things in their head at once:

1. **Live telemetry** — temperature, position, delay probability, port congestion.
2. **The SOP** — the exact temperature bands, breach mitigations and rerouting rules.
3. **The escalation ladder** — when a single-shipment fix becomes a management call.

## Why it's hard in the real world

The fleet runs on a **legacy SQL Server** whose raw table is a 2000s-era schema:
cryptic column names (`IOT_TEMP_VAL_C`, `PRT_CNG_LVL`, `RISK_CLS_TXT`), no data
contract, and — critically — **no access control, so it cannot be handed to an AI
agent safely**.

So the real problem is two problems stacked:

- **Operations:** dispatchers need answers fast, grounded in live data and policy.
- **Platform:** the data must be exposed safely, without a risky rewrite of a
  production system nobody wants to touch.

## Why an FDE

This is a classic Forward-Deployed-Engineering problem: the value isn't a clever
model, it's *integration*. You have to sit with the operational reality, respect the
system that exists, put AI only where it genuinely helps, keep the money-and-safety
decisions deterministic, and leave the customer able to run it.

That framing drives every decision in this project — see
[`ARCHITECTURE.md`](ARCHITECTURE.md) and [`SCOPE.md`](SCOPE.md).