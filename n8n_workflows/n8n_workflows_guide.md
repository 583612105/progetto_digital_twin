# 🤖 Guida Workflow n8n - BoardGame Milano Digital Twin

Per rendere il sistema autonomo al 100%, sono necessari **5 workflow chiave** su n8n. Ecco la struttura logica per ognuno:

---

### 1. POS Bridge (Dati Real-Time) -> *Già discusso*
- **Trigger**: Webhook dal POS (o query programmata su DB POS).
- **Logica**: Trasformazione dati (JSON).
- **Azione**: Inserimento/Update in Supabase (`inventory`, `inventory_logs`).

---

### 2. Alert Manager (Anomalie & Salud)
- **Trigger**: Webhook (`N8N_ANOMALY_WEBHOOK`).
- **Input**: Riceve `ANOMALIA_FISICA` dalla Dashboard o `SYSTEM_OFFLINE` dal Watchdog.
- **Logica**: IF `severity == 'CRITICAL'`.
- **Azione**: Messaggio **Telegram/WhatsApp** istantaneo: 🚨 *"Attenzione! Il sistema è offline da 4 ore!"* o *"Discrepanza stock rilevata per Dixit"*.

---

### 3. Marketing Engine (Riempimento Tavoli)
- **Trigger**: Webhook (`N8N_MARKETING_WEBHOOK`).
- **Input**: Riceve `tag: LOW_OCCUPANCY`.
- **Azione**: 
    1. Genera bozza Email/Telegram.
    2. Messaggio: 🎲 *"C'è ancora posto per domani! Usa il codice {{suggested_discount_code}} per uno sconto del 20% sul tavolo."*
    3. Invio a lista clienti fedeli.

---

### 4. Purchase Manager (AI Advisor)
- **Trigger**: Webhook (`N8N_PURCHASE_WEBHOOK`).
- **Input**: Elenco SKU da riordinare con spazi scaffale disponibili.
- **Azione**: 
    1. Creazione file PDF/CSV di bozza ordine.
    2. Invio Email al fornitore (o notifica al proprietario per approvazione).

---

### 5. The Scheduler (Il Regista)
- **Trigger**: Nodo **Schedule** (Cron).
- **Pianificazioni**:
    - **Ogni ora**: Triggera il webhook di **Alert Manager** (salute sistema).
    - **Ogni giorno (03:00)**: Triggera i webhook di **Purchase Manager** e **Marketing Engine**.
- **Azione**: Assicura che i controlli di integrità e le operazioni di business (marketing e acquisti) vengano eseguiti periodicamente senza intervento manuale.

---

---

### 📩 Configurazione Telegram (Istruzioni BotFather)
Per far funzionare gli alert su Telegram, segui questi passaggi:

1.  **Crea il Bot**:
    - Cerca `@BotFather` su Telegram.
    - Scrivi `/newbot` e segui le istruzioni (dai un nome e un username al bot).
    - BotFather ti darà un **API Token** (es. `123456789:ABCDefgh...`). Copialo.
2.  **Ottieni il tuo Chat ID**:
    - Cerca `@userinfobot` su Telegram.
    - Avvialo e ti risponderà con il tuo `Id` (es. `987654321`).
3.  **Configura n8n**:
    - Nel nodo Telegram di n8n, crea una nuova **Credential**.
    - Incolla l'**API Token** fornito da BotFather.
    - Nel campo `Chat ID` del nodo, incolla l'ID ottenuto da `userinfobot`.

---

### 🧪 Come Testare i Workflow
Per verificare che tutto sia configurato correttamente, usa questi metodi:

#### 1. Test Webhook (Alerts, Marketing, Purchase)
- In n8n, apri il workflow e clicca su **"Listen for test event"** nel nodo Webhook.
- Nella **Dashboard Streamlit**, vai al tab **"⚙️ Sistema"**.
- Clicca sui pulsanti di test (es. "Esegui Auto-Diagnosi" o "Controlla Occupazione").
- n8n dovrebbe ricevere i dati istantaneamente e procedere con l'invio del messaggio Telegram/Email.

#### 2. Test Scheduler
- In n8n, clicca su **"Execute Workflow"** in basso.
- Se il tuo server ha i permessi corretti, vedrai comparire nei log di n8n l'output dello script Python (es. "Health Check completato").

#### 3. Test POS Bridge
- Usa un tool come **Postman** o **PowerShell** per inviare un finto segnale di vendita:
```powershell
Invoke-RestMethod -Method Post -Uri "URL_WEBHOOK_N8N" -Body '{"sku": "SKU001", "new_quantity": 10}' -ContentType "application/json"
```
- Controlla su **Supabase** se la quantità del gioco con SKU001 è cambiata.

---

### 🚨 Risoluzione Problemi (Troubleshooting)
- **Errore 404 Webhook**: Assicurati di usare l'URL "Test" durante i test (n8n distingue tra URL di test e di produzione).
- **Errore Python non trovato**: In n8n, nel nodo "Execute Command", potresti dover inserire il percorso completo (es. `/usr/bin/python3` o `C:\Python312\python.exe`).
