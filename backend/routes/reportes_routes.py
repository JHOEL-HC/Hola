from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from database import get_db, Database
from auth import get_current_user
from models import FiltroReporte
from utils.excel_handler import ExcelHandler
from utils.pdf_handler import PDFHandler
from datetime import date
import io

router = APIRouter(prefix="/reportes", tags=["Reportes"])

@router.post("/asistencia/excel")
async def exportar_asistencia_excel(
    filtro: FiltroReporte,
    current_user = Depends(get_current_user),
    db: Database = Depends(get_db)
):
    """Exportar reporte de asistencia a Excel"""
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            query = """
                SELECT 
                    a.fecha,
                    c.nombre_curso as Curso,
                    CONCAT(g.numero_grado, s.letra_seccion) as Grado,
                    e.dni as DNI,
                    CONCAT(e.nombres, ' ', e.apellidos) as Estudiante,
                    da.estado as Estado,
                    da.observacion as Observación
                FROM detalle_asistencia da
                JOIN asistencia a ON da.id_asistencia = a.id_asistencia
                JOIN estudiante e ON da.id_estudiante = e.id_estudiante
                JOIN asignacion_academica aa ON a.id_asignacion = aa.id_asignacion
                JOIN curso c ON aa.id_curso = c.id_curso
                JOIN grado g ON aa.id_grado = g.id_grado
                JOIN seccion s ON aa.id_seccion = s.id_seccion
                WHERE 1=1
            """
            params = []
            
            if filtro.fecha_inicio:
                query += " AND a.fecha >= %s"
                params.append(filtro.fecha_inicio)
            if filtro.fecha_fin:
                query += " AND a.fecha <= %s"
                params.append(filtro.fecha_fin)
            if filtro.id_curso:
                query += " AND aa.id_curso = %s"
                params.append(filtro.id_curso)
            if filtro.id_estudiante:
                query += " AND da.id_estudiante = %s"
                params.append(filtro.id_estudiante)
            if filtro.estado:
                query += " AND da.estado = %s"
                params.append(filtro.estado.value)
            
            query += " ORDER BY a.fecha DESC"
            
            await cursor.execute(query, tuple(params))
            resultados = await cursor.fetchall()
            
            excel_data = ExcelHandler.exportar_a_excel(resultados, "Asistencia")
            
            return StreamingResponse(
                io.BytesIO(excel_data),
                media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                headers={"Content-Disposition": "attachment; filename=reporte_asistencia.xlsx"}
            )

@router.post("/asistencia/pdf")
async def exportar_asistencia_pdf(
    filtro: FiltroReporte,
    current_user = Depends(get_current_user),
    db: Database = Depends(get_db)
):
    """Exportar reporte de asistencia a PDF"""
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            query = """
                SELECT 
                    a.fecha as Fecha,
                    c.nombre_curso as Curso,
                    e.dni as DNI,
                    CONCAT(e.nombres, ' ', e.apellidos) as Estudiante,
                    da.estado as Estado
                FROM detalle_asistencia da
                JOIN asistencia a ON da.id_asistencia = a.id_asistencia
                JOIN estudiante e ON da.id_estudiante = e.id_estudiante
                JOIN asignacion_academica aa ON a.id_asignacion = aa.id_asignacion
                JOIN curso c ON aa.id_curso = c.id_curso
                WHERE 1=1
            """
            params = []
            
            if filtro.fecha_inicio:
                query += " AND a.fecha >= %s"
                params.append(filtro.fecha_inicio)
            if filtro.fecha_fin:
                query += " AND a.fecha <= %s"
                params.append(filtro.fecha_fin)
            if filtro.id_curso:
                query += " AND aa.id_curso = %s"
                params.append(filtro.id_curso)
            
            query += " ORDER BY a.fecha DESC LIMIT 500"
            
            await cursor.execute(query, tuple(params))
            resultados = await cursor.fetchall()
            
            pdf_data = PDFHandler.crear_reporte_asistencia(
                resultados,
                "REPORTE DE ASISTENCIA",
                usuario=current_user.username
            )
            
            return StreamingResponse(
                io.BytesIO(pdf_data),
                media_type="application/pdf",
                headers={"Content-Disposition": "attachment; filename=reporte_asistencia.pdf"}
            )

@router.get("/estudiantes/excel")
async def exportar_estudiantes_excel(
    current_user = Depends(get_current_user),
    db: Database = Depends(get_db)
):
    """Exportar listado de estudiantes a Excel"""
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            await cursor.execute(
                """
                SELECT 
                    e.dni as DNI,
                    e.nombres as Nombres,
                    e.apellidos as Apellidos,
                    e.fecha_nacimiento as 'Fecha Nacimiento',
                    e.correo_institucional as Correo,
                    g.numero_grado as Grado,
                    s.letra_seccion as 'Sección'
                FROM estudiante e
                JOIN seccion s ON e.id_seccion = s.id_seccion
                JOIN grado g ON s.id_grado = g.id_grado
                ORDER BY e.apellidos, e.nombres
                """
            )
            estudiantes = await cursor.fetchall()
            
            excel_data = ExcelHandler.exportar_a_excel(estudiantes, "Estudiantes")
            
            return StreamingResponse(
                io.BytesIO(excel_data),
                media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                headers={"Content-Disposition": "attachment; filename=estudiantes.xlsx"}
            )
