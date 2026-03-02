import os
import asyncio
from dotenv import load_dotenv
from supabase import create_client, Client
from pydantic import BaseModel, Field
from typing import Optional

# Load environment variables
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    print("ERRORE: SUPABASE_URL e SUPABASE_KEY devono essere impostati nel file .env")
    exit(1)

# Pydantic model for validation (as per development standards)
class InventoryItem(BaseModel):
    sku: str
    name: str
    category: str
    box_width_cm: float
    box_height_cm: float
    box_depth_cm: float
    price_eur: float
    cost_eur: float  # Aggiunto per calcolo densità
    stock_quantity: int = 0
    shelf_id: str = "R1-C1" # Aggiunto per heatmap

async def verify_connection():
    """
    Verifica la connessione a Supabase e inserisce dei giochi di test.
    """
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    
    print("--- Test Connessione & Popolamento BoardGame Milano ---")
    
    # Lista di giochi per popolare la heatmap
    test_games = [
        InventoryItem(
            sku="8054754860001",
            name="Terraforming Mars",
            category="Eurogame",
            box_width_cm=29.5,
            box_height_cm=29.5,
            box_depth_cm=7.0,
            price_eur=49.90,
            cost_eur=25.00,
            stock_quantity=5,
            shelf_id="R1-C1"
        ),
        InventoryItem(
            sku="8054754860002",
            name="Catan",
            category="Classico",
            box_width_cm=29.5,
            box_height_cm=29.5,
            box_depth_cm=7.5,
            price_eur=35.00,
            cost_eur=18.00,
            stock_quantity=10,
            shelf_id="R1-C2"
        ),
        InventoryItem(
            sku="8054754860003",
            name="Wingspan",
            category="Engine Building",
            box_width_cm=29.5,
            box_height_cm=29.5,
            box_depth_cm=7.5,
            price_eur=55.00,
            cost_eur=30.00,
            stock_quantity=3,
            shelf_id="R2-C1"
        )
    ]
    
    for game in test_games:
        try:
            print(f"Inserimento gioco: {game.name}...")
            response = supabase.table("inventory").upsert(game.model_dump()).execute()
            print(f"SUCCESSO: {game.name} pronto.")
        except Exception as e:
            print(f"ERRORE per {game.name}: {e}")


if __name__ == "__main__":
    asyncio.run(verify_connection())
