import os
import requests
from datetime import datetime, time
from dotenv import load_dotenv
from supabase import create_client, Client

# Configurazione Ambiente
load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
N8N_HEALTH_WEBHOOK = os.getenv("N8N_ANOMALY_WEBHOOK") # Riutilizziamo lo stesso webhook per anomalie

# Parametri Monitoring
INACTIVITY_THRESHOLD_HOURS = 4

def is_within_business_hours():
    """
    Verifica se l'ora attuale a Milano è tra le 18:00 e le 03:00 del mattino.
    """
    now = datetime.now().time()
    start = time(18, 0)
    end = time(3, 0)
    
    if start <= end:
        return start <= now <= end
    else: # Gestione midnight crossover
        return now >= start or now <= end

def run_health_check():
    if not SUPABASE_URL or not SUPABASE_KEY:
        print("ERRORE: Credenziali mancanti.")
        return

    # ⚠️ BYPASS TEMPORANEO: rimuovi il commento sotto per riattivare il guard orario
    # if not is_within_business_hours():
    #     print("INFO: Fuori orario di monitoraggio (18:00 - 03:00). Controllo ignorato.")
    #     return

    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    
    try:
        # 2. Query per l'ultimo aggiornamento nell'inventario
        print("Controllo ultimo aggiornamento dati...")
        response = supabase.table("inventory")\
            .select("updated_at")\
            .order("updated_at", desc=True)\
            .limit(1)\
            .execute()
        
        if not response.data:
            print("AVVISO: Inventario vuoto, non posso determinare lo stato di sync.")
            return

        last_update_str = response.data[0]['updated_at']
        # Conversione timestamp ISO (es. 2024-02-22T16:00:00+00:00)
        last_update = datetime.fromisoformat(last_update_str.replace('Z', '+00:00'))
        now = datetime.now(last_update.tzinfo)
        
        diff = now - last_update
        inactivity_hours = diff.total_seconds() / 3600
        
        print(f"Ultimo aggiornamento: {last_update_str}")
        print(f"Inattività rilevata: {inactivity_hours:.2f} ore")

        # 3. Verifica soglia inattività
        if inactivity_hours > INACTIVITY_THRESHOLD_HOURS:
            print(f"ALERTA: Inattività > {INACTIVITY_THRESHOLD_HOURS}h rilevata durante l'apertura!")
            
            payload = {
                "tag": "SYSTEM_OFFLINE",
                "last_update": last_update_str,
                "inactivity_hours": round(inactivity_hours, 2),
                "status": "CRITICAL",
                "message": f"Il POS Bridge n8n sembra fermo. Nessun dato negli ultimi {int(inactivity_hours)} ore."
            }
            
            if N8N_HEALTH_WEBHOOK:
                try:
                    res = requests.post(N8N_HEALTH_WEBHOOK, json=payload)
                    if res.status_code == 200:
                        print(f"SUCCESS: Allerta inviata a n8n (Status {res.status_code}).")
                    else:
                        print(f"WARNING: n8n ha risposto con errore {res.status_code}. Verifica l'URL ANOMALY nel .env.")
                except Exception as e:
                    print(f"EXCEPTION invio webhook salute: {e}")
            else:
                print("INFO: Webhook non configurato. Allerta solo loggata.")
        else:
            print("SUCCESSO: Sincronizzazione attiva.")
            
    except Exception as e:
        print(f"ERRORE durante l'auto-diagnosi: {e}")

if __name__ == "__main__":
    run_health_check()
