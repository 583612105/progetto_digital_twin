-- BoardGame Milano Digital Twin - Analytics Schema
-- Razionale: Memorizzare le performance di efficienza spaziale.

CREATE TABLE IF NOT EXISTS shelf_analytics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    inventory_id UUID REFERENCES inventory(id) ON DELETE CASCADE,
    profit_margin_eur NUMERIC(10, 2),
    box_area_cm2 NUMERIC(10, 2),
    profit_density_index NUMERIC(10, 4), -- € per cm2
    calculated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Abilitazione RLS (Security First)
ALTER TABLE shelf_analytics ENABLE ROW LEVEL SECURITY;

-- Politica: Solo utenti autenticati possono leggere/scrivere
CREATE POLICY "Authenticated Full Access" 
ON shelf_analytics FOR ALL 
TO authenticated 
USING (auth.role() = 'authenticated');
