import os
import random
from datetime import datetime, timedelta
from dotenv import load_dotenv
from supabase import create_client, Client

# Configurazione Ambiente
load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

def populate():
    if not SUPABASE_URL or not SUPABASE_KEY:
        print("ERRORE: Credenziali mancanti.")
        return

    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    
    print("--- Resetting Tables (Double Check: Clean Start) ---")
    # Ordine per rispetto dei vincoli FK (logs -> inventory)
    supabase.table("inventory_logs").delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()
    supabase.table("shelf_analytics").delete().neq("inventory_id", "00000000-0000-0000-0000-000000000000").execute()
    supabase.table("table_sessions").delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()
    supabase.table("table_bookings").delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()
    supabase.table("inventory").delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()
    
    print("--- Inserimento 20 Giochi ---")
    games = [
        # Best Sellers (Piccoli, Buon Margine, Alta rotazione)
        {"sku": "SKU001", "name": "Azul", "category": "Abstract", "box_width_cm": 26, "box_height_cm": 26, "box_depth_cm": 7, "price_eur": 39.90, "cost_eur": 20.00, "shelf_id": "R1-C1", "stock_quantity": 12},
        {"sku": "SKU002", "name": "Dixit", "category": "Party", "box_width_cm": 30, "box_height_cm": 30, "box_depth_cm": 8, "price_eur": 29.90, "cost_eur": 15.00, "shelf_id": "R1-C2", "stock_quantity": 15},
        {"sku": "SKU003", "name": "Exploding Kittens", "category": "Party", "box_width_cm": 16, "box_height_cm": 11, "box_depth_cm": 4, "price_eur": 19.90, "cost_eur": 9.00, "shelf_id": "R1-C3", "stock_quantity": 25},
        {"sku": "SKU004", "name": "Catan", "category": "Classic", "box_width_cm": 30, "box_height_cm": 30, "box_depth_cm": 8, "price_eur": 35.00, "cost_eur": 18.00, "shelf_id": "R1-C4", "stock_quantity": 8},
        {"sku": "SKU005", "name": "7 Wonders Duel", "category": "Card Game", "box_width_cm": 20, "box_height_cm": 20, "box_depth_cm": 5, "price_eur": 24.90, "cost_eur": 12.00, "shelf_id": "R1-C5", "stock_quantity": 20},
        
        # Cinghiali (Grandi, Costosi, Rotazione Bassa)
        {"sku": "SKU006", "name": "Gloomhaven", "category": "Legacy", "box_width_cm": 41, "box_height_cm": 30, "box_depth_cm": 19, "price_eur": 140.00, "cost_eur": 85.00, "shelf_id": "R2-C1", "stock_quantity": 2},
        {"sku": "SKU007", "name": "Terraforming Mars", "category": "Eurogame", "box_width_cm": 30, "box_height_cm": 30, "box_depth_cm": 7, "price_eur": 49.90, "cost_eur": 25.00, "shelf_id": "R2-C2", "stock_quantity": 5},
        {"sku": "SKU008", "name": "Root", "category": "Wargame", "box_width_cm": 29, "box_height_cm": 23, "box_depth_cm": 8, "price_eur": 45.00, "cost_eur": 25.00, "shelf_id": "R2-C3", "stock_quantity": 3},
        {"sku": "SKU009", "name": "Scythe", "category": "Eurogame", "box_width_cm": 30, "box_height_cm": 36, "box_depth_cm": 10, "price_eur": 79.90, "cost_eur": 45.00, "shelf_id": "R2-C4", "stock_quantity": 4},
        {"sku": "SKU010", "name": "Twilight Imperium", "category": "Grand Strategy", "box_width_cm": 44, "box_height_cm": 30, "box_depth_cm": 14, "price_eur": 149.00, "cost_eur": 95.00, "shelf_id": "R2-C5", "stock_quantity": 1},

        # Giochi Critici (Bassa Densità: Ingombranti o Basso Margine)
        {"sku": "SKU011", "name": "Jumbo Puzzle Case", "category": "Accessory", "box_width_cm": 80, "box_height_cm": 50, "box_depth_cm": 5, "price_eur": 35.00, "cost_eur": 30.00, "shelf_id": "R3-C1", "stock_quantity": 3},
        {"sku": "SKU012", "name": "Giant Jenga", "category": "Dexterity", "box_width_cm": 60, "box_height_cm": 20, "box_depth_cm": 20, "price_eur": 40.00, "cost_eur": 35.00, "shelf_id": "R3-C2", "stock_quantity": 2},
        {"sku": "SKU013", "name": "Risk (Edition 1990)", "category": "Classic", "box_width_cm": 50, "box_height_cm": 30, "box_depth_cm": 10, "price_eur": 30.00, "cost_eur": 25.00, "shelf_id": "R3-C3", "stock_quantity": 4},
        
        # Altri Best Sellers
        {"sku": "SKU014", "name": "Dobble", "category": "Party", "box_width_cm": 13, "box_height_cm": 13, "box_depth_cm": 7, "price_eur": 14.90, "cost_eur": 6.00, "shelf_id": "R3-C4", "stock_quantity": 40},
        {"sku": "SKU015", "name": "Ticket to Ride", "category": "Family", "box_width_cm": 30, "box_height_cm": 30, "box_depth_cm": 8, "price_eur": 44.90, "cost_eur": 25.00, "shelf_id": "R3-C5", "stock_quantity": 10},
        {"sku": "SKU016", "name": "Uno", "category": "Card Game", "box_width_cm": 9, "box_height_cm": 14, "box_depth_cm": 2, "price_eur": 9.90, "cost_eur": 4.00, "shelf_id": "R4-C1", "stock_quantity": 50},
        {"sku": "SKU017", "name": "Codenames", "category": "Party", "box_width_cm": 23, "box_height_cm": 16, "box_depth_cm": 5, "price_eur": 19.90, "cost_eur": 10.00, "shelf_id": "R4-C2", "stock_quantity": 18},
        {"sku": "SKU018", "name": "Azul Summer Pavilion", "category": "Abstract", "box_width_cm": 26, "box_height_cm": 26, "box_depth_cm": 7, "price_eur": 39.90, "cost_eur": 22.00, "shelf_id": "R4-C3", "stock_quantity": 6},
        {"sku": "SKU019", "name": "Sushi Go!", "category": "Card Game", "box_width_cm": 10, "box_height_cm": 15, "box_depth_cm": 4, "price_eur": 14.90, "cost_eur": 7.00, "shelf_id": "R4-C4", "stock_quantity": 22},
        {"sku": "SKU020", "name": "Splendor", "category": "Strategy", "box_width_cm": 21, "box_height_cm": 27, "box_depth_cm": 7, "price_eur": 29.90, "cost_eur": 16.00, "shelf_id": "R4-C5", "stock_quantity": 9}
    ]
    
    inv_res = supabase.table("inventory").insert(games).execute()
    game_ids = [r['id'] for r in inv_res.data]
    
    print("--- Inserimento 30 Transazioni Storiche (Ultimi 3 giorni) ---")
    logs = []
    for _ in range(30):
        g_id = random.choice(game_ids)
        days_ago = random.randint(0, 3)
        created_at = (datetime.now() - timedelta(days=days_ago)).isoformat()
        logs.append({
            "inventory_id": g_id,
            "change_amount": -random.randint(1, 3),
            "reason": "SALE",
            "created_at": created_at
        })
    supabase.table("inventory_logs").insert(logs).execute()

    print("--- Inserimento 10 Prenotazioni (Passate e Future) ---")
    bookings = []
    for i in range(10):
        days_delta = i - 3 # Da -3 a +6 giorni
        booking_date = (datetime.now() + timedelta(days=days_delta)).strftime('%Y-%m-%d')
        bookings.append({
            "table_id": f"T{random.randint(1, 5)}",
            "customer_name": f"Cliente {i}",
            "num_people": random.randint(2, 6),
            "booking_date": booking_date,
            "start_time": "19:00",
            "end_time": "22:00"
        })
    supabase.table("table_bookings").insert(bookings).execute()

    print("--- DONE: Dataset di Test Popolato! ---")
    print("Suggerimento: Esegui 'python profit_density.py' per ricalcolare gli indici di analitica.")

if __name__ == "__main__":
    populate()
