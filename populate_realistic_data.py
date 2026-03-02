import os
import random
import sys
import subprocess
from datetime import datetime, timedelta
from dotenv import load_dotenv
from supabase import create_client, Client

# Configurazione Ambiente
load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

def populate_realistic():
    if not SUPABASE_URL or not SUPABASE_KEY:
        print("ERRORE: Credenziali Supabase mancanti nel file .env")
        return

    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    
    print("--- 🗑️ Resetting All Tables (Clean Start) ---")
    # Ordine per rispetto dei vincoli FK
    tables_to_clear = [
        "system_alerts",
        "shelf_analytics",
        "inventory_logs",
        "table_sessions",
        "table_bookings",
        "inventory"
    ]
    
    for table in tables_to_clear:
        try:
            # Eliminiamo tutto filtrando per un ID inesistente (hack per bypassare filtri obbligatori se presenti)
            supabase.table(table).delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()
            print(f"Svuotata tabella: {table}")
        except Exception as e:
            print(f"Avviso durante svuotamento {table}: {e}")

    print("\n--- 🧩 Inserimento 25 Giochi Realistici ---")
    games = [
        # Best Sellers
        {"sku": "BG001", "name": "Wingspan", "category": "Eurogame", "box_width_cm": 29.5, "box_height_cm": 29.5, "box_depth_cm": 7.5, "price_eur": 55.00, "cost_eur": 30.00, "shelf_id": "R1-C1", "stock_quantity": 8},
        {"sku": "BG002", "name": "Catan", "category": "Gateway", "box_width_cm": 29.5, "box_height_cm": 29.5, "box_depth_cm": 7.0, "price_eur": 45.00, "cost_eur": 22.00, "shelf_id": "R1-C2", "stock_quantity": 12},
        {"sku": "BG003", "name": "7 Wonders Duel", "category": "Card Game", "box_width_cm": 20.5, "box_height_cm": 20.5, "box_depth_cm": 5.0, "price_eur": 25.00, "cost_eur": 12.50, "shelf_id": "R1-C3", "stock_quantity": 15},
        {"sku": "BG004", "name": "Azul", "category": "Abstract", "box_width_cm": 26.0, "box_height_cm": 26.0, "box_depth_cm": 7.0, "price_eur": 40.00, "cost_eur": 20.00, "shelf_id": "R1-C4", "stock_quantity": 10},
        {"sku": "BG005", "name": "Carcassonne", "category": "Gateway", "box_width_cm": 27.5, "box_height_cm": 19.0, "box_depth_cm": 6.5, "price_eur": 35.00, "cost_eur": 18.00, "shelf_id": "R1-C5", "stock_quantity": 6},
        
        # Heavy Games (Cinghiali)
        {"sku": "BG006", "name": "Gloomhaven", "category": "Legacy", "box_width_cm": 41.2, "box_height_cm": 30.1, "box_depth_cm": 19.1, "price_eur": 140.00, "cost_eur": 85.00, "shelf_id": "R2-C1", "stock_quantity": 2},
        {"sku": "BG007", "name": "Terraforming Mars", "category": "Eurogame", "box_width_cm": 29.8, "box_height_cm": 29.8, "box_depth_cm": 7.1, "price_eur": 50.00, "cost_eur": 26.00, "shelf_id": "R2-C2", "stock_quantity": 4},
        {"sku": "BG008", "name": "Scythe", "category": "Eurogame", "box_width_cm": 30.0, "box_height_cm": 36.5, "box_depth_cm": 10.0, "price_eur": 80.00, "cost_eur": 45.00, "shelf_id": "R2-C3", "stock_quantity": 3},
        {"sku": "BG009", "name": "Spirit Island", "category": "Cooperative", "box_width_cm": 29.5, "box_height_cm": 29.5, "box_depth_cm": 7.5, "price_eur": 75.00, "cost_eur": 40.00, "shelf_id": "R2-C4", "stock_quantity": 5},
        {"sku": "BG010", "name": "Twilight Imperium 4th Ed", "category": "Strategy", "box_width_cm": 44.0, "box_height_cm": 30.0, "box_depth_cm": 14.0, "price_eur": 150.00, "cost_eur": 90.00, "shelf_id": "R2-C5", "stock_quantity": 1},
        
        # Small/Party Games
        {"sku": "BG011", "name": "Exploding Kittens", "category": "Party", "box_width_cm": 16.2, "box_height_cm": 11.2, "box_depth_cm": 3.8, "price_eur": 20.00, "cost_eur": 9.00, "shelf_id": "R3-C1", "stock_quantity": 25},
        {"sku": "BG012", "name": "Dobble", "category": "Party", "box_width_cm": 13.0, "box_height_cm": 13.0, "box_depth_cm": 7.5, "price_eur": 15.00, "cost_eur": 6.50, "shelf_id": "R3-C2", "stock_quantity": 40},
        {"sku": "BG013", "name": "The Crew", "category": "Card Game", "box_width_cm": 18.0, "box_height_cm": 13.0, "box_depth_cm": 4.0, "price_eur": 15.00, "cost_eur": 7.50, "shelf_id": "R3-C3", "stock_quantity": 18},
        {"sku": "BG014", "name": "Skull", "category": "Party", "box_width_cm": 13.5, "box_height_cm": 13.5, "box_depth_cm": 5.0, "price_eur": 20.00, "cost_eur": 10.00, "shelf_id": "R3-C4", "stock_quantity": 12},
        {"sku": "BG015", "name": "Sushi Go!", "category": "Card Game", "box_width_cm": 10.5, "box_height_cm": 15.0, "box_depth_cm": 4.0, "price_eur": 15.00, "cost_eur": 7.00, "shelf_id": "R3-C5", "stock_quantity": 30},

        # Mixed Strategy
        {"sku": "BG016", "name": "Root", "category": "War Game", "box_width_cm": 29.0, "box_height_cm": 22.5, "box_depth_cm": 7.5, "price_eur": 50.00, "cost_eur": 28.00, "shelf_id": "R4-C1", "stock_quantity": 4},
        {"sku": "BG017", "name": "Everdell", "category": "Eurogame", "box_width_cm": 29.7, "box_height_cm": 29.7, "box_depth_cm": 7.1, "price_eur": 65.00, "cost_eur": 35.00, "shelf_id": "R4-C2", "stock_quantity": 6},
        {"sku": "BG018", "name": "The Quacks of Quedlinburg", "category": "Push-Your-Luck", "box_width_cm": 29.5, "box_height_cm": 29.5, "box_depth_cm": 7.5, "price_eur": 45.00, "cost_eur": 23.00, "shelf_id": "R4-C3", "stock_quantity": 7},
        {"sku": "BG019", "name": "Cascaidia", "category": "Abstract", "box_width_cm": 24.0, "box_height_cm": 24.0, "box_depth_cm": 7.0, "price_eur": 35.00, "cost_eur": 17.50, "shelf_id": "R4-C4", "stock_quantity": 9},
        {"sku": "BG020", "name": "MicroMacro: Crime City", "category": "Detective", "box_width_cm": 27.5, "box_height_cm": 19.5, "box_depth_cm": 4.0, "price_eur": 25.00, "cost_eur": 13.00, "shelf_id": "R4-C5", "stock_quantity": 11}
    ]
    
    inv_res = supabase.table("inventory").insert(games).execute()
    game_data = inv_res.data
    game_ids = [r['id'] for r in game_data]
    
    print(f"Inseriti {len(game_data)} giochi.")

    print("\n--- 📈 Inserimento 60 Log di Vendita (Ultimi 10 giorni) ---")
    logs = []
    for _ in range(60):
        g_id = random.choice(game_ids)
        # Distribuzione temporale realistica
        days_ago = random.choices(range(10), weights=[10, 15, 20, 15, 10, 8, 7, 6, 5, 4])[0]
        hour = random.randint(18, 23) if random.random() > 0.3 else random.randint(0, 2)
        create_dt = datetime.now() - timedelta(days=days_ago)
        create_dt = create_dt.replace(hour=hour, minute=random.randint(0, 59))
        
        logs.append({
            "inventory_id": g_id,
            "change_amount": -random.randint(1, 4),
            "reason": "SALE",
            "created_at": create_dt.isoformat()
        })
    supabase.table("inventory_logs").insert(logs).execute()
    print("Inseriti 60 log di vendita.")

    print("\n--- 📅 Inserimento 15 Prenotazioni Tavoli ---")
    bookings = []
    names = ["Marco", "Giulia", "Luca", "Elena", "Francesco", "Sofia", "Alessandro", "Chiara", "Matteo", "Martina"]
    for i in range(15):
        days_delta = i - 5 # Mix di passate e future
        booking_date = (datetime.now() + timedelta(days=days_delta)).strftime('%Y-%m-%d')
        bookings.append({
            "table_id": f"T{random.randint(1, 5)}",
            "customer_name": f"{random.choice(names)} {chr(65+i)}",
            "num_people": random.randint(2, 6),
            "booking_date": booking_date,
            "start_time": "19:00",
            "end_time": "22:00",
            "status": "confirmed" if days_delta >= 0 else "attended"
        })
    supabase.table("table_bookings").insert(bookings).execute()
    print("Inserite 15 prenotazioni.")

    print("\n--- 🕹️ Inserimento Sessioni Tavoli (3 Completate, 2 Attive) ---")
    # Completate
    completed_sessions = []
    for i in range(3):
        start = datetime.now() - timedelta(hours=random.randint(4, 24))
        end = start + timedelta(hours=random.randint(2, 4))
        completed_sessions.append({
            "table_id": f"T{i+1}",
            "players_count": random.randint(2, 5),
            "start_time": start.isoformat(),
            "end_time": end.isoformat(),
            "revenue_generated": random.randint(20, 80),
            "status": "COMPLETED"
        })
    supabase.table("table_sessions").insert(completed_sessions).execute()
    
    # Attive
    active_sessions = []
    for i in range(2):
        start = datetime.now() - timedelta(minutes=random.randint(10, 120))
        active_sessions.append({
            "table_id": f"T{i+4}",
            "players_count": random.randint(2, 4),
            "start_time": start.isoformat(),
            "status": "ACTIVE"
        })
    supabase.table("table_sessions").insert(active_sessions).execute()
    print("Inserite 5 sessioni.")

    print("\n--- 🚨 Inserimento Alert di Sistema ---")
    alerts = [
        {"severity": "CRITICAL", "alert_type": "SYSTEM_OFFLINE", "details": {"message": "Nessuna vendita rilevata nelle ultime 163 ore", "last_update": "2026-02-23"}},
        {"severity": "WARNING", "alert_type": "LOW_STOCK", "details": {"sku": "BG001", "name": "Wingspan", "current": 2}},
        {"severity": "INFO", "alert_type": "MAINTENANCE", "details": {"task": "Backup database completato"}},
        {"severity": "WARNING", "alert_type": "CAPACITY_REACHED", "details": {"shelf": "R2", "utilization": "92%"}}
    ]
    supabase.table("system_alerts").insert(alerts).execute()
    print("Inseriti 4 alert.")

    print("\n--- 🚀 Ricalcolo Analitiche (Profit Density) ---")
    try:
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"
        subprocess.run([sys.executable, "profit_density.py"], check=True, env=env)
        print("Analitiche ricalcolate con successo!")
    except Exception as e:
        print(f"Errore durante il ricalcolo analitiche: {e}")

    print("\n✅ DONE: Dataset realistico popolato con successo!")

if __name__ == "__main__":
    populate_realistic()
