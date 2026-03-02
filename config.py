"""
Centralized configuration for BoardGame Milano Digital Twin.
This file contains physical and business constants used across the system.
"""

# --- PHYSICAL STORE PARAMS ---
# Area of a standard gaming table in cm2 (e.g., 100cm x 200cm)
TABLE_AREA_CM2 = 20000.0

# Number of available tables in the store
TOTAL_TABLES = 5

# Estimated shelf volume capacity in cm3 (for saturation calculations)
SHELF_MAX_VOLUME_CM3 = 100000.0


# --- BUSINESS & LOGIC PARAMS ---
# Reorder threshold: suggested order if stock < velocity * multiplier
REORDER_THRESHOLD_MULTIPLIER = 1.5

# Reorder quantity: target stock based on velocity multiplier
TARGET_STOCK_VELOCITY_MULTIPLIER = 2.0

# Revenue per person for table sessions (€)
REV_PER_PERSON_ESTIMATE = 10.0


# --- UI & AESTHETICS ---
CHART_COLOR_POSITIVE = "#00ff7f"
CHART_COLOR_WARNING  = "#ffa500"
CHART_COLOR_CRITICAL = "#ff4b4b"
CHART_COLOR_PROJECTION = "#00bfff"
