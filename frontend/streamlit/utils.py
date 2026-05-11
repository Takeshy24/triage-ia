"""
Utilidades para la aplicación Streamlit de Triaje
Incluye integración real con OpenAI y funciones auxiliares
"""
import os
import io
import json
import hashlib
import requests
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import streamlit as st
from openai import OpenAI
import pandas as pd
import httpx
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Configuración
API_URL = os.getenv('API_URL', 'http://localhost:5000')
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4o-mini')

# Inicializar cliente OpenAI con un cliente HTTP explícito para evitar conflictos de proxies
openai_client = None
if OPENAI_API_KEY:
    try:
        openai_client = OpenAI(
            api_key=OPENAI_API_KEY,
            http_client=httpx.Client()
        )
    except Exception as e:
        st.error(f"Error al inicializar OpenAI: {e}")

# ============================================================
# HELPERS PARA CONSUMIR LA API REST
# ============================================================

def _get_auth() -> tuple:
    """Devuelve tupla (user, pass) desde session_state"""
    user = st.session_state.get('user', 'admin')
    pwd  = st.session_state.get('password', 'admin123')
    return (user, pwd)


def obtener_dashboard_operacional() -> Optional[Dict]:
    """
    Llama GET /api/dashboard/operacional.
    Retorna el JSON de la API o None si falla.
    """
    try:
        resp = requests.get(
            f"{API_URL}/api/dashboard/operacional",
            auth=_get_auth(),
            timeout=8
        )
        if resp.status_code == 200:
            return resp.json()
        return None
    except Exception:
        return None


def obtener_dashboard_gestion(dias: int = 30) -> Optional[Dict]:
    """
    Llama GET /api/dashboard/gestion?dias=N.
    Retorna el JSON de la API o None si falla.
    """
    try:
        resp = requests.get(
            f"{API_URL}/api/dashboard/gestion",
            params={'dias': dias},
            auth=_get_auth(),
            timeout=8
        )
        if resp.status_code == 200:
            return resp.json()
        return None
    except Exception:
        return None


def buscar_pacientes(query: str) -> List[Dict]:
    """
    Llama GET /api/pacientes?q=query.
    Retorna lista de pacientes o [] si falla.
    """
    try:
        resp = requests.get(
            f"{API_URL}/api/pacientes",
            params={'q': query},
            auth=_get_auth(),
            timeout=8
        )
        if resp.status_code == 200:
            return resp.json()
        return []
    except Exception:
        return []


def obtener_historial_paciente(id_paciente: int) -> List[Dict]:
    """
    Llama GET /api/pacientes/{id}/historial.
    Retorna lista de triajes o [] si falla.
    """
    try:
        resp = requests.get(
            f"{API_URL}/api/pacientes/{id_paciente}/historial",
            auth=_get_auth(),
            timeout=8
        )
        if resp.status_code == 200:
            return resp.json()
        return []
    except Exception:
        return []


# ============================================================
# HELPERS DE EXPORTACIÓN
# ============================================================

def df_a_csv_bytes(df: pd.DataFrame) -> bytes:
    """Convierte un DataFrame a bytes CSV (UTF-8 BOM para compatibilidad Excel)"""
    return df.to_csv(index=False).encode('utf-8-sig')


def df_a_excel_bytes(dfs: Dict[str, pd.DataFrame]) -> bytes:
    """
    Convierte un dict de {nombre_hoja: DataFrame} a bytes de archivo Excel.
    Requiere openpyxl instalado.
    """
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:  # type: ignore
        for sheet_name, df in dfs.items():
            df.to_excel(writer, sheet_name=sheet_name[:31], index=False)
    return buffer.getvalue()


# ============================================================
# AUTENTICACIÓN
# ============================================================

def hash_password(password: str) -> str:
    """Hashea una contraseña usando SHA-256 + salt"""
    salt = os.getenv('PASSWORD_SALT', 'triage_salt_2024')
    return hashlib.sha256(f"{salt}{password}".encode()).hexdigest()

def autenticar_usuario(username: str, password: str) -> Tuple[bool, Optional[Dict]]:
    """
    Autentica un usuario contra la API
    Retorna (éxito, datos_usuario)
    """
    try:
        response = requests.get(
            f"{API_URL}/api/dashboard/operacional",
            auth=(username, password),
            timeout=5
        )
        if response.status_code == 200:
            return True, {"username": username}
        return False, None
    except Exception as e:
        st.error(f"Error de conexión: {e}")
        return False, None

