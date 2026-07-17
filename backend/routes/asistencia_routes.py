from fastapi import APIRouter, Depends, HTTPException
from database import get_db, Database
from auth import get_current_user, get_current_docente
from models import RegistroAsistenciaCompleto, DetalleAsistenciaUpdate, Asistencia
from datetime import date

router = APIRouter(prefix="/asistencia", tags=["Asistencia"])

@router.post("/registrar")
async def registrar_asistencia(
    registro: RegistroAsistenciaCompleto,
    current_user = Depends(get_current_docente),
    db: Database = Depends(get_db)
):
    """Registrar asistencia completa"""
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            # Verificar que no exista asistencia para esa asignación y fecha
            await cursor.execute(
                "SELECT id_asistencia FROM asistencia WHERE id_asignacion = %s AND fecha = %s",
                (registro.id_asignacion, registro.fecha)
            )
            if await cursor.fetchone():
                raise HTTPException(status_code=400, detail="Ya existe asistencia registrada para esta fecha")
            
            # Crear registro de asistencia
            await cursor.execute(
                "INSERT INTO asistencia (fecha, hora_inicio, id_asignacion) VALUES (%s, %s, %s)",
                (registro.fecha, registro.hora_inicio, registro.id_asignacion)
            )
            id_asistencia = cursor.lastrowid
            
            # Insertar detalles de asistencia
            for estudiante in registro.estudiantes:
                await cursor.execute(
                    """
                    INSERT INTO detalle_asistencia (estado, observacion, id_asistencia, id_estudiante)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (estudiante.estado.value, estudiante.observacion, id_asistencia, estudiante.id_estudiante)
                )
            
            await conn.commit()
            return {"message": "Asistencia registrada exitosamente", "id_asistencia": id_asistencia}

@router.get("/estudiantes/{id_asignacion}")
async def get_estudiantes_por_asignacion(
    id_asignacion: int,
    current_user = Depends(get_current_docente),
    db: Database = Depends(get_db)
):
    """Obtener estudiantes de una asignación para registrar asistencia"""
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            await cursor.execute(
                """
                SELECT e.id_estudiante, e.dni, e.nombres, e.apellidos
                FROM estudiante e
                JOIN seccion s ON e.id_seccion = s.id_seccion
                JOIN asignacion_academica aa ON s.id_seccion = aa.id_seccion AND s.id_grado = aa.id_grado
                WHERE aa.id_asignacion = %s
                ORDER BY e.apellidos, e.nombres
                """,
                (id_asignacion,)
            )
            return await cursor.fetchall()

@router.get("/historial")
async def get_historial_asistencia(
    fecha_inicio: date = None,
    fecha_fin: date = None,
    id_estudiante: int = None,
    id_curso: int = None,
    skip: int = 0,
    limit: int = 100,
    current_user = Depends(get_current_user),
    db: Database = Depends(get_db)
):
    """Obtener historial de asistencia con filtros"""
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            query = """
                SELECT 
                    a.fecha,
                    a.hora_inicio,
                    da.estado,
                    da.observacion,
                    e.nombres,
                    e.apellidos,
                    e.dni,
                    c.nombre_curso,
                    g.numero_grado,
                    s.letra_seccion,
                    CONCAT(d.nombres, ' ', d.apellidos) as docente
                FROM detalle_asistencia da
                JOIN asistencia a ON da.id_asistencia = a.id_asistencia
                JOIN estudiante e ON da.id_estudiante = e.id_estudiante
                JOIN asignacion_academica aa ON a.id_asignacion = aa.id_asignacion
                JOIN curso c ON aa.id_curso = c.id_curso
                JOIN grado g ON aa.id_grado = g.id_grado
                JOIN seccion s ON aa.id_seccion = s.id_seccion
                JOIN docente d ON aa.id_docente = d.id_docente
                WHERE 1=1
            """
            params = []
            
            if fecha_inicio:
                query += " AND a.fecha >= %s"
                params.append(fecha_inicio)
            if fecha_fin:
                query += " AND a.fecha <= %s"
                params.append(fecha_fin)
            if id_estudiante:
                query += " AND da.id_estudiante = %s"
                params.append(id_estudiante)
            elif current_user.rol == 'estudiante' and current_user.id_referencia:
                query += " AND da.id_estudiante = %s"
                params.append(current_user.id_referencia)
            if id_curso:
                query += " AND aa.id_curso = %s"
                params.append(id_curso)
            
            query += " ORDER BY a.fecha DESC LIMIT %s OFFSET %s"
            params.extend([limit, skip])
            
            await cursor.execute(query, tuple(params))
            return await cursor.fetchall()

@router.put("/detalle/{id_detalle}")
async def actualizar_detalle_asistencia(
    id_detalle: int,
    detalle: DetalleAsistenciaUpdate,
    current_user = Depends(get_current_user),
    db: Database = Depends(get_db)
):
    """Actualizar detalle de asistencia (para justificaciones y correcciones)"""
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            updates = []
            params = []
            
            if detalle.estado:
                updates.append("estado = %s")
                params.append(detalle.estado.value)
            if detalle.observacion is not None:
                updates.append("observacion = %s")
                params.append(detalle.observacion)
            
            if updates:
                params.append(id_detalle)
                await cursor.execute(
                    f"UPDATE detalle_asistencia SET {', '.join(updates)} WHERE id_detalle = %s",
                    tuple(params)
                )
                await conn.commit()
            
            return {"message": "Asistencia actualizada exitosamente"}

@router.get("/estudiante/estadisticas")
async def get_estadisticas_estudiante(
    current_user = Depends(get_current_user),
    db: Database = Depends(get_db)
):
    """Estadísticas de asistencia del estudiante actual"""
    if current_user.rol != 'estudiante':
        raise HTTPException(status_code=403, detail="Solo para estudiantes")
    
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            id_estudiante = current_user.id_referencia
            
            # Total de registros
            await cursor.execute(
                "SELECT COUNT(*) as total FROM detalle_asistencia WHERE id_estudiante = %s",
                (id_estudiante,)
            )
            total = (await cursor.fetchone())['total']
            
            # Por estado
            await cursor.execute(
                """
                SELECT estado, COUNT(*) as cantidad
                FROM detalle_asistencia
                WHERE id_estudiante = %s
                GROUP BY estado
                """,
                (id_estudiante,)
            )
            por_estado = await cursor.fetchall()
            
            # Calcular porcentaje
            asistencias = sum(r['cantidad'] for r in por_estado if r['estado'] in ['Asistió', 'Tardanza'])
            porcentaje = (asistencias / total * 100) if total > 0 else 0
            
            return {
                "total_registros": total,
                "por_estado": por_estado,
                "porcentaje_asistencia": round(porcentaje, 2)
            }
