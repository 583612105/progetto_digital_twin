import os
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv
from supabase import create_client, Client

# Configurazione Ambiente
load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
N8N_MARKETING_WEBHOOK = os.getenv("N8N_MARKETING_WEBHOOK")

# Parametri Negozio
TOTAL_TABLES = 5
OCCUPANCY_THRESHOLD_PCT = 20.0 # < 20% attiva il trigger

def check_occupancy_and_trigger():
    if not SUPABASE_URL or not SUPABASE_KEY:
        print("ERRORE: Credenziali Supabase mancanti.")
        return

    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    
    # 1. Calcolo data "Domani"
    tomorrow = datetime.now() + timedelta(days=1)
    tomorrow_date = tomorrow.strftime('%Y-%m-%d')
    
    print(f"--- Controllo Occupazione per il giorno: {tomorrow_date} ---")
    
    try:
        # 2. Query prenotazioni per domani
        # Assumiamo che 'booking_date' sia il campo data nella tabella 'table_bookings'
        response = supabase.table("table_bookings")\
            .select("id")\
            .eq("booking_date", tomorrow_date)\
            .execute()
        
        booked_count = len(response.data) if response.data else 0
        saturation = (booked_count / TOTAL_TABLES) * 100
        
        print(f"Tavoli prenotati: {booked_count}/{TOTAL_TABLES} ({saturation:.1f}%)")
        
        # 3. Verifica soglia
        if saturation < OCCUPANCY_THRESHOLD_PCT:
            print(f"Saturazione sotto la soglia del {OCCUPANCY_THRESHOLD_PCT}%. Attivazione marketing...")
            
            payload = {
                "tag": "LOW_OCCUPANCY",
                "target_date": tomorrow_date,
                "booked_count": booked_count,
                "free_tables": TOTAL_TABLES - booked_count,
                "saturation_pct": saturation,
                "suggested_discount_code": f"MILANO_PLAY_{tomorrow_date.replace('-', '')}",
                "timestamp": datetime.now().isoformat()
            }
            
            if N8N_MARKETING_WEBHOOK:
                try:
                    res = requests.post(N8N_MARKETING_WEBHOOK, json=payload)
                    if res.status_code == 200:
                        print(f"SUCCESS: Trigger marketing inviato a n8n (Status {res.status_code}).")
                    else:
                        print(f"WARNING: n8n ha risposto con errore {res.status_code}. Verifica l'URL MARKETING nel .env.")
                except Exception as e:
                    print(f"EXCEPTION invio webhook marketing: {e}")
            else:
                print("AVVISO: N8N_MARKETING_WEBHOOK non configurato nel .env. Payload generato:")
                print(payload)
        else:
            print("Saturazione sufficiente. Nessuna azione richiesta.")
            
    except Exception as e:
        print(f"ERRORE durante il controllo: {e}")

if __name__ == "__main__":
    check_occupancy_and_trigger()
