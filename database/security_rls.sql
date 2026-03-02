-- BoardGame Milano Digital Twin - Security (RLS)
-- Razionale: Proteggere l'accesso alle API pubbliche di Supabase.

-- 1. Abilitazione RLS su tabelle esistenti
ALTER TABLE inventory ENABLE ROW LEVEL SECURITY;
ALTER TABLE table_bookings ENABLE ROW LEVEL SECURITY;

-- 2. Politiche di default
-- Nota: La "service_role" key bypassa sempre RLS, quindi n8n e script interni continueranno a funzionare.

-- Politica per Inventory: Lettura consentita a tutti (anonimi e autenticati) per eventuale dashboard pubblica
DROP POLICY IF EXISTS "Public Read Access" ON inventory;
CREATE POLICY "Public Read Access" 
ON inventory FOR SELECT 
TO anon, authenticated 
USING (true);

-- Politica per Inventory: Scrittura consentita SOLO a utenti autenticati
DROP POLICY IF EXISTS "Authenticated Write Access" ON inventory;
CREATE POLICY "Authenticated Write Access" 
ON inventory FOR ALL 
TO authenticated 
USING (auth.role() = 'authenticated');

-- Politica per Table Bookings: Nessun accesso agli anonimi, Accesso totale agli autenticati
DROP POLICY IF EXISTS "Authenticated Full Access" ON table_bookings;
CREATE POLICY "Authenticated Full Access" 
ON table_bookings FOR ALL 
TO authenticated 
USING (auth.role() = 'authenticated');

-- Nota: Se utilizzi n8n o altri tool esterni con la SERVICE_ROLE_KEY, non serve aggiungere altre policy.
