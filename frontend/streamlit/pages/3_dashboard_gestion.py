"""
Dashboard de Gestión - Métricas agregadas y tendencias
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
    obtener_dashboard_gestion,
    df_a_csv_bytes,
    df_a_excel_bytes,
    generar_pdf_reporte,
)

# ── Autenticación ──────────────────────────────────────────────────────────────
if 'authenticated' not in st.session_state or not st.session_state['authenticated']:
    st.warning("⚠️ Acceso denegado. Por favor, inicie sesión en la página principal.")
    st.stop()

# ── Datos demo ─────────────────────────────────────────────────────────────────
def _demo_tendencias():
    from datetime import date, timedelta
    hoy = date.today()
    dias = [(hoy - timedelta(days=i)).isoformat() for i in range(29, -1, -1)]
    import random; random.seed(42)
    return [
        {
            'fecha': d,
            'total': random.randint(22, 45),
            'urgentes': random.randint(4, 12),
            'tiempo_promedio': round(random.uniform(5, 10), 1),
            'sincronizados': random.randint(15, 40),
        }
        for d in dias
    ]

def _demo_profesionales():
    return [
        {'username': 'Dr. García',    'total_triages': 450, 'tiempo_promedio': 7.2},
        {'username': 'Dr. Martínez',  'total_triages': 420, 'tiempo_promedio': 7.8},
        {'username': 'Enf. López',    'total_triages': 380, 'tiempo_promedio': 8.5},
        {'username': 'Enf. Pérez',    'total_triages': 350, 'tiempo_promedio': 9.1},
    ]

def _demo_calidad():
    return {'tasa_sincronizacion': 94.3, 'cumplimiento_tiempo': 87.5}

# ── Función principal ──────────────────────────────────────────────────────────
def show_dashboard_gestion():
    st.title("📈 Dashboard de Gestión")

    # ── Filtros ────────────────────────────────────────────────────────────────
    col_f1, col_f2, col_f3, col_f4 = st.columns(4)
    with col_f1:
        periodos = {
            "Últimos 7 días": 7,
            "Últimos 30 días": 30,
            "Último trimestre": 90,
            "Último año": 365,
        }
        periodo_label = st.selectbox("Período", list(periodos.keys()), index=1)
        dias = periodos[periodo_label]

    with col_f2:
        profesional_filtro = st.selectbox(
            "Profesional",
            ["Todos", "Dr. García", "Dr. Martínez", "Enf. López", "Enf. Pérez"]
        )

    with col_f3:
        if st.button("🔄 Actualizar datos", use_container_width=True):
            st.rerun()

    with col_f4:
        exportar_tipo = st.selectbox("Formato de exportación", ["CSV", "Excel", "PDF"])

    st.divider()

    # ── Cargar datos ───────────────────────────────────────────────────────────
    api_data = obtener_dashboard_gestion(dias=dias)
    using_demo = api_data is None

    if using_demo:
        st.info("ℹ️ Mostrando datos de **demostración** (API no disponible).")
        tendencias_raw    = _demo_tendencias()
        profesionales_raw = _demo_profesionales()
        calidad_raw       = _demo_calidad()
    else:
        tendencias_raw    = api_data.get('tendencias', _demo_tendencias())
        profesionales_raw = api_data.get('por_profesional', _demo_profesionales())
        calidad_raw       = api_data.get('indicadores_calidad', _demo_calidad())

    df_tend = pd.DataFrame(tendencias_raw) if tendencias_raw else pd.DataFrame()
    df_prof = pd.DataFrame(profesionales_raw) if profesionales_raw else pd.DataFrame()

    # Normalizar la columna 'fecha' a ISO YYYY-MM-DD para que todos los gráficos
    # y el agrupamiento por mes sean consistentes sin importar el formato que
    # devuelva la API (ISO, RFC 2822 "Thu, 30 Apr 2026 00:00:00 GMT", etc.)
    if not df_tend.empty and 'fecha' in df_tend.columns:
        df_tend['fecha'] = pd.to_datetime(
            df_tend['fecha'], format='mixed', errors='coerce'
        ).dt.strftime('%Y-%m-%d')

    # Filtrar por profesional si aplica
    if profesional_filtro != "Todos" and not df_prof.empty and 'username' in df_prof.columns:
        df_prof = df_prof[df_prof['username'] == profesional_filtro]

    # ── KPIs ───────────────────────────────────────────────────────────────────
    st.subheader("🎯 KPIs del Período")

    total_periodo  = int(df_tend['total'].sum())    if not df_tend.empty and 'total'    in df_tend.columns else 0
    total_urgentes = int(df_tend['urgentes'].sum()) if not df_tend.empty and 'urgentes' in df_tend.columns else 0
    tasa_sinc      = float(calidad_raw.get('tasa_sincronizacion', 0) or 0)
    cump_tiempo    = float(calidad_raw.get('cumplimiento_tiempo', 0) or 0)

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)

    kpis = [
        (kpi1, f"{total_periodo:,}",      "Total Triajes",           "#667eea", "↑ período seleccionado", "green"),
        (kpi2, f"{tasa_sinc:.1f}%",       "Tasa Sincronización HCE", "#2ECC40", "↑ sincronizados",        "green"),
        (kpi3, f"{cump_tiempo:.1f}%",     "Cumplimiento Tiempo",     "#FF851B", "Urgentes ≤ 15 min",     "orange"),
        (kpi4, f"{total_urgentes:,}",     "Casos Urgentes",          "#FF4136", "Crítico + Alto",          "red"),
    ]

    for col, valor, etiqueta, color, sub, sub_color in kpis:
        with col:
            st.markdown(f"""
            <div style="background:white; border-radius:15px; padding:20px;
                        box-shadow:0 4px 15px rgba(0,0,0,.08); text-align:center;
                        border-left:5px solid {color};">
                <h2 style="color:{color}; margin:0;">{valor}</h2>
                <p style="margin:4px 0 2px 0; font-weight:600;">{etiqueta}</p>
                <small style="color:{sub_color};">{sub}</small>
            </div>
            """, unsafe_allow_html=True)

    st.divider()

    # ── Gráficos ───────────────────────────────────────────────────────────────
    col_t1, col_t2 = st.columns(2)

    with col_t1:
        st.subheader("📈 Evolución Diaria de Triajes")
        if not df_tend.empty and 'fecha' in df_tend.columns:
            df_plot = df_tend.rename(columns={
                'fecha':    'Fecha',
                'total':    'Triajes Totales',
                'urgentes': 'Urgencias',
            })
            fig = px.area(
                df_plot, x='Fecha', y=['Triajes Totales', 'Urgencias'],
                title=f'Tendencia ({periodo_label})',
                color_discrete_map={'Triajes Totales': '#667eea', 'Urgencias': '#f5576c'}
            )
            fig.update_layout(margin=dict(t=40, b=0))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Sin datos de tendencia disponibles.")

    with col_t2:
        st.subheader("👨‍⚕️ Productividad por Profesional")
        if not df_prof.empty and 'username' in df_prof.columns:
            df_prof_plot = df_prof.rename(columns={
                'username':        'Profesional',
                'total_triages':   'Triajes Atendidos',
                'tiempo_promedio': 'Tiempo Promedio (min)',
            })
            # Asegurar tipos numéricos (la API puede devolver strings)
            df_prof_plot['Triajes Atendidos']   = pd.to_numeric(df_prof_plot.get('Triajes Atendidos'),   errors='coerce').fillna(0)
            df_prof_plot['Tiempo Promedio (min)'] = pd.to_numeric(df_prof_plot.get('Tiempo Promedio (min)'), errors='coerce').fillna(0)
            fig2 = px.bar(
                df_prof_plot, x='Profesional', y='Triajes Atendidos',
                color='Tiempo Promedio (min)',
                title='Triajes Atendidos vs Tiempo Promedio',
                color_continuous_scale='Blues',
            )
            fig2.update_layout(margin=dict(t=40, b=0))
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("Sin datos de profesionales disponibles.")

    # ── Distribución histórica ─────────────────────────────────────────────────
    st.subheader("📊 Distribución Histórica por Nivel de Urgencia")

    col_d1, col_d2 = st.columns([2, 1])

    with col_d1:
        # Datos de meses basados en tendencia (agrupados por mes)
        if not df_tend.empty and 'fecha' in df_tend.columns:
            df_tend_cp = df_tend.copy()
            # format='mixed' acepta tanto ISO ("2026-04-30") como HTTP RFC 2822
            # ("Thu, 30 Apr 2026 00:00:00 GMT") y cualquier otro formato que
            # devuelva la API.
            df_tend_cp['Mes'] = pd.to_datetime(
                df_tend_cp['fecha'], format='mixed', errors='coerce'
            ).dt.to_period('M').astype(str)
            df_mes = df_tend_cp.groupby('Mes').agg(
                Total=('total', 'sum'),
                Urgentes=('urgentes', 'sum')
            ).reset_index()
            df_mes['No Urgentes'] = df_mes['Total'] - df_mes['Urgentes']
            fig3 = px.bar(
                df_mes, x='Mes', y=['Urgentes', 'No Urgentes'],
                title='Distribución Mensual',
                color_discrete_map={'Urgentes': '#f5576c', 'No Urgentes': '#667eea'}
            )
            fig3.update_layout(margin=dict(t=40, b=0))
            st.plotly_chart(fig3, use_container_width=True)
        else:
            st.info("Sin datos para distribución mensual.")

    with col_d2:
        st.subheader("🎯 Indicadores de Calidad")
        categorias = ['Sincronización', 'Tiempo ≤15min', 'Urgentes Atendidos']
        valores_actual  = [tasa_sinc, cump_tiempo, min(100, total_urgentes / max(1, total_periodo) * 100)]
        valores_objetivo = [95, 90, 100]

        fig4 = go.Figure()
        fig4.add_trace(go.Scatterpolar(
            r=valores_actual, theta=categorias,
            fill='toself', name='Actual', line_color='#667eea'
        ))
        fig4.add_trace(go.Scatterpolar(
            r=valores_objetivo, theta=categorias,
            fill='toself', name='Objetivo', line_color='#2ECC40'
        ))
        fig4.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
            showlegend=True,
            margin=dict(t=10, b=10),
        )
        st.plotly_chart(fig4, use_container_width=True)

    # ── Tabla resumen por profesional ──────────────────────────────────────────
    st.subheader("📋 Resumen por Profesional")

    if not df_prof.empty:
        df_show = df_prof.copy()
        # Renombrar si vienen de API
        if 'username' in df_show.columns:
            df_show = df_show.rename(columns={
                'username':        'Profesional',
                'total_triages':   'Total Triajes',
                'tiempo_promedio': 'Tiempo Promedio (min)',
            })
        # Forzar a numérico antes de redondear (la API puede devolver strings)
        if 'Tiempo Promedio (min)' in df_show.columns:
            df_show['Tiempo Promedio (min)'] = pd.to_numeric(
                df_show['Tiempo Promedio (min)'], errors='coerce'
            ).round(1)
        st.dataframe(df_show, use_container_width=True, hide_index=True)
    else:
        st.info("No hay datos de profesionales para mostrar.")

    # ── Exportación ────────────────────────────────────────────────────────────
    st.divider()
    st.subheader("📥 Exportar Reporte")

    col_ex1, col_ex2, col_ex3 = st.columns(3)

    with col_ex1:
        if not df_tend.empty:
            csv_bytes = df_a_csv_bytes(df_tend)
            st.download_button(
                label="📄 Exportar Tendencias CSV",
                data=csv_bytes,
                file_name=f"tendencias_gestion_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True,
            )

    with col_ex2:
        if not df_tend.empty or not df_prof.empty:
            excel_bytes = df_a_excel_bytes({
                "Tendencias":   df_tend if not df_tend.empty else pd.DataFrame(),
                "Profesionales": df_prof if not df_prof.empty else pd.DataFrame(),
            })
            st.download_button(
                label="📊 Exportar Excel (2 hojas)",
                data=excel_bytes,
                file_name=f"reporte_gestion_{datetime.now().strftime('%Y%m%d')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )


    with col_ex3:
        try:
            # Preparar datos ricos para el PDF
            datos_pdf = {
                'metricas': {
                    'Total Triajes':    total_periodo,
                    'Casos Urgentes':   total_urgentes,
                    'Tasa Sinc. HCE':   f"{tasa_sinc:.1f}%",
                    'Cumpl. Tiempo':    f"{cump_tiempo:.1f}%",
                },
                'calidad': calidad_raw,
                'tendencias': tendencias_raw if tendencias_raw else [],
                'profesionales': profesionales_raw if profesionales_raw else [],
                'periodo': periodo_label,
                'dias': dias,
            }
            pdf_bytes = generar_pdf_reporte(datos_pdf, tipo="gestion")
            st.download_button(
                label="🖨️ Exportar PDF completo",
                data=pdf_bytes,
                file_name=f"reporte_gestion_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        except Exception as e:
            st.button("🖨️ PDF (requiere reportlab)", disabled=True, use_container_width=True,
                      help=f"Instala reportlab: pip install reportlab\n{e}")

if __name__ == "__main__":
    show_dashboard_gestion()