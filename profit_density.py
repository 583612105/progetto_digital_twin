import os
from typing import List, Dict
from dotenv import load_dotenv
from supabase import create_client, Client
from pydantic import BaseModel

# Configurazione Ambiente
load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

class ProfitDensityResult(BaseModel):
    inventory_id: str
    profit_margin_eur: float
    box_area_cm2: float
    profit_density_index: float

def calculate_shelf_efficiency(game: Dict) -> ProfitDensityResult:
    """
    Logica del Sacchi: Margine / Area Occupata.
    """
    # 1. Calcolo Margine (Double Check: price - cost)
    price = float(game.get('price_eur', 0))
    cost = float(game.get('cost_eur', 0))
    margin = price - cost
    
    # 2. Calcolo Area (Footprint: Width * Depth)
    width = float(game.get('box_width_cm', 0))
    depth = float(game.get('box_depth_cm', 0))
    area = width * depth
    
    # 3. Calcolo Indice (Prevenzione divisione per zero)
    density_index = margin / area if area > 0 else 0
    
    return ProfitDensityResult(
        inventory_id=game['id'],
        profit_margin_eur=round(margin, 2),
        box_area_cm2=round(area, 2),
        profit_density_index=round(density_index, 4)
    )

def run_analytics():
    if not SUPABASE_URL or not SUPABASE_KEY:
        print("ERRORE: Credenziali Supabase mancanti.")
        return

    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    
    # Recupero dati inventario
    print("Recupero dati inventario...")
    response = supabase.table("inventory").select("id, name, price_eur, cost_eur, box_width_cm, box_depth_cm").execute()
    
    if not response.data:
        print("Nessun dato trovato in inventory.")
        return

    analytics_data = []
    print(f"Calcolo densità per {len(response.data)} giochi...")
    
    for game in response.data:
        try:
            result = calculate_shelf_efficiency(game)
            analytics_data.append(result.model_dump())
            print(f" - {game['name']}: {result.profit_density_index} €/cm2")
        except Exception as e:
            print(f" - Errore nel calcolo per {game.get('name', 'Unknown')}: {e}")

    # Salvataggio in Supabase
    if analytics_data:
        print("Salvataggio risultati in shelf_analytics...")
        save_response = supabase.table("shelf_analytics").insert(analytics_data).execute()
        if save_response.data:
            print("Analisi completata con successo.")

if __name__ == "__main__":
    run_analytics()
