-- BoardGame Milano Digital Twin - Table Sessions
-- Razionale: Tracciamento delle sessioni di gioco per calcolare il rendimento orario effettivo.

CREATE TABLE IF NOT EXISTS table_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    table_id TEXT NOT NULL, -- Identificativo del tavolo (es. T1, T2)
    start_time TIMESTAMPTZ DEFAULT NOW(),
    end_time TIMESTAMPTZ,
    players_count INTEGER NOT NULL DEFAULT 1,
    revenue_generated NUMERIC(10, 2) DEFAULT 0.00, -- Snack, bibite, etc.
    status TEXT CHECK (status IN ('ACTIVE', 'COMPLETED')) DEFAULT 'ACTIVE'
);

-- Abilitazione RLS
ALTER TABLE table_sessions ENABLE ROW LEVEL SECURITY;

-- Politica: Full Access per Service Role / Authenticated
CREATE POLICY "Authenticated Session Access" 
ON table_sessions FOR ALL 
TO authenticated 
USING (auth.role() = 'authenticated');

-- Indice per query attive
CREATE INDEX IF NOT EXISTS idx_table_sessions_status ON table_sessions(status);
