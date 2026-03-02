import os
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv
from supabase import create_client, Client
from pydantic import BaseModel
from typing import List, Dict

# Configurazione Ambiente
load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
N8N_WEBHOOK_URL = os.getenv("N8N_PURCHASE_WEBHOOK")

from config import (
    SHELF_MAX_VOLUME_CM3, 
    REORDER_THRESHOLD_MULTIPLIER,
    TARGET_STOCK_VELOCITY_MULTIPLIER
)

class PurchaseSuggestion(BaseModel):
    game_name: str
    sku: str
    velocity_7d: float
    current_stock: int
    suggested_order_qty: int
    space_required_cm3: float

async def get_sales_velocity(supabase: Client) -> Dict[str, float]:
    """Calcola la velocità di vendita degli ultimi 7 giorni per ogni gioco."""
    seven_days_ago = (datetime.now() - timedelta(days=7)).isoformat()
    
    response = supabase.table("inventory_logs")\
        .select("inventory_id, change_amount")\
        .eq("reason", "SALE")\
        .gte("created_at", seven_days_ago)\
        .execute()
    
    velocity = {}
    if response.data:
        for log in response.data:
            inv_id = log['inventory_id']
            # change_amount è negativo per le vendite
            velocity[inv_id] = velocity.get(inv_id, 0) + abs(log['change_amount'])
            
    return velocity

def calculate_available_space(games_on_shelf: List[Dict]) -> float:
    """Calcola lo spazio occupato dai giochi attualmente sullo scaffale."""
    occupied = 0
    for g in games_on_shelf:
        vol = float(g['box_width_cm']) * float(g['box_height_cm']) * float(g['box_depth_cm'])
        occupied += vol * g['stock_quantity']
    return max(0, SHELF_MAX_VOLUME_CM3 - occupied)

def run_advisor():
    if not SUPABASE_URL or not SUPABASE_KEY:
        print("Errore: Credenziali mancanti.")
        return

    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    
    # 1. Recupero Dati
    inv_res = supabase.table("inventory").select("*").execute()
    if not inv_res.data:
        print("Inventario vuoto.")
        return
    
    # In una versione reale useremmo asyncio per get_sales_velocity
    # Qui simuliamo la chiamata sincrona per semplicità di script stand-alone
    # (Aggregazione manuale dai log)
    logs_res = supabase.table("inventory_logs").select("*").eq("reason", "SALE").execute()
    # Logica semplificata per calcolo velocità (last 7 days query emulata)
    velocity_map = {}
    for log in logs_res.data:
        inv_id = log['inventory_id']
        velocity_map[inv_id] = velocity_map.get(inv_id, 0) + abs(log['change_amount'])

    # 2. Analisi per Scaffale
    shelves = {}
    for g in inv_res.data:
        sid = g['shelf_id']
        if sid not in shelves: shelves[sid] = []
        shelves[sid].append(g)

    report = "📋 **AI PURCHASE ADVISOR - REPORT BOARDGAME MILANO**\n\n"
    any_suggestions = False

    for sid, games in shelves.items():
        free_space = calculate_available_space(games)
        shelf_report = f"🔍 **Scaffale {sid}** (Spazio Libero: {int(free_space/1000)}k cm³)\n"
        has_items_on_shelf = False
        
        for g in games:
            v_7d = velocity_map.get(g['id'], 0)
            threshold = v_7d * REORDER_THRESHOLD_MULTIPLIER
            
            if g['stock_quantity'] < threshold:
                any_suggestions = True
                has_items_on_shelf = True
                # Proposta di riordino
                order_qty = max(1, int(v_7d * TARGET_STOCK_VELOCITY_MULTIPLIER) - g['stock_quantity'])
                box_vol = float(g['box_width_cm']) * float(g['box_height_cm']) * float(g['box_depth_cm'])
                required_space = order_qty * box_vol
                
                if required_space <= free_space:
                    shelf_report += f"✅ SUGGERITO: {g['name']} | Ordina: {order_qty} pz (Sotto soglia {int(threshold)})\n"
                    free_space -= required_space
                else:
                    shelf_report += f"⚠️ ATTENZIONE: {g['name']} serve riordino ma MANCA SPAZIO fisico.\n"
        
        if has_items_on_shelf:
            report += shelf_report + "\n"

    if not any_suggestions:
        report += "✅ **OTTIMO:** Al momento tutti i giochi hanno stock sufficiente o non hanno vendite registrate. Nessun riordino necessario."

    # 3. Invio Notifica (n8n Webhook)
    print("\n--- REPORT FINALE ---")
    print(report)
    print("---------------------\n")
    
    if N8N_WEBHOOK_URL:
        try:
            # Forziamo l'encoding per evitare problemi su Windows
            response = requests.post(
                N8N_WEBHOOK_URL, 
                json={"report": report},
                headers={"Content-Type": "application/json; charset=utf-8"}
            )
            if response.status_code == 200:
                print(f"SUCCESS: Report inviato a n8n (Status {response.status_code}).")
            else:
                print(f"WARNING: n8n ha risposto con errore {response.status_code}. Verifica l'URL nel .env.")
        except Exception as e:
            print(f"EXCEPTION invio webhook: {e}")
    else:
        print("INFO: N8N_PURCHASE_WEBHOOK non configurato. Report visualizzato solo qui.")

if __name__ == "__main__":
    run_advisor()