def llamar_ia_triaje(
    signos_vitales: Dict,
    sintomas: str,
    antecedentes: Optional[str] = None
) -> Dict:
    """
    Invoca al modelo de IA para obtener sugerencia de triaje
    
    Args:
        signos_vitales: Diccionario con presión, FC, temp, SatO2
        sintomas: Descripción de síntomas
        antecedentes: Antecedentes médicos relevantes
    
    Returns:
        Dict con nivel_urgencia, recomendaciones, diagnosticos, confianza
    """
    
    # Construir el prompt clínico
    prompt = f"""Eres un sistema experto de triaje clínico basado en el Sistema de Triaje Manchester (MTS).
    
    Evalúa al siguiente paciente y proporciona:
    1. Nivel de urgencia (bajo, moderado, alto, crítico)
    2. Recomendaciones inmediatas
    3. 3-5 diagnósticos diferenciales ordenados por probabilidad
    4. Nivel de confianza (0-100%)

    DATOS DEL PACIENTE:
    
    Signos Vitales:
    - Presión Arterial: {signos_vitales.get('presion_sistolica', 'N/A')}/{signos_vitales.get('presion_diastolica', 'N/A')} mmHg
    - Frecuencia Cardíaca: {signos_vitales.get('frecuencia_cardiaca', 'N/A')} lpm
    - Temperatura: {signos_vitales.get('temperatura', 'N/A')}°C
    - Saturación O₂: {signos_vitales.get('saturacion_o2', 'N/A')}%
    
    Síntomas Principales:
    {sintomas}
    
    Antecedentes Relevantes:
    {antecedentes if antecedentes else 'No especificados'}
    
    IMPORTANTE: Responde ÚNICAMENTE en formato JSON válido, sin texto adicional:
    {{
        "nivel_urgencia": "critico|alto|moderado|bajo",
        "recomendaciones": "texto de recomendaciones",
        "diagnosticos_diferenciales": ["diagnostico1", "diagnostico2", "diagnostico3"],
        "confianza": 95
    }}
    """
    
    # Si tenemos API key de OpenAI, usar el modelo real
    if openai_client:
        try:
            response = openai_client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "Eres un médico experto en triaje de emergencias. Analizas signos vitales y síntomas para determinar nivel de urgencia siguiendo protocolos MTS."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=500,
                response_format={"type": "json_object"}
            )
            
            # Parsear respuesta JSON
            resultado = json.loads(response.choices[0].message.content)
            
            # Validar campos requeridos
            campos_validos = ['nivel_urgencia', 'recomendaciones', 'diagnosticos_diferenciales', 'confianza']
            for campo in campos_validos:
                if campo not in resultado:
                    resultado[campo] = "No disponible" if campo != 'diagnosticos_diferenciales' else []
            
            resultado['modelo'] = OPENAI_MODEL
            resultado['timestamp'] = datetime.now().isoformat()
            
            return resultado
            
        except Exception as e:
            st.warning(f"Error con OpenAI: {e}. Usando modo simulación.")
            return _simular_triaje(signos_vitales, sintomas)
    else:
        # Modo simulación cuando no hay API key
        return _simular_triaje(signos_vitales, sintomas)

