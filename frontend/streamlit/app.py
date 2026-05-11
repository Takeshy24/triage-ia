"""
Sistema de Triaje Clínico - Streamlit Frontend
Aplicación principal con dashboards operacionales y de gestión
"""
import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import base64
import os
from dotenv import load_dotenv

# Configuración de página
st.set_page_config(
    page_title="Sistema de Triaje Clínico",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Cargar variables de entorno
load_dotenv()
API_URL = os.getenv('API_URL', 'http://localhost:5000')

# ============ CSS PERSONALIZADO CON TEMÁTICA DE SALUD ============
st.markdown("""
<style>
    /* Colores principales */
    :root {
        --primary: #2D8B8B;
        --primary-light: #4ECDC4;
        --secondary: #6C5B7B;
        --accent: #C06C84;
        --background: #F7F9FC;
        --card-bg: #FFFFFF;
        --text: #2C3E50;
        --success: #27AE60;
        --warning: #F39C12;
        --danger: #E74C3C;
        --info: #3498DB;
    }
    
    /* Estilos generales */
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        font-family: 'Inter', sans-serif;
    }
    
    .main {
        background: var(--background);
        border-radius: 20px;
        padding: 2rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.1);
    }
    
    /* Tarjetas métricas */
    .metric-card {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        box-shadow: 0 4px 15px rgba(0,0,0,0.08);
        border-left: 4px solid var(--primary);
        transition: transform 0.2s, box-shadow 0.2s;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 25px rgba(0,0,0,0.12);
    }
    
    .metric-value {
        font-size: 2.5rem;
        font-weight: bold;
        color: var(--primary);
        margin: 0;
    }
    
    .metric-label {
        color: var(--text);
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 0.5rem;
    }
    
    /* Encabezados */
    h1, h2, h3 {
        color: var(--primary) !important;
        font-weight: 600 !important;
    }
    
    h1 {
        font-size: 2.5rem !important;
        border-bottom: 3px solid var(--primary-light);
        padding-bottom: 10px;
    }
    
    /* Botones */
    .stButton > button {
        background: linear-gradient(135deg, var(--primary-light), var(--primary));
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.6rem 2rem;
        font-weight: 600;
        transition: transform 0.2s, box-shadow 0.2s;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(45, 139, 139, 0.4);
    }
    
    /* Sidebar */
    .css-1d391kg {
        background: linear-gradient(180deg, var(--primary) 0%, var(--secondary) 100%);
    }
    
    /* Tablas */
    .dataframe {
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 4px 6px rgba(0,0,0,0.07);
    }
</style>
""", unsafe_allow_html=True)

# ============ SIDEBAR ============
with st.sidebar:
    st.markdown("# 🏥")
    st.markdown("# Sistema de Triaje")
    st.markdown("Clínica Asistida por IA")
    
    # Login/Logout logic
    if 'authenticated' not in st.session_state:
        with st.form("login_form"):
            st.markdown("### Iniciar Sesión")
            username = st.text_input("Usuario")
            password = st.text_input("Contraseña", type="password")
            submit = st.form_submit_button("Ingresar")
            
            if submit:
                # En producción, validar contra API
                if username and password: # Validación simple para demo
                    st.session_state['authenticated'] = True
                    st.session_state['user'] = username
                    st.success("✅ Sesión iniciada")
                    st.switch_page("pages/1_nuevo_triaje.py")
                else:
                    st.error("❌ Credenciales inválidas")
    else:
        st.write(f"👤 Usuario: **{st.session_state['user']}**")
        if st.button("Cerrar Sesión"):
            del st.session_state['authenticated']
            del st.session_state['user']
            st.rerun()

# ============ PÁGINA DE BIENVENIDA / LOGIN ============
if 'authenticated' not in st.session_state:
    st.title("🏥 Bienvenido al Sistema de Triaje Clínico")
    st.info("👈 Por favor, inicie sesión en el panel lateral para acceder al sistema.")
    
    # Información sobre el sistema
    st.markdown("""
    ### Características del Sistema
    * **Triaje Inteligente**: Evaluación asistida por IA siguiendo protocolos MTS.
    * **Monitoreo en Tiempo Real**: Dashboard operacional para el equipo médico.
    * **Gestión de Datos**: Historial clínico y estadísticas de gestión.
    * **Integración HCE**: Sincronización con Historias Clínicas Electrónicas.
    """)
    st.stop()

# Si está autenticado, mostrar dashboard de bienvenida o redirigir
st.title(f"Bienvenido, {st.session_state['user']}")
st.markdown("### Seleccione una opción en el menú de la izquierda para comenzar.")

# Métricas rápidas de bienvenida
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Triajes Pendientes", "5")
with col2:
    st.metric("Tiempo Promedio Hoy", "6.5 min")
with col3:
    st.metric("Precisión IA", "94.2%")
