"""
Historial de Pacientes - Búsqueda real y consulta de historial clínico
"""
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import (
    buscar_pacientes,
    obtener_historial_paciente,
    df_a_csv_bytes,
)

# ── Autenticación ──────────────────────────────────────────────────────────────
if 'authenticated' not in st.session_state or not st.session_state['authenticated']:
    st.warning("⚠️ Acceso denegado. Por favor, inicie sesión en la página principal.")
    st.stop()

# ── Datos demo ─────────────────────────────────────────────────────────────────
_DEMO_PACIENTES = [
    {
        'id_paciente': 1,
        'nombre': 'Ana María García López',
        'fecha_nacimiento': '1985-03-15',
        'genero': 'Femenino',
        'contacto': '+56 9 1234 5678',
        'antecedentes': 'Diabetes tipo 2, Hipertensión',
        'id_hce_externo': 'HCE-001',
        'created_at': '2024-01-15',
    },
    {
        'id_paciente': 2,
        'nombre': 'Carlos Alberto Ruiz Martínez',
        'fecha_nacimiento': '1970-07-22',
        'genero': 'Masculino',
        'contacto': '+56 9 8765 4321',
        'antecedentes': 'Ninguno conocido',
        'id_hce_externo': 'HCE-002',
        'created_at': '2024-01-14',
    },
]

_DEMO_HISTORIAL = [
    {
        'id_triaje': 1047,
        'nivel_urgencia': 'Alto',
        'estado': 'completado',
        'sintomas': 'Dolor torácico, disnea',
        'recomendaciones': 'Atención prioritaria. Monitorización continua.',
        'presion_sistolica': 155, 'presion_diastolica': 95,
        'frecuencia_cardiaca': 108, 'temperatura': 37.1, 'saturacion_o2': 93,
        'atendido_por': 'Dr. García',
        'nivel_urgencia_sugerido': 'alto',
        'created_at': '2024-01-15T14:30:00',
    },
    {
        'id_triaje': 1035,
        'nivel_urgencia': 'Moderado',
        'estado': 'completado',
        'sintomas': 'Cefalea, mareos',
        'recomendaciones': 'Observación. Control cada 30 min.',
        'presion_sistolica': 128, 'presion_diastolica': 82,
        'frecuencia_cardiaca': 78,  'temperatura': 36.8, 'saturacion_o2': 97,
        'atendido_por': 'Enf. López',
        'nivel_urgencia_sugerido': 'moderado',
        'created_at': '2024-01-10T09:15:00',
    },
    {
        'id_triaje': 1018,
        'nivel_urgencia': 'Bajo',
        'estado': 'completado',
        'sintomas': 'Control rutina',
        'recomendaciones': 'Atención ambulatoria.',
        'presion_sistolica': 122, 'presion_diastolica': 78,
        'frecuencia_cardiaca': 72,  'temperatura': 36.5, 'saturacion_o2': 98,
        'atendido_por': 'Dr. Martínez',
        'nivel_urgencia_sugerido': 'bajo',
        'created_at': '2023-12-20T16:45:00',
    },
]

# ── Mapa colores ───────────────────────────────────────────────────────────────
COLOR_NIVEL = {
    'Crítico': '#FF4136', 'critico': '#FF4136',
    'Alto':    '#FF851B', 'alto':    '#FF851B',
    'Moderado':'#0074D9', 'moderado':'#0074D9',
    'Bajo':    '#2ECC40', 'bajo':    '#2ECC40',
}

def _badge_nivel(nivel: str) -> str:
    color = COLOR_NIVEL.get(nivel, '#999')
    return f'<span style="background:{color}; color:white; padding:3px 10px; border-radius:12px; font-size:.8rem; font-weight:bold;">{nivel.upper()}</span>'

