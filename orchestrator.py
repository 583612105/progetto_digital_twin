import sys
import argparse
import subprocess
from datetime import datetime

# Importazioni ritardate dei moduli per evitare overhead se non chiamati
# In alternativa chiamiamo subprocess per isolamento processi

def run_script(script_name):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Esecuzione: {script_name}...")
    try:
        result = subprocess.run(["python", script_name], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"SUCCESS: {script_name} completato.")
            print(result.stdout)
        else:
            print(f"ERROR: {script_name} fallito con codice {result.returncode}.")
            print(result.stderr)
    except Exception as e:
        print(f"EXCEPTION eseguendo {script_name}: {e}")

def main():
    parser = argparse.ArgumentParser(description="BoardGame Milano - System Orchestrator")
    parser.add_argument("--hourly", action="store_true", help="Esegue Health Check")
    parser.add_argument("--daily", action="store_true", help="Esegue Occupancy Monitor e Analytics")
    parser.add_argument("--analytics", action="store_true", help="Ricalcola solo Densità di Profitto")
    parser.add_argument("--purchase", action="store_true", help="Genera suggerimenti acquisto")

    args = parser.parse_args()

    if args.hourly:
        run_script("health_check.py")

    if args.daily:
        run_script("occupancy_monitor.py")
        run_script("profit_density.py")
        run_script("purchase_advisor.py")

    if args.analytics:
        run_script("profit_density.py")

    if args.purchase:
        run_script("purchase_advisor.py")

    if not any(vars(args).values()):
        parser.print_help()

if __name__ == "__main__":
    main()
