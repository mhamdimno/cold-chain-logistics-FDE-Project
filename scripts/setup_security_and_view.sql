-- ============================================================
-- FDE Cold-Chain Project — Database Security & Audit Setup
--   Phase 2: sanitized read-only view + read-only agent login
--   Phase 4: agent audit log
-- Run as the 'sa' admin against the 'master' database
-- (matches the connection settings used by the app).
-- ============================================================

-- 1. Dedicated schema for sanitized, agent-facing objects
IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'FDE_VIEWS')
    EXEC('CREATE SCHEMA FDE_VIEWS');
GO

-- 2. Sanitized read-only view over the messy legacy raw table.
--    Friendly column names the agent is allowed to see.
IF OBJECT_ID('FDE_VIEWS.VW_ACTIVE_FLEET', 'V') IS NOT NULL
    DROP VIEW FDE_VIEWS.VW_ACTIVE_FLEET;
GO
CREATE VIEW FDE_VIEWS.VW_ACTIVE_FLEET AS
SELECT
    TS_UTC            AS Timestamp,
    V_LAT             AS Latitude,
    V_LON             AS Longitude,
    IOT_TEMP_VAL_C    AS Current_Temperature_C,
    CGO_COND_CD       AS Cargo_Condition_Code,
    RISK_CLS_TXT      AS Risk_Classification,
    DELAY_PROB_DEC    AS Delay_Probability,
    PRT_CNG_LVL       AS Port_Congestion_Level,
    RT_RSK_IDX        AS Route_Risk_Index
FROM dbo.TBL_SC_FLEET_HIST_RAW;
GO

-- 3. Read-only agent login + user (password matches .env SQL_AGENT_PASSWORD).
--    Granted SELECT on the view only — raw table access stays denied.
IF NOT EXISTS (SELECT 1 FROM sys.server_principals WHERE name = 'USR_FDE_RO')
    CREATE LOGIN USR_FDE_RO WITH PASSWORD = 'AgentPassword2026!';
GO
IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = 'USR_FDE_RO')
    CREATE USER USR_FDE_RO FOR LOGIN USR_FDE_RO;
GO
GRANT SELECT ON FDE_VIEWS.VW_ACTIVE_FLEET TO USR_FDE_RO;
GO

-- 4. Agent audit log table (Phase 4) + write permission for the agent
IF OBJECT_ID('FDE_VIEWS.AgentAuditLog', 'U') IS NULL
BEGIN
    CREATE TABLE FDE_VIEWS.AgentAuditLog (
        LogID INT IDENTITY(1,1) PRIMARY KEY,
        Timestamp DATETIME DEFAULT GETDATE(),
        SessionID VARCHAR(50),
        NodeExecuted VARCHAR(50),
        ToolName VARCHAR(100),
        Content NVARCHAR(MAX)
    );
END
GO
GRANT INSERT ON FDE_VIEWS.AgentAuditLog TO USR_FDE_RO;
GO

PRINT 'FDE security & audit setup complete.';
GO
