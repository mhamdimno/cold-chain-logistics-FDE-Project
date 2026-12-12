# Security Model & Limitations

This document describes the security posture of the demo — what is genuinely
enforced, and where the boundaries are.

## Enforced in the demo

1. **Least-privilege database access.**
   The agent connects as `USR_FDE_RO`, a SQL login granted `SELECT` on
   `FDE_VIEWS.VW_ACTIVE_FLEET` only. It has **no** access to the raw table
   `dbo.TBL_SC_FLEET_HIST_RAW`. The view is the data contract.

2. **Read-only at two layers.**
   - Database: the login only has `SELECT`.
   - Application: `query_telemetry_db` refuses any statement that does not start with
     `SELECT`, returning a "SECURITY BLOCK" message otherwise.

3. **Auditability.**
   Every tool call and final answer is written to `FDE_VIEWS.AgentAuditLog` with the
   session id, graph node, tool name and payload; the console shows this trail to an
   admin.

4. **Separated credentials.**
   The agent uses `SQL_AGENT_USER` / `SQL_AGENT_PASSWORD`; the console's audit viewer
   requires the separate admin credentials (`SQL_ADMIN_USER` / `SQL_ADMIN_PASSWORD`).
   Secrets are read from `.env`, never committed (`.env` is gitignored).

## Deliberate limitations (this is a demo)

- **No application authentication.** The Streamlit console has no login. Anyone who
  can reach the port can use it. In a real deployment this would sit behind SSO /
  an identity-aware proxy.
- **No transport encryption** between services on the host; MSSQL is configured with
  `Encrypt=no` for Docker simplicity.
- **Demo credentials** (`sa` / agent password) are placeholders and are printed in the
  documentation.
- **The LLM is a third-party API.** Questions and tool outputs are sent to the model
  provider (TokenHarbor) for processing — as with any hosted LLM.

## Deployment notes

- The public cloud demo sits behind an EC2 **security group**; only the required port
  should be opened, and ideally restricted to specific source IPs.
- The app runs under a `systemd` unit with auto-restart; secrets live in `.env` on the
  host, not in the repository.

## Threat model summary

| Concern | Status |
|---|---|
| Agent reading the raw legacy table | **Prevented** (no grant) |
| Agent issuing writes | **Prevented** (SELECT-only guard + read-only login) |
| Unaudited agent behaviour | **Mitigated** (full audit table) |
| Console exposure | **Open in demo** — put behind auth in production |
| Secret leakage | Mitigated (`.env` gitignored) |