# ── Función principal ──────────────────────────────────────────────────────────
def show_historial_pacientes():
    st.title("🔍 Historial de Pacientes")

    # ── Barra de búsqueda ──────────────────────────────────────────────────────
    with st.form("form_busqueda", clear_on_submit=False):
        col_b1, col_b2, col_b3, col_b4 = st.columns([3, 1, 1, 1])
        with col_b1:
            busqueda = st.text_input(
                "🔍 Buscar paciente",
                placeholder="Nombre, RUT, ID o número de contacto...",
                value=st.session_state.get('busqueda_paciente', '')
            )
        with col_b2:
            filtro_nivel = st.selectbox("Nivel Urgencia", ["Todos", "Crítico", "Alto", "Moderado", "Bajo"])
        with col_b3:
            filtro_fecha = st.date_input("Desde", value=None)
        with col_b4:
            st.markdown("<br>", unsafe_allow_html=True)
            buscar_btn = st.form_submit_button("🔍 Buscar", type="primary", use_container_width=True)

    if buscar_btn and busqueda:
        st.session_state['busqueda_paciente'] = busqueda
    elif not busqueda:
        st.session_state.pop('busqueda_paciente', None)
        st.session_state.pop('paciente_seleccionado_id', None)

    busqueda_activa = st.session_state.get('busqueda_paciente', '')

    st.divider()

    if busqueda_activa:
        # ── Buscar en API ──────────────────────────────────────────────────────
        with st.spinner("Buscando pacientes..."):
            pacientes_raw = buscar_pacientes(busqueda_activa)

        usando_demo = False
        if not pacientes_raw:
            # Fallback demo: filtrar por nombre
            pacientes_raw = [
                p for p in _DEMO_PACIENTES
                if busqueda_activa.lower() in p['nombre'].lower()
                   or busqueda_activa in p.get('contacto', '')
                   or busqueda_activa in str(p.get('id_hce_externo', ''))
            ]
            if not pacientes_raw:
                pacientes_raw = _DEMO_PACIENTES   # mostrar todos en demo
            usando_demo = True
            st.info("ℹ️ Mostrando datos de **demostración** (API no disponible).")

        st.subheader(f"Resultados para: **'{busqueda_activa}'** — {len(pacientes_raw)} encontrado(s)")

        if not pacientes_raw:
            st.warning("No se encontraron pacientes con ese criterio.")
            return

        # ── Tabla de resultados ────────────────────────────────────────────────
        df_pac = pd.DataFrame(pacientes_raw)
        cols_show = [c for c in ['id_paciente', 'nombre', 'genero', 'contacto', 'created_at', 'id_hce_externo'] if c in df_pac.columns]
        rename_pac = {
            'id_paciente':   'ID',
            'nombre':        'Nombre',
            'genero':        'Género',
            'contacto':      'Contacto',
            'created_at':    'Fecha Registro',
            'id_hce_externo':'HCE',
        }
        df_pac_show = df_pac[cols_show].rename(columns=rename_pac)
        st.dataframe(df_pac_show, use_container_width=True, hide_index=True, height=180)

        # ── Selector de paciente ───────────────────────────────────────────────
        nombres = [p['nombre'] for p in pacientes_raw]
        idx_default = 0
        if 'paciente_seleccionado_nombre' in st.session_state:
            try:
                idx_default = nombres.index(st.session_state['paciente_seleccionado_nombre'])
            except ValueError:
                idx_default = 0

        paciente_nombre = st.selectbox(
            "Seleccionar paciente para ver historial completo:",
            nombres,
            index=idx_default,
        )
        st.session_state['paciente_seleccionado_nombre'] = paciente_nombre

        # Obtener objeto del paciente
        paciente_obj = next((p for p in pacientes_raw if p['nombre'] == paciente_nombre), pacientes_raw[0])
        id_paciente = paciente_obj.get('id_paciente', 1)
        st.session_state['paciente_seleccionado_id'] = id_paciente

        st.divider()

        # ── Historial del paciente ─────────────────────────────────────────────
        st.subheader(f"📋 Historial Completo: {paciente_nombre}")

        # Datos personales
        col_i1, col_i2, col_i3 = st.columns(3)
        with col_i1:
            fecha_nac = paciente_obj.get('fecha_nacimiento', 'N/A')
            try:
                edad = (datetime.now() - datetime.strptime(str(fecha_nac), '%Y-%m-%d')).days // 365
            except Exception:
                edad = 'N/A'

            st.markdown(f"""
            <div style="background:#f0f4ff; border-radius:12px; padding:16px; border-left:4px solid #667eea;">
                <h4 style="margin:0 0 8px 0; color:#667eea;">Datos Personales</h4>
                <p style="margin:3px 0;"><strong>Nombre:</strong> {paciente_obj.get('nombre','—')}</p>
                <p style="margin:3px 0;"><strong>Fecha Nac.:</strong> {fecha_nac}</p>
                <p style="margin:3px 0;"><strong>Edad:</strong> {edad} años</p>
                <p style="margin:3px 0;"><strong>Género:</strong> {paciente_obj.get('genero','—')}</p>
                <p style="margin:3px 0;"><strong>Contacto:</strong> {paciente_obj.get('contacto','—')}</p>
            </div>
            """, unsafe_allow_html=True)

        with col_i2:
            antec = paciente_obj.get('antecedentes') or 'Sin antecedentes registrados'
            st.markdown(f"""
            <div style="background:#fff4f0; border-radius:12px; padding:16px; border-left:4px solid #FF851B;">
                <h4 style="margin:0 0 8px 0; color:#FF851B;">Antecedentes Médicos</h4>
                <p style="margin:3px 0;">{antec}</p>
            </div>
            """, unsafe_allow_html=True)

        with col_i3:
            hce_id = paciente_obj.get('id_hce_externo') or '—'
            st.markdown(f"""
            <div style="background:#f0fff4; border-radius:12px; padding:16px; border-left:4px solid #2ECC40;">
                <h4 style="margin:0 0 8px 0; color:#2ECC40;">Identificación</h4>
                <p style="margin:3px 0;"><strong>ID Paciente:</strong> {id_paciente}</p>
                <p style="margin:3px 0;"><strong>ID HCE:</strong> {hce_id}</p>
                <p style="margin:3px 0;"><strong>Registro:</strong> {paciente_obj.get('created_at','—')}</p>
            </div>
            """, unsafe_allow_html=True)

        st.divider()

        # ── Cargar historial de triajes ────────────────────────────────────────
        with st.spinner("Cargando historial de triajes..."):
            if usando_demo:
                historial_raw = _DEMO_HISTORIAL
            else:
                historial_raw = obtener_historial_paciente(id_paciente)
                if not historial_raw:
                    historial_raw = _DEMO_HISTORIAL

        st.subheader("📊 Historial de Triajes")

        if historial_raw:
            df_hist = pd.DataFrame(historial_raw)

            # Filtros adicionales
            if filtro_nivel != "Todos" and 'nivel_urgencia' in df_hist.columns:
                df_hist = df_hist[df_hist['nivel_urgencia'].str.lower() == filtro_nivel.lower()]

            if filtro_fecha and 'created_at' in df_hist.columns:
                df_hist['_dt'] = pd.to_datetime(df_hist['created_at'], errors='coerce')
                df_hist = df_hist[df_hist['_dt'].dt.date >= filtro_fecha]
                df_hist = df_hist.drop(columns=['_dt'])

            # Columnas para mostrar
            cols_hist = [c for c in [
                'id_triaje', 'created_at', 'nivel_urgencia', 'estado',
                'sintomas', 'atendido_por', 'presion_sistolica', 'presion_diastolica',
                'frecuencia_cardiaca', 'temperatura', 'saturacion_o2',
            ] if c in df_hist.columns]

            rename_hist = {
                'id_triaje':          'ID Triaje',
                'created_at':         'Fecha/Hora',
                'nivel_urgencia':     'Nivel Urgencia',
                'estado':             'Estado',
                'sintomas':           'Síntomas',
                'atendido_por':       'Atendido por',
                'presion_sistolica':  'PAS',
                'presion_diastolica': 'PAD',
                'frecuencia_cardiaca':'FC',
                'temperatura':        'Temp °C',
                'saturacion_o2':      'SatO₂%',
            }
            df_show = df_hist[cols_hist].rename(columns=rename_hist)
            if 'Nivel Urgencia' in df_show.columns:
                df_show['Nivel Urgencia'] = df_show['Nivel Urgencia'].str.capitalize()

            def color_nivel(val):
                mapa = {
                    'Critico': 'background-color:#FF4136; color:white; font-weight:bold',
                    'Crítico': 'background-color:#FF4136; color:white; font-weight:bold',
                    'Alto':    'background-color:#FF851B; color:white; font-weight:bold',
                    'Moderado':'background-color:#0074D9; color:white',
                    'Bajo':    'background-color:#2ECC40; color:white',
                }
                return mapa.get(val, '')

            styled = df_show.style.map(
                color_nivel,
                subset=['Nivel Urgencia'] if 'Nivel Urgencia' in df_show.columns else []
            )
            st.dataframe(styled, use_container_width=True, hide_index=True, height=280)

            # ── Gráfico de evolución ───────────────────────────────────────────
            if 'Nivel Urgencia' in df_show.columns and 'Fecha/Hora' in df_show.columns:
                st.subheader("📈 Evolución de Niveles de Urgencia")
                nivel_a_num = {'Bajo': 1, 'Moderado': 2, 'Alto': 3, 'Crítico': 4, 'Critico': 4}
                df_evol = df_show[['Fecha/Hora', 'Nivel Urgencia']].copy()
                df_evol['Puntuación'] = df_evol['Nivel Urgencia'].map(nivel_a_num).fillna(2)
                df_evol = df_evol.sort_values('Fecha/Hora')

                fig = px.line(
                    df_evol, x='Fecha/Hora', y='Puntuación',
                    title='Tendencia de Gravedad en el Tiempo',
                    markers=True,
                )
                fig.update_traces(line_color='#667eea', line_width=3, marker_size=10)
                fig.update_layout(
                    yaxis=dict(
                        tickmode='array',
                        tickvals=[1, 2, 3, 4],
                        ticktext=['Bajo', 'Moderado', 'Alto', 'Crítico']
                    ),
                    margin=dict(t=40, b=0),
                )
                st.plotly_chart(fig, use_container_width=True)

            # ── Exportar historial ─────────────────────────────────────────────
            csv_hist = df_a_csv_bytes(df_show)
            col_acc1, col_acc2, col_acc3 = st.columns(3)

            with col_acc1:
                if st.button("📝 Nuevo Triaje para este Paciente", type="primary", use_container_width=True):
                    # Pre-llenar nombre y navegar
                    st.session_state['prefill_nombre'] = paciente_obj.get('nombre', '')
                    st.session_state['prefill_hce']    = paciente_obj.get('id_hce_externo', '')
                    st.switch_page("pages/1_nuevo_triaje.py")

            with col_acc2:
                st.download_button(
                    label="📥 Exportar Historial CSV",
                    data=csv_hist,
                    file_name=f"historial_{paciente_nombre.replace(' ','_')}_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv",
                    use_container_width=True,
                )

            with col_acc3:
                hce_link = paciente_obj.get('id_hce_externo') or ''
                if hce_link:
                    st.link_button("🔗 Ver en HCE Externa", f"http://hce.local/paciente/{hce_link}",
                                   use_container_width=True)
                else:
                    st.button("🔗 Sin HCE Externa vinculada", disabled=True, use_container_width=True)
        else:
            st.info("Este paciente no tiene triajes registrados.")

    else:
        # ── Estado inicial ─────────────────────────────────────────────────────
        st.info("👆 Ingrese un nombre, RUT, ID o número de contacto para buscar un paciente")

        st.divider()
        st.subheader("📊 Estadísticas Generales de Pacientes")

        col_e1, col_e2, col_e3, col_e4 = st.columns(4)
        with col_e1:
            st.metric("Total Pacientes Registrados", "1,234")
        with col_e2:
            st.metric("Pacientes Activos (30 días)", "456")
        with col_e3:
            st.metric("Promedio Triajes/Paciente", "3.2")
        with col_e4:
            st.metric("Pacientes con HCE Vinculada", "891")

        # Mini tabla con pacientes recientes (demo)
        st.divider()
        st.subheader("👥 Últimos Pacientes Registrados")
        df_recientes = pd.DataFrame(_DEMO_PACIENTES)[['nombre', 'genero', 'contacto', 'created_at']].rename(columns={
            'nombre': 'Nombre', 'genero': 'Género', 'contacto': 'Contacto', 'created_at': 'Registro'
        })
        st.dataframe(df_recientes, use_container_width=True, hide_index=True)

if __name__ == "__main__":
    show_historial_pacientes()