"""
Componentes de gráficos reutilizables para Streamlit
"""
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

def create_gauge_chart(value, title, min_val=0, max_val=100, color="blue"):
    """
    Crea un gráfico de indicador tipo velocímetro
    
    Args:
        value: Valor actual
        title: Título del gráfico
        min_val: Valor mínimo
        max_val: Valor máximo
        color: Color del indicador
    """
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=value,
        title={'text': title},
        domain={'x': [0, 1], 'y': [0, 1]},
        gauge={
            'axis': {'range': [min_val, max_val]},
            'bar': {'color': color},
            'steps': [
                {'range': [min_val, max_val*0.5], 'color': "lightgray"},
                {'range': [max_val*0.5, max_val*0.75], 'color': "gray"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': max_val*0.9
            }
        }
    ))
    
    fig.update_layout(height=250, margin=dict(l=20, r=20, t=50, b=20))
    return fig

def create_timeline_chart(data, x_col, y_col, title):
    """
    Crea un gráfico de línea temporal
    
    Args:
        data: DataFrame con los datos
        x_col: Columna para eje X (fechas)
        y_col: Columna para eje Y (valores)
        title: Título del gráfico
    """
    fig = px.line(data, x=x_col, y=y_col, title=title,
                  markers=True, line_shape='spline')
    
    fig.update_traces(
        line=dict(width=3, color='#667eea'),
        marker=dict(size=8, color='#764ba2')
    )
    
    fig.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(family="Arial, sans-serif"),
        hovermode='x unified'
    )
    
    return fig

def create_bar_chart(data, x_col, y_col, title, color_col=None):
    """
    Crea un gráfico de barras
    
    Args:
        data: DataFrame
        x_col: Columna para eje X
        y_col: Columna para eje Y
        title: Título
        color_col: Columna opcional para color
    """
    if color_col:
        fig = px.bar(data, x=x_col, y=y_col, color=color_col, title=title)
    else:
        fig = px.bar(data, x=x_col, y=y_col, title=title,
                    color_discrete_sequence=['#667eea'])
    
    fig.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(family="Arial, sans-serif")
    )
    
    return fig

def create_pie_chart(data, names_col, values_col, title, color_map=None):
    """
    Crea un gráfico de torta
    
    Args:
        data: DataFrame
        names_col: Columna con nombres
        values_col: Columna con valores
        title: Título
        color_map: Diccionario opcional de mapeo de colores
    """
    fig = px.pie(data, names=names_col, values=values_col, 
                title=title, color=names_col,
                color_discrete_map=color_map)
    
    fig.update_traces(textposition='inside', textinfo='percent+label+value')
    fig.update_layout(font=dict(family="Arial, sans-serif"))
    
    return fig