def _simular_triaje(signos_vitales: Dict, sintomas: str) -> Dict:
    """
    Simula la respuesta de IA basada en reglas clínicas básicas
    cuando OpenAI no está disponible
    """
    # Lógica de triaje simplificada
    pas = signos_vitales.get('presion_sistolica', 120)
    pad = signos_vitales.get('presion_diastolica', 80)
    fc = signos_vitales.get('frecuencia_cardiaca', 75)
    temp = signos_vitales.get('temperatura', 36.5)
    sat = signos_vitales.get('saturacion_o2', 98)
    
    puntuacion_urgencia = 0
    
    # Criterios de gravedad
    if pas > 180 or pas < 90:
        puntuacion_urgencia += 3
    if fc > 120 or fc < 50:
        puntuacion_urgencia += 3
    if temp > 39 or temp < 35:
        puntuacion_urgencia += 2
    if sat < 92:
        puntuacion_urgencia += 3
    elif sat < 95:
        puntuacion_urgencia += 1
    
    # Palabras clave en síntomas
    sintomas_lower = sintomas.lower()
    if any(word in sintomas_lower for word in ['dolor torácico', 'pecho', 'infarto']):
        puntuacion_urgencia += 3
    if any(word in sintomas_lower for word in ['no respira', 'asfixia', 'ahogo']):
        puntuacion_urgencia += 3
    if any(word in sintomas_lower for word in ['sangrado', 'hemorragia', 'sangre']):
        puntuacion_urgencia += 2
    if any(word in sintomas_lower for word in ['inconsciente', 'desmayo', 'convulsión']):
        puntuacion_urgencia += 3
    
    # Determinar nivel
    if puntuacion_urgencia >= 6:
        nivel = "critico"
        recomendaciones = "Activación inmediata de código de emergencia. Traslado a unidad de reanimación. Monitorización continua de signos vitales."
        diagnosticos = ["Shock cardiogénico", "Infarto agudo de miocardio", "Tromboembolismo pulmonar masivo"]
    elif puntuacion_urgencia >= 4:
        nivel = "alto"
        recomendaciones = "Atención prioritaria en menos de 15 minutos. Monitorización de signos vitales cada 5 minutos. Preparar acceso venoso."
        diagnosticos = ["Crisis hipertensiva", "Arritmia cardíaca", "Sepsis", "Insuficiencia respiratoria aguda"]
    elif puntuacion_urgencia >= 2:
        nivel = "moderado"
        recomendaciones = "Atención en box de observación. Control de signos vitales cada 30 minutos. Evaluación médica en próxima hora."
        diagnosticos = ["Infección urinaria", "Bronquitis aguda", "Crisis de ansiedad", "Migraña"]
    else:
        nivel = "bajo"
        recomendaciones = "Atención ambulatoria. Puede esperar en sala de espera general. Reevaluar si aparecen nuevos síntomas."
        diagnosticos = ["Resfriado común", "Contractura muscular", "Gastritis leve", "Cefalea tensional"]
    
    return {
        "nivel_urgencia": nivel,
        "recomendaciones": recomendaciones,
        "diagnosticos_diferenciales": diagnosticos,
        "confianza": 85,
        "modelo": "simulacion-reglas-clinicas",
        "timestamp": datetime.now().isoformat()
    }

def registrar_triaje_db(
    paciente_data: Dict,
    triaje_data: Dict,
    resultado_ia: Dict,
    auth
) -> bool:
    """
    Registra el triaje completo en la base de datos a través de la API
    """
    try:
        # 1. Registrar paciente
        response_pac = requests.post(
            f"{API_URL}/api/pacientes",
            json=paciente_data,
            auth=auth,
            timeout=10
        )
        
        if response_pac.status_code not in [200, 201]:
            st.error(f"Error registrando paciente: {response_pac.text}")
            return False
        
        paciente_id = response_pac.json().get('id_paciente')
        
        # 2. Registrar triaje
        triaje_data['id_paciente'] = paciente_id
        response_triaje = requests.post(
            f"{API_URL}/api/triages",
            json=triaje_data,
            auth=auth,
            timeout=10
        )
        
        if response_triaje.status_code not in [200, 201]:
            st.error(f"Error registrando triaje: {response_triaje.text}")
            return False
        
        triaje_id = response_triaje.json().get('id_triaje')
        
        # 3. Registrar resultado IA
        resultado_ia['id_triaje'] = triaje_id
        response_ia = requests.post(
            f"{API_URL}/api/resultados_ia",
            json=resultado_ia,
            auth=auth,
            timeout=10
        )
        
        if response_ia.status_code in [200, 201]:
            st.success("✅ Triaje registrado exitosamente en el sistema")
            
            # 4. Disparar webhooks de n8n (envueltos en try para no bloquear el flujo)
            try:
                # Webhook de notificación (si es urgente)
                if resultado_ia['nivel_urgencia'] in ['alto', 'critico']:
                    requests.post(
                        "http://localhost:5678/webhook/alerta-triaje",
                        json={"id_triaje": triaje_id},
                        timeout=5
                    )
                
                # Webhook de sincronización HCE
                requests.post(
                    "http://localhost:5678/webhook/sync-hce",
                    json={"id_triaje": triaje_id},
                    timeout=5
                )
            except Exception as webhook_err:
                # Solo mostrar advertencia, no fallar el registro
                st.warning(f"⚠️ Webhooks de n8n no disponibles: {webhook_err}")
            
            return True
        else:
            st.error(f"Error registrando resultado IA: {response_ia.text}")
            return False
            
    except Exception as e:
        st.error(f"Error en registro: {str(e)}")
        return False

