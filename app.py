import streamlit as st
import sqlite3
import pandas as pd
import datetime
import time

# Configurazione pagina per resa ottimale su smartphone
st.set_page_config(page_title="Workout Tracker", page_icon="🏋️", layout="centered")

st.title("🏋️ Workout Tracker")

def get_connection():
    return sqlite3.connect("workout_tracker.db")

# Caricamento esercizi per la scheda attiva
conn = get_connection()
df = pd.read_sql_query('''
    SELECT we.id as we_id, e.name as ex_name, we.sets_target, we.reps_target, 
           we.rest_seconds, e.safety_notes, we.rpe_target, we.progression_rule
    FROM workout_exercises we
    JOIN exercises e ON we.exercise_id = e.id
    JOIN workout_days wd ON we.workout_day_id = wd.id
    WHERE wd.day_name = 'Giorno 1 - Total Body'
    ORDER BY we.order_index
''', conn)
conn.close()

if df.empty:
    st.error("Nessun esercizio trovato nel database.")
else:
    # Selezione dell'esercizio corrente
    ex_names = df['ex_name'].tolist()
    selected_ex = st.selectbox("Seleziona Esercizio", ex_names)
    
    row = df[df['ex_name'] == selected_ex].iloc[0]
    
    st.header(f"🏋️ {row['ex_name']}")
    
    # 1. Box Progressione
    if row['progression_rule']:
        st.info(f"📈 **Progressione Settimanale:** {row['progression_rule']}")
        
    # 2. Alert Sicurezza e Prevenzione (Box Rosso)
    if row['safety_notes']:
        st.error(f"🛑 **ALERT SICUREZZA:** {row['safety_notes']}")
        
    # 3. Indicatore Metriche & RPE Target
    col1, col2, col3 = st.columns(3)
    col1.metric("Serie x Rep", f"{row['sets_target']} x {row['reps_target']}")
    col2.metric("RPE Target", f"🎯 {row['rpe_target']}")
    col3.metric("Recupero", f"⏱️ {row['rest_seconds']}s")
    
    st.divider()
    
    # 4. Form Registrazione Set
    st.subheader("📝 Registra Set Effettuato")
    
    col_s1, col_s2 = st.columns(2)
    with col_s1:
        set_num = st.number_input("Set N°", min_value=1, max_value=int(row['sets_target']), value=1)
        actual_reps = st.text_input("Rep / Sec Effettivi", value=str(row['reps_target']))
    with col_s2:
        weight = st.number_input("Peso Usato (kg)", min_value=0.0, step=0.5, value=0.0)
        actual_rpe = st.slider("RPE Percepito", min_value=1, max_value=10, value=int(row['rpe_target']))
    
    if st.button("💾 Salva Dati Set", use_container_width=True):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO workout_logs (workout_exercise_id, log_date, set_number, actual_reps, weight_used, rpe_actual)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (int(row['we_id']), str(datetime.date.today()), int(set_num), str(actual_reps), float(weight), int(actual_rpe)))
        conn.commit()
        conn.close()
        st.success(f"Set {set_num} registrato nel database!")
        
    st.divider()
    
    # 5. Timer di Recupero Interattivo
    if st.button("⏱️ Avvia Cronometro Recupero", use_container_width=True):
        timer_box = st.empty()
        for t in range(int(row['rest_seconds']), 0, -1):
            timer_box.metric("Tempo rimanente", f"{t} s")
            time.sleep(1)
        timer_box.success("🔥 Tempo di recupero terminato! Passa al set successivo.")
