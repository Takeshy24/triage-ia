"""
Dashboard Operacional - Monitoreo en tiempo real de triajes
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import (
    obtener_dashboard_operacional,
    df_a_csv_bytes,
)

# ── Verificación de autenticación ──────────────────────────────────────────────
if 'authenticated' not in st.session_state or not st.session_state['authenticated']:
    st.warning("⚠️ Acceso denegado. Por favor, inicie sesión en la página principal.")
    st.stop()

# ── Helpers de datos demo ──────────────────────────────────────────────────────
def _demo_metricas():
    return {
        'total_triages': 47,
        'criticos': 3,
        'altos': 5,
        'moderados': 18,
        'bajos': 21,
        'pendientes': 5,
        'tiempo_promedio': 6.5,
    }

def _demo_ultimos_triajes():
    return [
        {'id_triaje': 1047, 'paciente': 'Ana García',     'nivel_urgencia': 'alto',     'estado': 'pendiente',  'created_at': '14:32', 'atendido_por': 'Dr. García'},
        {'id_triaje': 1046, 'paciente': 'Carlos Ruiz',    'nivel_urgencia': 'critico',  'estado': 'pendiente',  'created_at': '14:28', 'atendido_por': 'Enf. López'},
        {'id_triaje': 1045, 'paciente': 'María López',    'nivel_urgencia': 'moderado', 'estado': 'completado', 'created_at': '14:15', 'atendido_por': 'Dr. Martínez'},
        {'id_triaje': 1044, 'paciente': 'José Martínez',  'nivel_urgencia': 'bajo',     'estado': 'completado', 'created_at': '14:10', 'atendido_por': 'Dr. García'},
        {'id_triaje': 1043, 'paciente': 'Laura Torres',   'nivel_urgencia': 'alto',     'estado': 'pendiente',  'created_at': '14:05', 'atendido_por': 'Enf. Pérez'},
    ]

def _demo_distribucion_horaria():
    horas = list(range(8, 21))
    cantidades = [3, 5, 8, 12, 10, 7, 9, 11, 8, 6, 4, 3, 2]
    return [{'hora': h, 'cantidad': c} for h, c in zip(horas, cantidades)]

# ── Función principal ──────────────────────────────────────────────────────────
def show_dashboard_operativo():
    st.title("📊 Dashboard Operacional")

    # Encabezado con timestamp y botón de actualización
    col_ts, col_btn = st.columns([4, 1])
    with col_ts:
        st.caption(f"🕐 Actualizado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    with col_btn:
        if st.button("🔄 Actualizar", type="primary", use_container_width=True):
            st.rerun()

    # ── Filtros ────────────────────────────────────────────────────────────────
    col_f1, col_f2, col_f3 = st.columns(3)
    with col_f1:
        turno = st.selectbox("Turno", ["Todos", "Mañana (08-14)", "Tarde (14-20)", "Noche (20-08)"])
    with col_f2:
        area = st.selectbox("Área", ["Todas", "Adultos", "Pediatría", "Gineco-Obstetricia"])
    with col_f3:
        nivel_filtro = st.selectbox("Nivel de urgencia", ["Todos", "Crítico", "Alto", "Moderado", "Bajo"])

    st.divider()

    # ── Cargar datos reales (con fallback) ─────────────────────────────────────
    api_data = obtener_dashboard_operacional()
    using_demo = api_data is None

    if using_demo:
        st.info("ℹ️ Mostrando datos de **demostración** (API no disponible). Active el backend para datos en tiempo real.")
        metricas           = _demo_metricas()
        ultimos_raw        = _demo_ultimos_triajes()
        distribucion_raw   = _demo_distribucion_horaria()
    else:
        metricas           = api_data.get('metricas', _demo_metricas())
        ultimos_raw        = api_data.get('ultimos_triages', _demo_ultimos_triajes())
        distribucion_raw   = api_data.get('distribucion_horaria', _demo_distribucion_horaria())
        # Completar métricas faltantes con ceros
        for k, v in _demo_metricas().items():
            if metricas.get(k) is None:
                metricas[k] = 0

    # ── Métricas principales ───────────────────────────────────────────────────
    st.subheader("📈 Métricas del Día")

    col1, col2, col3, col4, col5 = st.columns(5)

    metrica_cards = [
        (col1, int(metricas.get('total_triages', 0)),                       "Total Triajes",       "#667eea", "#764ba2"),
        (col2, int(metricas.get('criticos', 0) + metricas.get('altos', 0)), "Críticos + Altos",    "#f093fb", "#f5576c"),
        (col3, f"{float(metricas.get('tiempo_promedio') or 0):.1f}m",       "Tiempo Promedio",     "#4facfe", "#00f2fe"),
        (col4, int(metricas.get('pendientes', 0)),                          "Pendientes",          "#fa709a", "#fee140"),
        (col5, int(metricas.get('moderados', 0) + metricas.get('bajos', 0)),"Moderado + Bajo",     "#a8e6cf", "#1bbc9b"),
    ]

    for col, valor, etiqueta, c1, c2 in metrica_cards:
        with col:
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, {c1}, {c2});
                        border-radius: 15px; padding: 20px; color: white;
                        text-align: center; box-shadow: 0 4px 15px rgba(0,0,0,.15);">
                <h3 style="margin:0; font-size:2.4rem;">{valor}</h3>
                <p style="margin:0; font-size:.9rem;">{etiqueta}</p>
            </div>
            """, unsafe_allow_html=True)

    st.divider()

    # ── Gráficos ───────────────────────────────────────────────────────────────
    col_izq, col_der = st.columns([3, 2])

    with col_izq:
        st.subheader("📊 Flujo de Triajes por Hora")
        df_hora = pd.DataFrame(distribucion_raw)
        if not df_hora.empty and 'hora' in df_hora.columns:
            df_hora['Hora'] = df_hora['hora'].astype(int).apply(lambda h: f"{h:02d}:00")
            df_hora = df_hora.rename(columns={'cantidad': 'Triajes'})
        else:
            df_hora = pd.DataFrame({'Hora': [f"{h:02d}:00" for h in range(8, 21)], 'Triajes': [0]*13})

        fig_hora = px.area(
            df_hora, x='Hora', y='Triajes',
            title='Distribución de Triajes por Hora del Día',
            color_discrete_sequence=['#667eea']
        )
        fig_hora.update_traces(line_color='#764ba2', line_width=2)
        fig_hora.update_layout(margin=dict(t=40, b=0))
        st.plotly_chart(fig_hora, use_container_width=True)

    with col_der:
        st.subheader("🎯 Distribución por Nivel")
        df_nivel = pd.DataFrame({
            'Nivel':    ['Crítico', 'Alto', 'Moderado', 'Bajo'],
            'Cantidad': [
                int(metricas.get('criticos', 0)),
                int(metricas.get('altos', 0)),
                int(metricas.get('moderados', 0)),
                int(metricas.get('bajos', 0)),
            ]
        })
        fig_pie = px.pie(
            df_nivel, values='Cantidad', names='Nivel',
            color='Nivel',
            color_discrete_map={
                'Crítico': '#FF4136', 'Alto': '#FF851B',
                'Moderado': '#0074D9', 'Bajo': '#2ECC40'
            }
        )
        fig_pie.update_traces(textposition='inside', textinfo='percent+label+value')
        fig_pie.update_layout(margin=dict(t=10, b=0))
        st.plotly_chart(fig_pie, use_container_width=True)

    # ── Tabla últimos triajes ──────────────────────────────────────────────────
    st.subheader("📋 Últimos Triajes Registrados")

    # Construir DataFrame
    df_ultimos = pd.DataFrame(ultimos_raw)
    if not df_ultimos.empty:
        # Normalizar columnas
        rename_map = {
            'id_triaje':       'ID',
            'paciente':        'Paciente',
            'nivel_urgencia':  'Nivel',
            'estado':          'Estado',
            'created_at':      'Hora',
            'atendido_por':    'Atendido por',
        }
        df_ultimos = df_ultimos.rename(columns={k: v for k, v in rename_map.items() if k in df_ultimos.columns})

        # Filtrar por nivel si aplica
        if nivel_filtro != "Todos" and 'Nivel' in df_ultimos.columns:
            df_ultimos = df_ultimos[df_ultimos['Nivel'].str.lower() == nivel_filtro.lower()]

        # Capitalizar nivel para mostrar
        if 'Nivel' in df_ultimos.columns:
            df_ultimos['Nivel'] = df_ultimos['Nivel'].str.capitalize()

        # Colorear
        def highlight_nivel(val):
            mapa = {
                'Critico': 'background-color:#FF4136; color:white; font-weight:bold',
                'Crítico': 'background-color:#FF4136; color:white; font-weight:bold',
                'Alto':    'background-color:#FF851B; color:white; font-weight:bold',
                'Moderado':'background-color:#0074D9; color:white',
                'Bajo':    'background-color:#2ECC40; color:white',
            }
            return mapa.get(val, '')

        cols_mostrar = [c for c in ['ID', 'Paciente', 'Nivel', 'Estado', 'Hora', 'Atendido por'] if c in df_ultimos.columns]
        styled = df_ultimos[cols_mostrar].style.map(highlight_nivel, subset=['Nivel'] if 'Nivel' in cols_mostrar else [])
        st.dataframe(styled, use_container_width=True, height=260, hide_index=True)

        # Botón exportar CSV
        csv_bytes = df_a_csv_bytes(df_ultimos[cols_mostrar])
        st.download_button(
            label="📥 Exportar tabla CSV",
            data=csv_bytes,
            file_name=f"triajes_operacional_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv",
        )
    else:
        st.info("No hay triajes registrados hoy.")

    # ── Indicadores de rendimiento ─────────────────────────────────────────────
    st.divider()
    st.subheader("⚡ Indicadores de Rendimiento")

    total     = int(metricas.get('total_triages', 0)) or 1   # evitar div/0
    criticos  = int(metricas.get('criticos', 0))
    altos     = int(metricas.get('altos', 0))
    pct_criticos = round((criticos + altos) / total * 100, 1)

    col_r1, col_r2, col_r3 = st.columns(3)
    with col_r1:
        st.metric(
            "Tiempo Promedio de Atención",
            f"{float(metricas.get('tiempo_promedio') or 0):.1f} min",
            delta="Tiempo real" if not using_demo else "Demo"
        )
    with col_r2:
        st.metric(
            "Pacientes Críticos / Altos",
            f"{pct_criticos}%",
            delta=f"{criticos + altos} casos urgentes",
            delta_color="inverse"
        )
    with col_r3:
        st.metric(
            "Pacientes Pendientes",
            int(metricas.get('pendientes', 0)),
            delta="-" if using_demo else "En espera",
            delta_color="inverse"
        )

if __name__ == "__main__":
    show_dashboard_operativo()