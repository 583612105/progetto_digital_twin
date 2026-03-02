import os
import sys
import streamlit as st
import pandas as pd
import plotly.express as px
import subprocess
import requests
from dotenv import load_dotenv
from supabase import create_client, Client
from config import (
    SHELF_MAX_VOLUME_CM3,
    TOTAL_TABLES,
    REV_PER_PERSON_ESTIMATE,
    TABLE_AREA_CM2,
    CHART_COLOR_POSITIVE,
    CHART_COLOR_WARNING,
    CHART_COLOR_CRITICAL
)

# Configurazione Ambiente
load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
N8N_MARKETING_WEBHOOK = os.getenv("N8N_MARKETING_WEBHOOK")
N8N_ANOMALY_WEBHOOK   = os.getenv("N8N_ANOMALY_WEBHOOK")
N8N_PURCHASE_WEBHOOK  = os.getenv("N8N_PURCHASE_WEBHOOK")

# ---------------------------------------------------------------------------
# Utility: chiama un webhook n8n e restituisce True/False
# ---------------------------------------------------------------------------
def trigger_webhook(url: str, payload: dict, label: str) -> bool:
    """Invia una richiesta POST al webhook n8n specificato."""
    if not url:
        st.error(f"⚠️ URL webhook '{label}' non impostato nel file .env")
        return False
    try:
        resp = requests.post(url, json=payload, timeout=10)
        if resp.status_code == 200:
            st.success(f"✅ Workflow **{label}** avviato con successo!")
            return True
        else:
            st.error(f"❌ Errore HTTP {resp.status_code} – {resp.text}")
            return False
    except requests.exceptions.ConnectionError:
        st.error(f"❌ Impossibile contattare n8n. Assicurati che sia avviato su {url}")
        return False
    except Exception as e:
        st.error(f"❌ Errore imprevisto: {e}")
        return False

def get_data():
    if not SUPABASE_URL or not SUPABASE_KEY:
        st.error("Credenziali Supabase mancanti nel file .env")
        return None, None, None, None, None
        
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    
    # Query: Uniamo inventory, analytics, bookings, sessions e logs
    inv = supabase.table("inventory").select("id, name, shelf_id, sku, stock_quantity, price_eur, cost_eur, box_width_cm, box_height_cm, box_depth_cm").execute()
    ana = supabase.table("shelf_analytics").select("inventory_id, profit_density_index").execute()
    book = supabase.table("table_bookings").select("*").execute()
    sessions = supabase.table("table_sessions").select("*").eq("status", "ACTIVE").execute()
    
    # Recupero logs per velocità (ultimi 7 giorni)
    seven_days_ago = (pd.Timestamp.now(tz='UTC') - pd.Timedelta(days=7)).isoformat()
    logs = supabase.table("inventory_logs").select("inventory_id, change_amount").eq("reason", "SALE").gte("created_at", seven_days_ago).execute()
    
    df_inv = pd.DataFrame(inv.data) if inv.data else pd.DataFrame()
    df_ana = pd.DataFrame(ana.data) if ana.data else pd.DataFrame()
    df_book = pd.DataFrame(book.data) if book.data else pd.DataFrame()
    df_sessions = pd.DataFrame(sessions.data) if sessions.data else pd.DataFrame()
    df_logs = pd.DataFrame(logs.data) if logs.data else pd.DataFrame()
    
    # --- FIX DUPLICATI: Prendiamo solo l'ultima analisi per ogni gioco ---
    if not df_ana.empty:
        # Se shelf_analytics ha calculated_at, lo usiamo per ordinare. 
        # Altrimenti drop_duplicates mantiene il primo record trovato.
        if 'calculated_at' in df_ana.columns:
            df_ana = df_ana.sort_values('calculated_at').drop_duplicates('inventory_id', keep='last')
        else:
            df_ana = df_ana.drop_duplicates('inventory_id', keep='last')

    # Merge dei dati
    if not df_inv.empty and not df_ana.empty:
        df = pd.merge(df_inv, df_ana, left_on="id", right_on="inventory_id")
    elif not df_inv.empty:
        # Fallback: se non c'è ancora analisi, mostriamo i dati base ma con indice zero
        df = df_inv.copy()
        df['profit_density_index'] = 0.0
    else:
        df = pd.DataFrame() 
        
    return df, df_book, df_sessions, df_logs, supabase

