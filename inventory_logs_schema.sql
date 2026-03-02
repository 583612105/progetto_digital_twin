-- BoardGame Milano Digital Twin - Inventory Logs
-- Razionale: Tracciabilità movimenti stock per analisi velocità di vendita.

CREATE TABLE IF NOT EXISTS inventory_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    inventory_id UUID REFERENCES inventory(id) ON DELETE CASCADE,
    change_amount INTEGER NOT NULL, -- Negativo per vendite, Positivo per carichi
    reason TEXT CHECK (reason IN ('SALE', 'RESTOCK', 'ADJUSTMENT')),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Abilitazione RLS
ALTER TABLE inventory_logs ENABLE ROW LEVEL SECURITY;

-- Politica: Solo utenti autenticati
CREATE POLICY "Authenticated Full Access" 
ON inventory_logs FOR ALL 
TO authenticated 
USING (auth.role() = 'authenticated');

-- Indice per velocizzare query temporali
CREATE INDEX IF NOT EXISTS idx_inventory_logs_created_at ON inventory_logs(created_at);
