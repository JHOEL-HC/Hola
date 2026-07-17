from fastapi import APIRouter, Depends, HTTPException
from database import get_db, Database
from auth import get_current_user
from models import EstadisticasDashboard
import logging

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])
logger = logging.getLogger(__name__)

@router.get("/estadisticas", response_model=EstadisticasDashboard)
async def get_estadisticas(
    current_user = Depends(get_current_user),
    db: Database = Depends(get_db)
):
    """
    Obtener estadísticas para el dashboard
    """
    try:
        async with db.get_connection() as conn:
            async with db.get_cursor(conn) as cursor:
                # Total estudiantes
                await cursor.execute("SELECT COUNT(*) as total FROM estudiante")
                result = await cursor.fetchone()
                total_estudiantes = result['total'] if result else 0
                
                # Total docentes
                await cursor.execute("SELECT COUNT(*) as total FROM docente")
                result = await cursor.fetchone()
                total_docentes = result['total'] if result else 0
                
                # Total cursos
                await cursor.execute("SELECT COUNT(*) as total FROM curso")
                result = await cursor.fetchone()
                total_cursos = result['total'] if result else 0
                
                # Total asistencias
                await cursor.execute("SELECT COUNT(*) as total FROM detalle_asistencia")
                result = await cursor.fetchone()
                total_asistencias = result['total'] if result else 0
                
                # Total tardanzas
                await cursor.execute("SELECT COUNT(*) as total FROM detalle_asistencia WHERE estado = 'Tardanza'")
                result = await cursor.fetchone()
                total_tardanzas = result['total'] if result else 0
                
                # Total faltas
                await cursor.execute("SELECT COUNT(*) as total FROM detalle_asistencia WHERE estado = 'Falta'")
                result = await cursor.fetchone()
                total_faltas = result['total'] if result else 0
                
                # Porcentaje de asistencia
                await cursor.execute(
                    "SELECT COUNT(*) as asistieron FROM detalle_asistencia WHERE estado IN ('Asistió', 'Tardanza')"
                )
                result = await cursor.fetchone()
                asistieron = result['asistieron'] if result else 0
                
                porcentaje = (asistieron / total_asistencias * 100) if total_asistencias > 0 else 0
                
                return EstadisticasDashboard(
                    total_estudiantes=total_estudiantes,
                    total_docentes=total_docentes,
                    total_cursos=total_cursos,
                    total_asistencias=total_asistencias,
                    total_tardanzas=total_tardanzas,
                    total_faltas=total_faltas,
                    porcentaje_asistencia=round(porcentaje, 2)
                )
    
    except Exception as e:
        logger.error(f"Error al obtener estadísticas: {e}")
        raise HTTPException(status_code=500, detail="Error al obtener estadísticas")

@router.get("/grafico-asistencia")
async def get_grafico_asistencia(
    current_user = Depends(get_current_user),
    db: Database = Depends(get_db)
):
    """
    Obtener datos para gráfico de asistencia por estado
    """
    try:
        async with db.get_connection() as conn:
            async with db.get_cursor(conn) as cursor:
                await cursor.execute(
                    """
                    SELECT estado, COUNT(*) as cantidad
                    FROM detalle_asistencia
                    GROUP BY estado
                    """
                )
                resultados = await cursor.fetchall()
                
                return [{"estado": r['estado'], "cantidad": r['cantidad']} for r in resultados]
    
    except Exception as e:
        logger.error(f"Error al obtener datos del gráfico: {e}")
        raise HTTPException(status_code=500, detail="Error al obtener datos del gráfico")

@router.get("/grafico-asistencia-mes")
async def get_grafico_asistencia_mes(
    current_user = Depends(get_current_user),
    db: Database = Depends(get_db)
):
    """
    Obtener datos de asistencia por mes
    """
    try:
        async with db.get_connection() as conn:
            async with db.get_cursor(conn) as cursor:
                await cursor.execute(
                    """
                    SELECT 
                        DATE_FORMAT(a.fecha, '%Y-%m') as mes,
                        COUNT(CASE WHEN da.estado = 'Asistió' THEN 1 END) as asistencias,
                        COUNT(CASE WHEN da.estado = 'Tardanza' THEN 1 END) as tardanzas,
                        COUNT(CASE WHEN da.estado = 'Falta' THEN 1 END) as faltas
                    FROM asistencia a
                    JOIN detalle_asistencia da ON a.id_asistencia = da.id_asistencia
                    GROUP BY DATE_FORMAT(a.fecha, '%Y-%m')
                    ORDER BY mes DESC
                    LIMIT 12
                    """
                )
                resultados = await cursor.fetchall()
                
                return resultados
    
    except Exception as e:
        logger.error(f"Error al obtener datos mensuales: {e}")
        raise HTTPException(status_code=500, detail="Error al obtener datos mensuales")