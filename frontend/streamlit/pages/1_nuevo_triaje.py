"""
Página de Nuevo Triaje con integración real de IA
"""
import streamlit as st
from datetime import datetime
import sys
import os

# Agregar directorio padre al path para importar utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import llamar_ia_triaje, registrar_triaje_db

# Verificación de autenticación
if 'authenticated' not in st.session_state or not st.session_state['authenticated']:
    st.warning("⚠️ Acceso denegado. Por favor, inicie sesión en la página principal.")
    st.stop()

def show_nuevo_triaje():
    st.header("🏥 Nuevo Registro de Triaje Clínico")
    st.caption("Complete todos los campos para realizar la evaluación con IA")
    
    # Inicializar estado para el resultado de la IA si no existe
    if 'resultado_ia' not in st.session_state:
        st.session_state.resultado_ia = None
    if 'datos_triaje' not in st.session_state:
        st.session_state.datos_triaje = None

    # Formulario principal
    with st.form("form_triaje", clear_on_submit=False):
        # Sección 1: Datos del Paciente
        st.subheader("📋 Datos del Paciente")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            nombre = st.text_input("Nombre Completo *", 
                                  placeholder="Ej: María García López")
            fecha_nac = st.date_input("Fecha de Nacimiento *",
                                     min_value=datetime(1900,1,1),
                                     max_value=datetime.now())
        
        with col2:
            genero = st.selectbox("Género *", 
                                 ["", "Femenino", "Masculino", "No binario", "Prefiero no decir"])
            contacto = st.text_input("Teléfono/Email *",
                                    placeholder="+56 9 1234 5678")
        
        with col3:
            buscar_hce = st.text_input("ID Historia Clínica (HCE)",
                                      placeholder="HCE-001")
            antecedentes = st.text_area("Antecedentes Relevantes",
                                       placeholder="Diabetes, HTA, cirugías previas...",
                                       height=100)
        
        st.divider()
        
        # Sección 2: Signos Vitales
        st.subheader("🩺 Signos Vitales")
        
        col_v1, col_v2, col_v3, col_v4 = st.columns(4)
        
        with col_v1:
            st.markdown("**Presión Arterial**")
            pas = st.number_input("Sistólica (mmHg)", 60, 250, 120, step=1)
            pad = st.number_input("Diastólica (mmHg)", 30, 150, 80, step=1)
        
        with col_v2:
            st.markdown("**Frecuencia Cardíaca**")
            fc = st.number_input("FC (lpm)", 30, 220, 75, step=1)
        
        with col_v3:
            st.markdown("**Temperatura**")
            temp = st.number_input("Temperatura (°C)", 33.0, 43.0, 36.5, step=0.1)
        
        with col_v4:
            st.markdown("**Saturación O₂**")
            sat = st.number_input("SatO₂ (%)", 50, 100, 98, step=1)
        
        st.divider()
        
        # Sección 3: Síntomas
        st.subheader("🔍 Síntomas del Paciente")
        
        col_s1, col_s2, col_s3 = st.columns(3)
        
        sintomas_seleccionados = []
        with col_s1:
            st.markdown("**Síntomas Generales**")
            if st.checkbox("Fiebre/Escalofríos"): sintomas_seleccionados.append("Fiebre")
            if st.checkbox("Fatiga/Debilidad"): sintomas_seleccionados.append("Fatiga")
            if st.checkbox("Pérdida de peso"): sintomas_seleccionados.append("Pérdida de peso")
            
        with col_s2:
            st.markdown("**Síntomas Específicos**")
            if st.checkbox("Dolor torácico"): sintomas_seleccionados.append("Dolor torácico")
            if st.checkbox("Dificultad respiratoria"): sintomas_seleccionados.append("Disnea")
            if st.checkbox("Dolor abdominal"): sintomas_seleccionados.append("Dolor abdominal")
            
        with col_s3:
            st.markdown("**Síntomas Neurológicos**")
            if st.checkbox("Mareos/Vértigo"): sintomas_seleccionados.append("Mareos")
            if st.checkbox("Alteración conciencia"): sintomas_seleccionados.append("Alt. conciencia")
            if st.checkbox("Dolor de cabeza severo"): sintomas_seleccionados.append("Cefalea severa")
        
        sintomas_texto = st.text_area(
            "Descripción detallada de síntomas *",
            placeholder="Describa detalladamente los síntomas: inicio, duración, intensidad, factores agravantes/atenuantes...",
            height=120
        )
        
        # Botón de envío del formulario
        submitted = st.form_submit_button(
            "🔍 Realizar Triaje Asistido por IA",
            type="primary",
            use_container_width=True
        )
        
        if submitted:
            # Validaciones
            if not nombre or not contacto or not sintomas_texto:
                st.error("❌ Complete todos los campos obligatorios (*)")
            elif pas <= pad:
                st.error("❌ La presión sistólica debe ser mayor que la diastólica")
            else:
                # Combinar síntomas
                if sintomas_seleccionados:
                    sintomas_completos = f"Síntomas identificados: {', '.join(sintomas_seleccionados)}.\n\nDescripción del paciente: {sintomas_texto}"
                else:
                    sintomas_completos = sintomas_texto

                with st.spinner("Analizando signos vitales y síntomas con IA..."):
                    signos_vitales = {
                        "presion_sistolica": pas,
                        "presion_diastolica": pad,
                        "frecuencia_cardiaca": fc,
                        "temperatura": temp,
                        "saturacion_o2": sat
                    }
                    
                    # Llamada a la IA
                    resultado = llamar_ia_triaje(
                        signos_vitales=signos_vitales,
                        sintomas=sintomas_completos,
                        antecedentes=antecedentes
                    )
                    
                    # Guardar en session_state para mostrar fuera del form
                    st.session_state.resultado_ia = resultado
                    st.session_state.datos_triaje = {
                        "paciente": {
                            "nombre": nombre,
                            "fecha_nacimiento": str(fecha_nac),
                            "genero": genero,
                            "contacto": contacto,
                            "antecedentes": antecedentes,
                            "id_hce_externo": buscar_hce if buscar_hce else None
                        },
                        "triaje": {
                            "presion_sistolica": pas,
                            "presion_diastolica": pad,
                            "frecuencia_cardiaca": fc,
                            "temperatura": temp,
                            "saturacion_o2": sat,
                            "sintomas": sintomas_completos
                        }
                    }
                    st.rerun()

    # Mostrar resultados FUERA del formulario
    if st.session_state.resultado_ia:
        resultado_ia = st.session_state.resultado_ia
        datos = st.session_state.datos_triaje
        
        st.divider()
        st.subheader("🎯 Resultados del Triaje Asistido por IA")
        
        # Determinar color según nivel
        nivel_colors = {
            "critico": "🔴",
            "alto": "🟠",
            "moderado": "🟡",
            "bajo": "🟢"
        }
        
        nivel = resultado_ia['nivel_urgencia']
        emoji = nivel_colors.get(nivel, "⚪")
        
        # Métricas principales
        col_r1, col_r2, col_r3 = st.columns(3)
        
        with col_r1:
            st.metric(
                label="Nivel de Urgencia",
                value=f"{emoji} {nivel.upper()}",
                delta="REVISIÓN INMEDIATA" if nivel in ['critico', 'alto'] else "ESTABLE"
            )
        
        with col_r2:
            st.metric(
                label="Confianza del Modelo IA",
                value=f"{resultado_ia['confianza']}%",
                delta=f"Modelo: {resultado_ia.get('modelo', 'IA')}"
            )
        
        with col_r3:
            st.metric(
                label="Tiempo de Evaluación",
                value="< 2 segundos",
                delta="Respuesta inmediata"
            )
        
        # Recomendaciones
        st.info(f"**💡 Recomendaciones:**\n{resultado_ia['recomendaciones']}")
        
        # Diagnósticos diferenciales
        st.warning("**🔬 Diagnósticos Diferenciales Sugeridos:**")
        for i, diag in enumerate(resultado_ia['diagnosticos_diferenciales'], 1):
            st.markdown(f"{i}. {diag}")
        
        # Alertas de signos vitales
        pas_v = datos['triaje']['presion_sistolica']
        pad_v = datos['triaje']['presion_diastolica']
        fc_v = datos['triaje']['frecuencia_cardiaca']
        temp_v = datos['triaje']['temperatura']
        sat_v = datos['triaje']['saturacion_o2']
        
        alertas = []
        if pas_v > 140 or pas_v < 90:
            alertas.append(f"⚠️ Presión arterial anormal: {pas_v}/{pad_v} mmHg")
        if fc_v > 100 or fc_v < 60:
            alertas.append(f"⚠️ Frecuencia cardíaca anormal: {fc_v} lpm")
        if temp_v > 38:
            alertas.append(f"⚠️ Fiebre: {temp_v}°C")
        if sat_v < 95:
            alertas.append(f"⚠️ Saturación O₂ baja: {sat_v}%")
        
        if alertas:
            st.error("**🚨 Signos Vitales Anormales Detectados:**")
            for alerta in alertas:
                st.markdown(alerta)
        
        # Botón para registrar (AHORA FUERA DEL FORM)
        if st.button("💾 Registrar Triaje en el Sistema", type="primary", use_container_width=True):
            # Mapear género para cumplir con la restricción de la BD (Masculino, Femenino, Otro)
            genero_db = datos['paciente']['genero']
            if genero_db not in ["Masculino", "Femenino"]:
                genero_db = "Otro"
            
            # Registrar en BD
            with st.spinner("Registrando triaje..."):
                paciente_final = datos['paciente'].copy()
                paciente_final['genero'] = genero_db
                
                exito = registrar_triaje_db(
                    paciente_data=paciente_final,
                    triaje_data={
                        **datos['triaje'],
                        "nivel_urgencia": resultado_ia['nivel_urgencia'],
                        "recomendaciones": resultado_ia['recomendaciones']
                    },
                    resultado_ia=resultado_ia,
                    auth=(st.session_state.get('user', 'admin'), 
                           "admin123") # En un sistema real, esto vendría del login seguro
                )
                
                if exito:
                    st.success("✅ Triaje registrado exitosamente")
                    st.balloons()
                    # Limpiar estado para permitir nuevo triaje
                    st.session_state.resultado_ia = None
                    st.session_state.datos_triaje = None
                    st.button("🔄 Realizar otro triaje")

if __name__ == "__main__":
    show_nuevo_triaje()