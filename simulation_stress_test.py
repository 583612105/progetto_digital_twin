import os
import asyncio
import random
from datetime import datetime, timedelta
from dotenv import load_dotenv
from supabase import create_client, Client
from pydantic import BaseModel

# Configurazione Ambiente
load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

class AlertEntry(BaseModel):
    severity: str
    alert_type: str
    details: dict

async def create_alert(supabase: Client, alert: AlertEntry):
    print(f"!!! ALERT [{alert.severity}]: {alert.alert_type} - {alert.details['message']}")
    supabase.table("system_alerts").insert(alert.model_dump()).execute()

async def simulate_sale(supabase: Client, skus: list):
    sku = random.choice(skus)
    qty = random.randint(1, 10)
    
    # 1. Double Check Stock
    response = supabase.table("inventory").select("id, name, stock_quantity").eq("sku", sku).execute()
    if not response.data:
        return
        
    game = response.data[0]
    current_stock = game['stock_quantity']
    
    if current_stock < qty:
        await create_alert(supabase, AlertEntry(
            severity="CRITICAL",
            alert_type="INVENTORY_NEGATIVE",
            details={
                "sku": sku,
                "game": game['name'],
                "requested": qty,
                "available": current_stock,
                "message": f"Vendita fallita per stock insufficiente: {game['name']}"
            }
        ))
        return False
    
    # 2. Esecuzione Vendita
    supabase.table("inventory").update({"stock_quantity": current_stock - qty}).eq("sku", sku).execute()
    return True

async def simulate_booking(supabase: Client, table_ids: list):
    table_id = random.choice(table_ids)
    date = datetime.now().date().isoformat()
    start = datetime.strptime("18:00", "%H:%M") + timedelta(minutes=random.randint(0, 180))
    end = start + timedelta(hours=2)
    
    start_str = start.strftime("%H:%M:%S")
    end_str = end.strftime("%H:%M:%S")

    # 1. Double Check Conflitti Tavolo
    conflict_check = supabase.table("table_bookings")\
        .select("id")\
        .eq("table_id", table_id)\
        .eq("booking_date", date)\
        .filter("start_time", "lt", end_str)\
        .filter("end_time", "gt", start_str)\
        .execute()
    
    if conflict_check.data:
        await create_alert(supabase, AlertEntry(
            severity="WARNING",
            alert_type="BOOKING_CONFLICT",
            details={
                "table_id": table_id,
                "date": date,
                "start": start_str,
                "end": end_str,
                "message": f"Conflitto prenotazione rilevato per tavolo {table_id}"
            }
        ))
        return False

    # 2. Esecuzione Prenotazione
    supabase.table("table_bookings").insert({
        "customer_name": f"User_{random.randint(1, 100)}",
        "booking_date": date,
        "start_time": start_str,
        "end_time": end_str,
        "table_id": table_id,
        "num_people": random.randint(2, 6)
    }).execute()
    return True

async def run_simulation():
    if not SUPABASE_URL or not SUPABASE_KEY:
        print("Errore credenziali.")
        return

    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    
    # Prep Dati
    inv_res = supabase.table("inventory").select("sku").execute()
    skus = [item['sku'] for item in inv_res.data] if inv_res.data else []
    
    table_ids = ["T1", "T2", "T3", "T4", "T5"] # Mock ID

    if not skus:
        print("Inventario vuoto. Inserisci dei giochi prima di testare.")
        return

    print("--- Inizio Simulazione Stress Test (Digital Twin Milano) ---")
    
    # Task vendite
    print(f"Simulazione 100 transazioni...")
    for _ in range(100):
        await simulate_sale(supabase, skus)
    
    # Task prenotazioni
    print(f"Simulazione 20 prenotazioni...")
    for _ in range(20):
        await simulate_booking(supabase, table_ids)

    print("--- Simulazione completata ---")

if __name__ == "__main__":
    asyncio.run(run_simulation())
