-- BoardGame Milano Digital Twin - Alerting Schema
-- Razionale: Tracciamento anomalie e conflitti logici.

CREATE TABLE IF NOT EXISTS system_alerts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    severity TEXT CHECK (severity IN ('CRITICAL', 'WARNING', 'INFO')),
    alert_type TEXT NOT NULL,
    details JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    resolved_at TIMESTAMPTZ
);

-- Abilitazione RLS
ALTER TABLE system_alerts ENABLE ROW LEVEL SECURITY;

-- Politica: Solo utenti autenticati possono leggere/scrivere
CREATE POLICY "Authenticated Full Access" 
ON system_alerts FOR ALL 
TO authenticated 
USING (auth.role() = 'authenticated');
