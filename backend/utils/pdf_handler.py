from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from datetime import datetime
from typing import List, Dict
import io

class PDFHandler:
    
    @staticmethod
    def crear_reporte_asistencia(data: List[Dict], titulo: str, filtros: dict = None, usuario: str = None) -> bytes:
        """
        Crear reporte PDF de asistencia
        """
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
        
        # Contenedor de elementos
        elements = []
        styles = getSampleStyleSheet()
        
        # Estilo personalizado para título
        titulo_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#1a73e8'),
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        # Estilo para subtítulo
        subtitulo_style = ParagraphStyle(
            'CustomSubtitle',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.grey,
            spaceAfter=20,
            alignment=TA_CENTER
        )
        
        # Encabezado
        elements.append(Paragraph("INSTITUCIÓN EDUCATIVA HONORIS SCHOOL", titulo_style))
        elements.append(Paragraph("Sistema de Control de Asistencia", subtitulo_style))
        elements.append(Spacer(1, 0.2*inch))
        
        # Título del reporte
        elements.append(Paragraph(titulo, styles['Heading2']))
        elements.append(Spacer(1, 0.1*inch))
        
        # Información del reporte
        info_text = f"<b>Fecha de generación:</b> {datetime.now().strftime('%d/%m/%Y %H:%M')}<br/>"
        if usuario:
            info_text += f"<b>Generado por:</b> {usuario}<br/>"
        if filtros:
            info_text += "<b>Filtros aplicados:</b> "
            filtros_texto = []
            for key, value in filtros.items():
                if value:
                    filtros_texto.append(f"{key}: {value}")
            info_text += ", ".join(filtros_texto) if filtros_texto else "Ninguno"
        
        elements.append(Paragraph(info_text, styles['Normal']))
        elements.append(Spacer(1, 0.2*inch))
        
        # Tabla de datos
        if data:
            # Preparar datos para la tabla
            headers = list(data[0].keys())
            table_data = [headers]
            
            for row in data:
                table_data.append([str(row.get(h, '')) for h in headers])
            
            # Crear tabla
            table = Table(table_data, repeatRows=1)
            table.setStyle(TableStyle([
                # Encabezado
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a73e8')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                # Cuerpo
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')])
            ]))
            
            elements.append(table)
        else:
            elements.append(Paragraph("No hay datos para mostrar", styles['Normal']))
        
        # Pie de página
        elements.append(Spacer(1, 0.3*inch))
        footer_text = f"<i>Página 1 - Honoris School © {datetime.now().year}</i>"
        elements.append(Paragraph(footer_text, subtitulo_style))
        
        # Construir PDF
        doc.build(elements)
        buffer.seek(0)
        return buffer.getvalue()
    
    @staticmethod
    def crear_reporte_estudiantes(estudiantes: List[Dict], usuario: str = None) -> bytes:
        """
        Crear reporte PDF de estudiantes
        """
        data_formateada = []
        for est in estudiantes:
            data_formateada.append({
                'DNI': est.get('dni', ''),
                'Nombres': est.get('nombres', ''),
                'Apellidos': est.get('apellidos', ''),
                'Fecha Nac.': est.get('fecha_nacimiento', ''),
                'Grado': est.get('numero_grado', ''),
                'Sección': est.get('letra_seccion', '')
            })
        
        return PDFHandler.crear_reporte_asistencia(
            data_formateada,
            "LISTADO DE ESTUDIANTES",
            usuario=usuario
        )