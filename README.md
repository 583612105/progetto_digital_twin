# 🧩 BoardGame Milano: Digital Twin

[![Project Status: Alpha](https://img.shields.io/badge/Status-Project_Replication-blue.svg)](https://github.com/583612105/progetto_digital_twin)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> Un "Operational Twin" avanzato per la gestione intelligente di un negozio di giochi da tavolo a Milano.

Il progetto trasforma un negozio fisico in un modello digitale capace di ottimizzare gli spazi, prevedere i riordini e gestire le sessioni di gioco in tempo reale, integrando **Streamlit**, **Supabase** e l'automazione di **n8n**.

---

## 🚀 Visione del Progetto

A differenza di un semplice gestionale, questo Digital Twin utilizza la **logica volumetrica** e la **densità di profitto (€/cm²)** per fornire insight azionabili:
- **Spatial Intelligence:** Mappatura dell'efficienza degli scaffali.
- **Automated Operations:** Webhook n8n per alert stock e campagne marketing.
- **Business Simulation:** Confronto tra la resa dei prodotti fisici e le sessioni di gioco.

---

## 🏗️ Architettura del Sistema

```mermaid
graph TD
    subgraph "Edge / Store"
        ST[Streamlit Dashboard]
        OS[Occupancy Sensors / POS]
    end

    subgraph "Cloud / Intelligence"
        DB[(Supabase PostgreSQL)]
        N8N{n8n Workflows}
    end

    ST <--> DB
    OS --> N8N
    N8N --> DB
    N8N --> TG[Telegram Alerts]
    ST -- Webhooks --> N8N
```

---

## 🛠️ Caratteristiche Principali

-   **🚦 Vista Operativa:** Monitoraggio real-time di saturazione magazzino e tavoli liberi.
-   **📈 Optimization Report:** AI Business Insights per decidere se mantenere un gioco o aggiungere un tavolo.
-   **🛒 AI Purchase Advisor:** Logica di riordino basata sulla velocità di vendita e spazio fisico disponibile.
-   **🎯 Marketing Engine:** Automazione per attirare clienti nei momenti di bassa occupazione.

---

## 📦 Installazione Rapida

1. **Clona il repo:**
   ```bash
   git clone https://github.com/583612105/progetto_digital_twin.git
   cd progetto_digital_twin
   ```

2. **Configura l'ambiente:**
   - Copia `.env.example` in `.env` e inserisci le tue chiavi Supabase/n8n.
   - Modifica `config.py` con le dimensioni reali del tuo negozio.

3. **Installa le dipendenze:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Avvia la Dashboard:**
   ```bash
   streamlit run dashboard.py
   ```