def parse_shelf_position(shelf_id):
    """
    Esempio di logica: Converte 'R1-C1' in (1, 1).
    Ritorna (0, 0) come fallback.
    """
    try:
        if '-' in shelf_id:
            parts = shelf_id.replace('R', '').replace('C', '').split('-')
            return int(parts[0]), int(parts[1])
    except:
        pass
    return 0, 0

# UI Dashboard
st.set_page_config(page_title="BoardGame Milano - Digital Twin", layout="wide")

# 🎨 Design System: BoardGame Milano Premium
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');
    
    html, body, [class*="css"]  {
        font-family: 'Outfit', sans-serif;
    }
    
    .stApp {
        background: radial-gradient(circle at top left, #1e1e2f, #121212);
    }
    
    /* Glassmorphism Card style */
    .glass-card {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        padding: 20px;
        margin-bottom: 20px;
        transition: transform 0.3s ease;
    }
    .glass-card:hover {
        transform: translateY(-5px);
        border: 1px solid rgba(0, 255, 127, 0.3);
    }
    
    /* Metrics Styling */
    .metric-value {
        font-size: 2.2rem;
        font-weight: 700;
        color: #00ff7f;
        margin: 5px 0;
    }
    .metric-label {
        font-size: 0.9rem;
        color: #b0b0b0;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    /* Custom Headers */
    h1, h2, h3 {
        color: #ffffff !important;
        font-weight: 700 !important;
    }
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background-color: transparent;
    }

    .stTabs [data-baseweb="tab"] {
        background-color: rgba(255,255,255,0.03);
        border-radius: 10px 10px 0px 0px;
        color: #888;
        padding: 0 20px;
        transition: all 0.2s;
    }

    .stTabs [aria-selected="true"] {
        background-color: rgba(0, 255, 127, 0.1) !important;
        color: #00ff7f !important;
        border-bottom: 3px solid #00ff7f !important;
    }
    
    /* Button Premium Style */
    .stButton > button {
        background: linear-gradient(135deg, #00ff7f 0%, #00bfff 100%);
        color: #121212 !important;
        font-weight: 700;
        border-radius: 12px;
        border: none;
        padding: 10px 25px !important;
        transition: all 0.3s;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .stButton > button:hover {
        box-shadow: 0 5px 20px rgba(0, 255, 127, 0.5);
        transform: scale(1.05);
    }
</style>
""", unsafe_allow_html=True)

st.title("🧩 BoardGame Milano: Store Intelligence")

# Auto-Refresh Logic (ogni 60 secondi)
import time
if "last_refresh" not in st.session_state:
    st.session_state.last_refresh = time.time()

if time.time() - st.session_state.last_refresh > 60:
    st.session_state.last_refresh = time.time()
    st.rerun()

df, df_book, df_sessions, df_logs, supabase = get_data()

tab0, tab1, tab2, tab3, tab4 = st.tabs(["🚦 Vista Operativa", "🗺 Mappa & Analitica", "📈 Optimization Report", "🎲 Sessioni Tavoli", "⚙️ Configurazione"])

with tab0:
    st.markdown("### ⚡ Monitoraggio Real-Time")
    
    if not df.empty:
        # 1. Calcoli KPI
        total_vol_cap = TOTAL_TABLES * SHELF_MAX_VOLUME_CM3
        df['box_vol'] = df['box_width_cm'] * df['box_height_cm'] * df['box_depth_cm']
        occupied_vol = (df['box_vol'] * df['stock_quantity']).sum()
        warehouse_satur = (occupied_vol / total_vol_cap) * 100
        free_tables = TOTAL_TABLES - len(df_sessions)
        
        velocity_map = df_logs.groupby('inventory_id')['change_amount'].apply(lambda x: x.abs().sum()).to_dict() if not df_logs.empty else {}
        reorder_alerts = 0
        for _, row in df.iterrows():
            v = velocity_map.get(row['id'], 0)
            if row['stock_quantity'] < v * 1.5:
                reorder_alerts += 1

        # Visualizzazione KPI con Glass Cards
        kpi1, kpi2, kpi3 = st.columns(3)
        
        with kpi1:
            color = CHART_COLOR_POSITIVE if warehouse_satur < 80 else (CHART_COLOR_WARNING if warehouse_satur < 90 else CHART_COLOR_CRITICAL)
            st.markdown(f"""
            <div class='glass-card'>
                <div class='metric-label'>📦 Stato Magazzino</div>
                <div class='metric-value' style='color:{color}'>{warehouse_satur:.1f}%</div>
                <div style='height:4px;width:100%;background-color:rgba(255,255,255,0.1);border-radius:2px'>
                    <div style='height:4px;width:{min(warehouse_satur, 100)}%;background-color:{color};border-radius:2px'></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
        with kpi2:
            color = CHART_COLOR_POSITIVE if free_tables > 1 else CHART_COLOR_CRITICAL
            st.markdown(f"""
            <div class='glass-card'>
                <div class='metric-label'>🎲 Tavoli Liberi</div>
                <div class='metric-value' style='color:{color}'>{free_tables}/{TOTAL_TABLES}</div>
                <div style='font-size: 0.8rem; color: #888;'>Pronti per nuove sessioni</div>
            </div>
            """, unsafe_allow_html=True)

        with kpi3:
            color = CHART_COLOR_CRITICAL if reorder_alerts > 0 else CHART_COLOR_POSITIVE
            st.markdown(f"""
            <div class='glass-card'>
                <div class='metric-label'>⚠️ Giochi Critici</div>
                <div class='metric-value' style='color:{color}'>{reorder_alerts}</div>
                <div style='font-size: 0.8rem; color: #888;'>Richiesto riordino stock</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")
        
        # 2. Ricerca Rapida Posizione
        col_search1, col_search2 = st.columns([2, 1])
        with col_search1:
            st.subheader("🔍 Localizza Prodotto")
            search_query = st.text_input("Cerca Prodotto", placeholder="Cerca gioco o SKU...", label_visibility="collapsed")
        
        if search_query:
            results = df[df['name'].str.contains(search_query, case=False) | df['sku'].str.contains(search_query)]
            if not results.empty:
                for _, res in results.iterrows():
                    st.success(f"📍 **{res['name']}** si trova nello **Scaffale {res['shelf_id']}** (Stock: {int(res['stock_quantity'])})")
            else:
                st.error("Nessun gioco trovato.")

        st.caption(f"Sync: {pd.Timestamp.now().strftime('%H:%M:%S')}")

with tab1:
    if not df.empty:
        st.markdown("### 📊 Performance Mapping")
        st.markdown("*Visualizzazione dell'efficienza spaziale basata sulla Densità di Profitto (€/cm²)*")
        
        # 1. Mappatura su griglia
        df['row'], df['col'] = zip(*df['shelf_id'].apply(parse_shelf_position))
        pivot_df = df.pivot_table(index='row', columns='col', values='profit_density_index', aggfunc='mean').fillna(0)

        # 2. Visualizzazione con Plotly Premium
        fig = px.imshow(
            pivot_df,
            labels=dict(x="Corridoio", y="Scaffale", color="Yield (€/cm²)"),
            x=pivot_df.columns,
            y=pivot_df.index,
            color_continuous_scale=[[0, CHART_COLOR_CRITICAL], [0.5, CHART_COLOR_WARNING], [1, CHART_COLOR_POSITIVE]],
            aspect="auto"
        )
        
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color="#ffffff",
            margin=dict(l=20, r=20, t=40, b=20),
            coloraxis_colorbar=dict(title="Profit Yield")
        )
        
        st.plotly_chart(fig, width='stretch')

with tab2:
    if not df.empty:
        st.markdown("### 🏢 Analisi Strategica Spazi")
        st.info("💡 Questo report confronta il rendimento dei giochi meno performanti con la resa potenziale di un nuovo tavolo.")
        
        # 1. Calcolo Rendimento Medio Tavoli
        if not df_book.empty:
            avg_people = df_book['num_people'].mean()
            table_yield = (avg_people * REV_PER_PERSON_ESTIMATE) / TABLE_AREA_CM2
        else:
            table_yield = 0.005 # Fallback
            
        # 2. Confronto Visivo
        bottom_games = df.sort_values(by="profit_density_index").head(5)
        
        comparison_data = []
        for _, row in bottom_games.iterrows():
            comparison_data.append({"Oggetto": row['name'], "Rendimento": row['profit_density_index'], "Tipo": "Giochi Critici"})
        
        comparison_data.append({"Oggetto": "AREA TAVOLO", "Rendimento": table_yield, "Tipo": "Proiezione Business"})
        
        df_comp = pd.DataFrame(comparison_data)
        
        fig_comp = px.bar(
            df_comp, 
            x="Oggetto", 
            y="Rendimento", 
            color="Tipo",
            color_discrete_map={"Giochi Critici": CHART_COLOR_CRITICAL, "Proiezione Business": CHART_COLOR_POSITIVE},
            template="plotly_dark",
            barmode="group"
        )
        
        fig_comp.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(t=10)
        )
        
        st.plotly_chart(fig_comp, width='stretch')
        
        # 3. Raccomandazione Automatica
        st.markdown("#### 💡 AI Business Insights")
        worst_game = bottom_games.iloc[0]
        if table_yield > worst_game['profit_density_index'] * 1.2:
            st.warning(f"**CONSIGLIO ESECUTIVO:** Lo spazio occupato da `{worst_game['name']}` sta rendendo poco (`{worst_game['profit_density_index']:.4f} €/cm²`). Convertire quest'area in un nuovo tavolo porterebbe un incremento di resa stimato del **+{(table_yield/worst_game['profit_density_index']-1)*100:.0f}%**.")
        else:
            st.success("✨ **LAYOUT OTTIMIZZATO:** I tuoi giochi migliori stanno rendendo più di quanto renderebbe un nuovo tavolo.")

with tab3:
    st.markdown("### 🎮 Live Session Manager")
    
    if supabase is not None:
        # Form per iniziare una sessione
        with st.expander("🚀 Nuova Sessione di Gioco"):
            t_id = st.selectbox("ID Tavolo", ["T1", "T2", "T3", "T4", "T5"])
            p_count = st.number_input("Giocatori", min_value=1, value=2)
            if st.button("Avvia Sessione"):
                supabase.table("table_sessions").insert({
                    "table_id": t_id, "players_count": p_count, "status": "ACTIVE"
                }).execute()
                st.success(f"Tavolo {t_id} attivato!")
                st.rerun()

        # Visualizzazione sessioni attive
        st.markdown("#### ⏳ Tavoli Occupati")
        if not df_sessions.empty:
            for _, sess in df_sessions.iterrows():
                with st.container():
                    st.markdown(f"""
                    <div class='glass-card' style='padding: 15px; margin-bottom: 10px;'>
                        <div style='display: flex; justify-content: space-between; align-items: center;'>
                            <div style='color:#00ff7f; font-weight:700;'>🕹️ TAVOLO {sess['table_id']}</div>
                            <div style='color:#888; font-size:0.8rem;'>Iniziata: {pd.to_datetime(sess['start_time']).strftime('%H:%M')}</div>
                        </div>
                        <div style='font-size:0.9rem; margin: 10px 0;'>Giocatori: {sess['players_count']}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    col_s2, col_s3 = st.columns([3, 1])
                    with col_s2:
                        rev = st.number_input(f"Incasso (€) - {sess['table_id']}", min_value=0.0, step=0.5, key=f"rev_{sess['id']}")
                    with col_s3:
                        if st.button("Chiudi", key=f"end_{sess['id']}"):
                            end_time = pd.Timestamp.now(tz='UTC')
                            start_time = pd.to_datetime(sess['start_time'])
                            duration_hours = max((end_time - start_time).total_seconds() / 3600, 0.1)
                            
                            hourly_yield = rev / (TABLE_AREA_CM2 * duration_hours)
                            
                            supabase.table("table_sessions").update({
                                "end_time": end_time.isoformat(),
                                "revenue_generated": rev,
                                "status": "COMPLETED"
                            }).eq("id", sess['id']).execute()
                            
                            st.info(f"Sessione Chiusa. Resa: `{hourly_yield:.6f} €/cm²`.")
                            st.rerun()
        else:
            st.info("Nessuna sessione attiva.")

with tab4:
    st.markdown("### ⚙️ Centro di Controllo")
    st.caption("Strumenti di manutenzione e diagnostica")
    
    col_c1, col_c2 = st.columns(2)
    
    with col_c1:
        st.markdown("<div class='glass-card'><div class='metric-label'>🛠️ Orchestrazione</div>", unsafe_allow_html=True)
        if st.button("📊 Ricalcoli Analitiche"):
            env = os.environ.copy(); env["PYTHONIOENCODING"] = "utf-8"
            result = subprocess.run([sys.executable, "profit_density.py"], capture_output=True, text=True, encoding='utf-8', env=env)
            st.code(result.stdout)
        
        if st.button("🛒 Suggerimenti Acquisto"):
            with st.spinner("Generazione resoconto e invio a Telegram..."):
                env = os.environ.copy(); env["PYTHONIOENCODING"] = "utf-8"
                result = subprocess.run([sys.executable, "purchase_advisor.py"], capture_output=True, text=True, encoding='utf-8', env=env)
                if "SUCCESS" in result.stdout:
                    st.success("✅ Resoconto inviato con successo al Purchase Manager su Telegram!")
                else:
                    st.error("❌ Errore durante l'invio del resoconto. Controlla i log.")
                    with st.expander("Dettagli Errore"):
                        st.code(result.stdout + "\n" + result.stderr)
        st.markdown("</div>", unsafe_allow_html=True)

    with col_c2:
        st.markdown("<div class='glass-card'><div class='metric-label'>💓 Watchdog</div>", unsafe_allow_html=True)
        if st.button("🔍 Test Integrità"):
            env = os.environ.copy(); env["PYTHONIOENCODING"] = "utf-8"
            result = subprocess.run([sys.executable, "health_check.py"], capture_output=True, text=True, encoding='utf-8', env=env)
            st.code(result.stdout)
        st.markdown(f"<div style='margin-top:20px; font-size:0.8rem; color:#888;'>📡 Supabase: <b>ACTIVE</b></div></div>", unsafe_allow_html=True)

    # -----------------------------------------------------------------
    # Sezione n8n Workflow Launcher
    # -----------------------------------------------------------------
    st.markdown("---")
    st.markdown("### 🤖 n8n Workflow Launcher")
    st.caption("Attiva i workflow n8n direttamente dalla dashboard")

    n8n_col1, n8n_col2 = st.columns(2)

    # ---- Marketing Engine ----------------------------------------
    with n8n_col1:
        st.markdown("<div class='glass-card'><div class='metric-label'>🎯 Marketing Engine</div>", unsafe_allow_html=True)
        st.caption("Invia promozione ai clienti fedeli in caso di bassa occupazione.")
        marketing_store   = st.selectbox("Store / Area", ["R1", "R2", "R3", "R4"], key="mkt_store")
        marketing_code    = st.text_input("Codice sconto", value="SPRING20", key="mkt_code")
        marketing_message = st.text_area(
            "Anteprima messaggio",
            value=f"🎲 C'è ancora posto per domani! Usa il codice {{marketing_code}} per uno sconto del 20% sul tavolo.",
            height=80,
            key="mkt_msg",
            disabled=True,
        )
        if st.button("🚀 Avvia Campagna Marketing", key="btn_marketing"):
            trigger_webhook(
                N8N_MARKETING_WEBHOOK,
                {
                    "tag": "LOW_OCCUPANCY",
                    "store_id": marketing_store,
                    "suggested_discount_code": marketing_code,
                },
                "Marketing Engine",
            )
        st.markdown("</div>", unsafe_allow_html=True)

    # ---- Alert Manager -------------------------------------------
    with n8n_col2:
        st.markdown("<div class='glass-card'><div class='metric-label'>🚨 Alert Manager</div>", unsafe_allow_html=True)
        st.caption("Invia un alert critico via Telegram.")
        alert_severity = st.selectbox("Severità", ["CRITICAL", "WARNING", "INFO"], key="alrt_sev")
        alert_type     = st.text_input("Tipo alert", value="SYSTEM_OFFLINE", key="alrt_type")
        alert_details  = st.text_area("Dettagli", value="Verifica manuale richiesta.", height=80, key="alrt_detail")
        if st.button("📢 Invia Alert", key="btn_alert"):
            trigger_webhook(
                N8N_ANOMALY_WEBHOOK,
                {
                    "severity": alert_severity,
                    "alert_type": alert_type,
                    "details": alert_details,
                },
                "Alert Manager",
            )
        st.markdown("</div>", unsafe_allow_html=True)

# Sidebar
st.sidebar.markdown(f"""
<div style='text-align:center; padding: 20px 0;'>
    <h2 style='color:#00ff7f !important; margin:0;'>MILANO</h2>
    <div style='color:#888; letter-spacing:4px;'>BOARDGAME</div>
    <div style='margin-top:10px; font-size:0.7rem; color:#555;'>DIGITAL TWIN v2.0</div>
</div>
""", unsafe_allow_html=True)

if supabase and not df.empty:
    with st.sidebar.expander("🛠 Audit Fisico"):
        selected_game_name = st.selectbox("Gioco", df['name'].unique())
        game_data = df[df['name'] == selected_game_name].iloc[0]
        new_qty = st.number_input("Quantità Reale", value=int(game_data['stock_quantity']))
        if st.button("Allinea"):
            diff = new_qty - int(game_data['stock_quantity'])
            supabase.table("inventory").update({"stock_quantity": new_qty}).eq("id", game_data['id']).execute()
            supabase.table("inventory_logs").insert({"inventory_id": game_data['id'], "change_amount": diff, "reason": "ADJUSTMENT"}).execute()
            st.success("Allineato!")
            st.rerun()
