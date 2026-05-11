"""
Generador de reportes PDF para el sistema de triaje
"""
import streamlit as st
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from io import BytesIO
from datetime import datetime
import pandas as pd

class ReportGenerator:
    """Generador de reportes PDF del sistema de triaje"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Configura estilos personalizados"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            textColor=colors.HexColor('#2D8B8B'),
            alignment=TA_CENTER
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=20,
            textColor=colors.HexColor('#6C5B7B')
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=8
        ))
    
    def _create_header(self, story, title, subtitle=None):
        """Agrega encabezado al reporte"""
        # Logo (placeholder)
        story.append(Paragraph("SISTEMA DE TRIAJE CLÍNICO", self.styles['CustomTitle']))
        
        if subtitle:
            story.append(Paragraph(subtitle, self.styles['CustomSubtitle']))
        
        # Fecha de generación
        fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
        story.append(Paragraph(f"Generado: {fecha}", self.styles['CustomBody']))
        story.append(Spacer(1, 20))
    
    def _create_metrics_table(self, story, metrics_dict):
        """Crea tabla de métricas"""
        story.append(Paragraph("Resumen de Métricas", self.styles['CustomSubtitle']))
        
        table_data = [['Métrica', 'Valor']]
        for key, value in metrics_dict.items():
            table_data.append([key.replace('_', ' ').title(), str(value)])
        
        table = Table(table_data, colWidths=[3*inch, 3*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2D8B8B')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F0F2F6')])
        ]))
        
        story.append(table)
        story.append(Spacer(1, 20))
    
    def _create_dataframe_table(self, story, df, title):
        """Crea tabla desde un DataFrame"""
        if title:
            story.append(Paragraph(title, self.styles['CustomSubtitle']))
        
        # Convertir DataFrame a lista para tabla
        table_data = [df.columns.tolist()]
        table_data.extend(df.values.tolist())
        
        # Calcular ancho de columnas
        col_widths = [2*inch] * len(df.columns)
        
        table = Table(table_data, colWidths=col_widths, repeatRows=1)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2D8B8B')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F0F2F6')])
        ]))
        
        story.append(table)
        story.append(Spacer(1, 20))
    
    def generate_operational_report(self, metrics, ultimos_triages):
        """
        Genera reporte operacional
        
        Args:
            metrics: Diccionario con métricas del día
            ultimos_triages: DataFrame con últimos triajes
        """
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )
        
        story = []
        
        # Encabezado
        self._create_header(story, "Reporte Operacional Diario", 
                           f"Fecha: {datetime.now().strftime('%d/%m/%Y')}")
        
        # Métricas del día
        self._create_metrics_table(story, metrics)
        
        # Últimos triajes
        if ultimos_triages is not None and not ultimos_triages.empty:
            self._create_dataframe_table(story, ultimos_triages.head(20), 
                                        "Últimos 20 Triajes Registrados")
        
        doc.build(story)
        pdf_bytes = buffer.getvalue()
        buffer.close()
        
        return pdf_bytes
    
    def generate_management_report(self, kpis, tendencias_df, profesionales_df):
        """
        Genera reporte de gestión
        
        Args:
            kpis: Diccionario con KPIs
            tendencias_df: DataFrame con tendencias
            profesionales_df: DataFrame con métricas por profesional
        """
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )
        
        story = []
        
        # Encabezado
        self._create_header(story, "Reporte de Gestión", 
                           f"Período: {datetime.now().strftime('%B %Y')}")
        
        # KPIs
        self._create_metrics_table(story, kpis)
        
        # Tendencias
        if tendencias_df is not None and not tendencias_df.empty:
            self._create_dataframe_table(story, tendencias_df, 
                                        "Tendencias Semanales")
        
        # Por profesional
        if profesionales_df is not None and not profesionales_df.empty:
            self._create_dataframe_table(story, profesionales_df, 
                                        "Métricas por Profesional")
        
        doc.build(story)
        pdf_bytes = buffer.getvalue()
        buffer.close()
        
        return pdf_bytes

def download_pdf_button(pdf_bytes, filename, button_text="📥 Descargar PDF"):
    """
    Crea botón de descarga para PDF
    
    Args:
        pdf_bytes: Bytes del PDF
        filename: Nombre del archivo
        button_text: Texto del botón
    """
    st.download_button(
        label=button_text,
        data=pdf_bytes,
        file_name=filename,
        mime='application/pdf'
    )