def generar_pdf_reporte(datos: Dict, tipo: str = "gestion") -> bytes:
    """
    Genera un reporte PDF profesional con múltiples secciones.

    Args:
        datos: Dict con claves opcionales:
            - 'metricas'      : dict KPI clave->valor
            - 'tendencias'    : list[dict] con fecha/total/urgentes/sincronizados
            - 'profesionales' : list[dict] con username/total_triages/tiempo_promedio
            - 'calidad'       : dict con tasa_sincronizacion/cumplimiento_tiempo
            - 'periodo'       : str descripcion del periodo
            - 'dias'          : int numero de dias del periodo
        tipo: "gestion" u "operacional"

    Returns:
        bytes del PDF generado.
    """
    from io import BytesIO
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
        HRFlowable, KeepTogether,
    )

    # Paleta de colores institucional
    AZUL_OSCURO = colors.HexColor("#1a2744")
    AZUL_MEDIO  = colors.HexColor("#2563EB")
    AZUL_CLARO  = colors.HexColor("#EFF6FF")
    VERDE       = colors.HexColor("#16a34a")
    NARANJA     = colors.HexColor("#ea580c")
    ROJO        = colors.HexColor("#dc2626")
    GRIS_CLARO  = colors.HexColor("#F8FAFC")
    GRIS_BORDE  = colors.HexColor("#CBD5E1")
    GRIS_TEXTO  = colors.HexColor("#475569")
    BLANCO      = colors.white

    base_styles = getSampleStyleSheet()

    def _s(name, **kw):
        parent = kw.pop("parent", base_styles["Normal"])
        return ParagraphStyle(name, parent=parent, **kw)

    st_h2     = _s("H2", parent=base_styles["Heading2"], fontSize=13,
                   textColor=AZUL_OSCURO, spaceBefore=14, spaceAfter=6)
    st_norm   = _s("N",  fontSize=9, textColor=GRIS_TEXTO, leading=13)
    st_bold   = _s("B",  fontSize=9, textColor=AZUL_OSCURO, fontName="Helvetica-Bold")
    st_center = _s("C",  fontSize=9, textColor=GRIS_TEXTO, alignment=TA_CENTER)

    def _hr(color=GRIS_BORDE, thick=0.5):
        return HRFlowable(width="100%", thickness=thick, color=color, spaceAfter=8)

    def _barra(valor, maximo=100, color=AZUL_MEDIO):
        pct    = min(max(float(valor) / max(float(maximo), 1), 0), 1)
        W      = 1.6 * inch
        filled = W * pct
        vacia  = W - filled
        if filled < 0.01:
            filled = 0.01
            vacia  = W - filled
        t = Table([["", ""]], colWidths=[filled, vacia], rowHeights=[8])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (0,0), color),
            ("BACKGROUND", (1,0), (1,0), GRIS_BORDE),
            ("LEFTPADDING", (0,0),(-1,-1),0),
            ("RIGHTPADDING",(0,0),(-1,-1),0),
            ("TOPPADDING",  (0,0),(-1,-1),0),
            ("BOTTOMPADDING",(0,0),(-1,-1),0),
        ]))
        return t

    # Metadatos
    now_str  = datetime.now().strftime("%d/%m/%Y %H:%M")
    periodo  = datos.get("periodo", "Periodo no especificado")
    tipo_lbl = "Gestion" if tipo == "gestion" else "Operacional"

    def _header_footer(canvas, doc):
        canvas.saveState()
        W, H = letter
        # Banda azul oscuro
        canvas.setFillColor(AZUL_OSCURO)
        canvas.rect(0, H - 1.3*inch, W, 1.3*inch, fill=True, stroke=False)
        # Acento azul brillante
        canvas.setFillColor(AZUL_MEDIO)
        canvas.rect(0, H - 1.3*inch - 4, W, 4, fill=True, stroke=False)
        # Titulo en encabezado
        canvas.setFillColor(BLANCO)
        canvas.setFont("Helvetica-Bold", 15)
        canvas.drawString(0.6*inch, H - 0.65*inch,
                          f"Sistema de Triaje Clinico -- Reporte de {tipo_lbl}")
        canvas.setFont("Helvetica", 9)
        canvas.setFillColor(colors.HexColor("#BFDBFE"))
        canvas.drawString(0.6*inch, H - 0.95*inch,
                          f"Periodo: {periodo}   |   Generado: {now_str}")
        # Pie
        canvas.setFillColor(GRIS_TEXTO)
        canvas.setFont("Helvetica", 8)
        canvas.drawCentredString(W/2, 0.4*inch,
            f"Pagina {doc.page}  --  Sistema de Triaje IA  --  Confidencial")
        canvas.setStrokeColor(GRIS_BORDE)
        canvas.line(0.6*inch, 0.55*inch, W - 0.6*inch, 0.55*inch)
        canvas.restoreState()

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=letter,
        rightMargin=0.6*inch, leftMargin=0.6*inch,
        topMargin=1.55*inch,  bottomMargin=0.75*inch,
    )

    story = []

    # ── SECCION 1: KPIs ──────────────────────────────────────────────────────
    metricas = datos.get("metricas", {})
    story.append(Paragraph("Resumen Ejecutivo", st_h2))
    story.append(_hr(AZUL_MEDIO, 1.5))

    if metricas:
        kpi_items = list(metricas.items())
        col_w     = 6.3 * inch / min(len(kpi_items), 4)
        # Filas de hasta 4 KPIs
        for chunk_start in range(0, len(kpi_items), 4):
            chunk = kpi_items[chunk_start:chunk_start+4]
            cells_top = []
            cells_bot = []
            color_map = [AZUL_MEDIO, VERDE, NARANJA, ROJO]
            for i, (k, v) in enumerate(chunk):
                col = color_map[i % len(color_map)]
                cells_top.append(
                    Paragraph(f"<font color='{col.hexval()}'><b>{v}</b></font>",
                              _s(f"kv{chunk_start}{i}", fontSize=20,
                                 textColor=col, fontName="Helvetica-Bold",
                                 alignment=TA_CENTER))
                )
                cells_bot.append(
                    Paragraph(k.replace("_"," ").title(),
                              _s(f"kl{chunk_start}{i}", fontSize=8,
                                 textColor=GRIS_TEXTO, alignment=TA_CENTER))
                )
            n  = len(chunk)
            cw = [col_w] * n
            t  = Table([cells_top, cells_bot], colWidths=cw)
            t.setStyle(TableStyle([
                ("BOX",           (0,0),(-1,-1), 1,   GRIS_BORDE),
                ("BACKGROUND",    (0,0),(-1,-1),      GRIS_CLARO),
                ("INNERGRID",     (0,0),(-1,-1), 0.3, GRIS_BORDE),
                ("TOPPADDING",    (0,0),(-1,-1), 10),
                ("BOTTOMPADDING", (0,0),(-1,-1), 10),
                ("ALIGN",         (0,0),(-1,-1), "CENTER"),
                ("VALIGN",        (0,0),(-1,-1), "MIDDLE"),
            ]))
            story.append(t)
            story.append(Spacer(1, 6))
    else:
        story.append(Paragraph("Sin datos de metricas.", st_norm))

    story.append(Spacer(1, 12))

    # ── SECCION 2: INDICADORES DE CALIDAD ────────────────────────────────────
    calidad = datos.get("calidad", {})
    if calidad:
        story.append(KeepTogether([
            Paragraph("Indicadores de Calidad", st_h2),
            _hr(AZUL_MEDIO, 1.5),
        ]))
        indicadores = [
            ("Tasa de Sincronizacion HCE",
             float(calidad.get("tasa_sincronizacion", 0) or 0), VERDE,   95),
            ("Cumplimiento Tiempo menor a 15 min",
             float(calidad.get("cumplimiento_tiempo",  0) or 0), AZUL_MEDIO, 90),
        ]
        cal_rows = [["Indicador", "Valor", "Progreso", "Objetivo", "Estado"]]
        for nombre, valor, color, objetivo in indicadores:
            estado  = "Cumplido" if valor >= objetivo else "Por mejorar"
            ecol    = VERDE if valor >= objetivo else ROJO
            cal_rows.append([
                Paragraph(nombre, st_norm),
                Paragraph(f"<b>{valor:.1f}%</b>",
                          _s(f"cv{nombre}", fontSize=9, textColor=color,
                             fontName="Helvetica-Bold")),
                _barra(valor, 100, color),
                Paragraph(f"{objetivo}%", st_center),
                Paragraph(f"<b>{estado}</b>",
                          _s(f"ce{nombre}", fontSize=9, textColor=ecol,
                             fontName="Helvetica-Bold", alignment=TA_CENTER)),
            ])
        cal_t = Table(cal_rows,
                      colWidths=[2.2*inch, 0.8*inch, 1.7*inch, 0.8*inch, 1.1*inch])
        cal_t.setStyle(TableStyle([
            ("BACKGROUND",     (0,0),(-1,0),  AZUL_OSCURO),
            ("TEXTCOLOR",      (0,0),(-1,0),  BLANCO),
            ("FONTNAME",       (0,0),(-1,0),  "Helvetica-Bold"),
            ("FONTSIZE",       (0,0),(-1,0),  9),
            ("ROWBACKGROUNDS", (0,1),(-1,-1), [BLANCO, GRIS_CLARO]),
            ("GRID",           (0,0),(-1,-1), 0.4, GRIS_BORDE),
            ("VALIGN",         (0,0),(-1,-1), "MIDDLE"),
            ("TOPPADDING",     (0,0),(-1,-1), 7),
            ("BOTTOMPADDING",  (0,0),(-1,-1), 7),
            ("LEFTPADDING",    (0,0),(-1,-1), 8),
            ("RIGHTPADDING",   (0,0),(-1,-1), 8),
        ]))
        story.append(cal_t)
        story.append(Spacer(1, 14))

    # ── SECCION 3: TENDENCIAS DIARIAS ─────────────────────────────────────────
    tendencias = datos.get("tendencias", [])
    if tendencias:
        story.append(KeepTogether([
            Paragraph("Tendencias Diarias", st_h2),
            _hr(AZUL_MEDIO, 1.5),
        ]))
        tend_rows = [["Fecha", "Total", "Urgentes", "No Urgentes", "% Urgencia", "Sinc."]]
        for row in tendencias[:40]:
            total    = int(row.get("total",     0) or 0)
            urgentes = int(row.get("urgentes",  0) or 0)
            no_urg   = total - urgentes
            pct_urg  = f"{urgentes/total*100:.0f}%" if total else "-"
            sinc     = int(row.get("sincronizados", 0) or 0)
            fecha    = str(row.get("fecha", "-"))[:10]
            pct_val  = urgentes / total if total else 0
            col_pct  = ROJO if pct_val > 0.3 else (NARANJA if pct_val > 0.15 else VERDE)
            tend_rows.append([
                Paragraph(fecha, st_norm),
                Paragraph(f"<b>{total}</b>",
                          _s(f"tt{fecha}", fontSize=9, textColor=AZUL_OSCURO,
                             fontName="Helvetica-Bold")),
                Paragraph(str(urgentes),
                          _s(f"tu{fecha}", fontSize=9, textColor=ROJO)),
                Paragraph(str(no_urg), st_norm),
                Paragraph(pct_urg,
                          _s(f"tp{fecha}", fontSize=9, textColor=col_pct,
                             fontName="Helvetica-Bold")),
                Paragraph(str(sinc), st_norm),
            ])
        tend_t = Table(tend_rows,
                       colWidths=[1.1*inch, 0.95*inch, 0.95*inch,
                                  1.05*inch, 1.05*inch, 1.09*inch])
        tend_t.setStyle(TableStyle([
            ("BACKGROUND",     (0,0),(-1,0),  AZUL_OSCURO),
            ("TEXTCOLOR",      (0,0),(-1,0),  BLANCO),
            ("FONTNAME",       (0,0),(-1,0),  "Helvetica-Bold"),
            ("FONTSIZE",       (0,0),(-1,0),  9),
            ("ROWBACKGROUNDS", (0,1),(-1,-1), [BLANCO, GRIS_CLARO]),
            ("GRID",           (0,0),(-1,-1), 0.4, GRIS_BORDE),
            ("ALIGN",          (1,0),(-1,-1), "CENTER"),
            ("VALIGN",         (0,0),(-1,-1), "MIDDLE"),
            ("TOPPADDING",     (0,0),(-1,-1), 6),
            ("BOTTOMPADDING",  (0,0),(-1,-1), 6),
            ("LEFTPADDING",    (0,0),(-1,-1), 6),
        ]))
        story.append(tend_t)
        story.append(Spacer(1, 14))

    # ── SECCION 4: PRODUCTIVIDAD POR PROFESIONAL ──────────────────────────────
    profesionales = datos.get("profesionales", [])
    if profesionales:
        story.append(KeepTogether([
            Paragraph("Productividad por Profesional", st_h2),
            _hr(AZUL_MEDIO, 1.5),
        ]))
        prof_rows = [["Profesional", "Total Triajes", "Prom./Dia", "Tiempo Prom. (min)", "Ranking"]]
        profs_sorted = sorted(profesionales,
                              key=lambda x: int(x.get("total_triages", 0) or 0),
                              reverse=True)
        dias = max(int(datos.get("dias", 30)), 1)
        for rank, p in enumerate(profs_sorted, 1):
            total_p  = int(p.get("total_triages",   0) or 0)
            tiempo   = float(p.get("tiempo_promedio", 0) or 0)
            prom_dia = round(total_p / dias, 1)
            medal    = {1: "1ro", 2: "2do", 3: "3ro"}.get(rank, f"#{rank}")
            prof_rows.append([
                Paragraph(str(p.get("username", "-")), st_bold),
                Paragraph(f"<b>{total_p}</b>",
                          _s(f"pt{rank}", fontSize=9, textColor=AZUL_MEDIO,
                             fontName="Helvetica-Bold")),
                Paragraph(str(prom_dia), st_center),
                Paragraph(f"{tiempo:.1f}", st_center),
                Paragraph(medal,
                          _s(f"pm{rank}", fontSize=9, fontName="Helvetica-Bold",
                             textColor=AZUL_OSCURO, alignment=TA_CENTER)),
            ])
        prof_t = Table(prof_rows,
                       colWidths=[1.8*inch, 1.2*inch, 1.0*inch, 1.4*inch, 0.9*inch])
        prof_t.setStyle(TableStyle([
            ("BACKGROUND",     (0,0),(-1,0),  AZUL_OSCURO),
            ("TEXTCOLOR",      (0,0),(-1,0),  BLANCO),
            ("FONTNAME",       (0,0),(-1,0),  "Helvetica-Bold"),
            ("FONTSIZE",       (0,0),(-1,0),  9),
            ("ROWBACKGROUNDS", (0,1),(-1,-1), [BLANCO, GRIS_CLARO]),
            ("GRID",           (0,0),(-1,-1), 0.4, GRIS_BORDE),
            ("ALIGN",          (1,0),(-1,-1), "CENTER"),
            ("VALIGN",         (0,0),(-1,-1), "MIDDLE"),
            ("TOPPADDING",     (0,0),(-1,-1), 7),
            ("BOTTOMPADDING",  (0,0),(-1,-1), 7),
            ("LEFTPADDING",    (0,0),(-1,-1), 8),
        ]))
        story.append(prof_t)
        story.append(Spacer(1, 14))

    # ── NOTAS FINALES ─────────────────────────────────────────────────────────
    story.append(_hr())
    story.append(Paragraph("Notas", st_h2))
    for nota in [
        "Este reporte es CONFIDENCIAL y de uso exclusivo del personal autorizado.",
        "Los datos provienen del Sistema de Triaje IA en tiempo real.",
        f"Generado automaticamente el {now_str}.",
    ]:
        story.append(Paragraph(f"- {nota}", st_norm))
        story.append(Spacer(1, 3))

    doc.build(story, onFirstPage=_header_footer, onLaterPages=_header_footer)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes
