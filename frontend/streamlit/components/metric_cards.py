"""
Componentes de tarjetas métricas reutilizables
"""
import streamlit as st

def metric_card(title, value, delta=None, delta_color="normal", 
                background="white", icon="📊", border_color="#667eea"):
    """
    Crea una tarjeta métrica estilizada
    
    Args:
        title: Título de la métrica
        value: Valor principal
        delta: Cambio o valor secundario
        delta_color: Color del delta ("normal", "inverse", "off")
        background: Color de fondo
        icon: Emoji o icono
        border_color: Color del borde izquierdo
    """
    html = f"""
    <div style="
        background: {background};
        border-radius: 15px;
        padding: 20px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        border-left: 5px solid {border_color};
        transition: transform 0.3s;
        cursor: pointer;
        margin-bottom: 10px;
    "
    onmouseover="this.style.transform='translateY(-5px)'"
    onmouseout="this.style.transform='translateY(0)'">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div>
                <p style="color: #666; margin: 0; font-size: 0.9rem;">{title}</p>
                <h2 style="margin: 5px 0; color: #333; font-size: 2rem;">{value}</h2>
                {f'<small style="color: {"green" if delta_color != "inverse" else "red"};">{delta}</small>' if delta else ''}
            </div>
            <div style="font-size: 2.5rem; opacity: 0.3;">{icon}</div>
        </div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

def alert_card(level, message, details=None):
    """
    Crea una tarjeta de alerta según nivel de urgencia
    
    Args:
        level: "critico", "alto", "moderado", "bajo"
        message: Mensaje principal
        details: Detalles adicionales
    """
    colors = {
        'critico': {'bg': '#FFE5E5', 'border': '#FF4136', 'text': '#CC0000', 'icon': '🔴'},
        'alto': {'bg': '#FFF3E0', 'border': '#FF851B', 'text': '#E65100', 'icon': '🟠'},
        'moderado': {'bg': '#E3F2FD', 'border': '#0074D9', 'text': '#003C8F', 'icon': '🟡'},
        'bajo': {'bg': '#E8F5E9', 'border': '#2ECC40', 'text': '#1B5E20', 'icon': '🟢'}
    }
    
    style = colors.get(level, colors['moderado'])
    
    html = f"""
    <div style="
        background: {style['bg']};
        border: 2px solid {style['border']};
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
    ">
        <p style="color: {style['text']}; margin: 0; font-weight: bold;">
            {style['icon']} {message}
        </p>
        {f'<p style="color: #666; margin: 5px 0 0 0; font-size: 0.9rem;">{details}</p>' if details else ''}
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

def stat_row(metrics_list):
    """
    Crea una fila de métricas pequeñas
    
    Args:
        metrics_list: Lista de tuplas (label, value)
    """
    cols = st.columns(len(metrics_list))
    
    for col, (label, value) in zip(cols, metrics_list):
        with col:
            st.metric(label=label, value=value)