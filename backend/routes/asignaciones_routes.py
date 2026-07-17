from fastapi import APIRouter, Depends, HTTPException
from database import get_db, Database
from auth import get_current_admin, get_current_user
from models import AsignacionAcademica, AsignacionAcademicaCreate, AsignacionAcademicaDetalle

router = APIRouter(prefix="/asignaciones", tags=["Asignaciones"])

@router.get("/", response_model=list[AsignacionAcademicaDetalle])
async def get_asignaciones(current_user = Depends(get_current_user), db: Database = Depends(get_db)):
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            query = """
                SELECT aa.*, 
                    CONCAT(d.nombres, ' ', d.apellidos) as nombre_docente,
                    c.nombre_curso,
                    g.numero_grado,
                    s.letra_seccion
                FROM asignacion_academica aa
                JOIN docente d ON aa.id_docente = d.id_docente
                JOIN curso c ON aa.id_curso = c.id_curso
                JOIN grado g ON aa.id_grado = g.id_grado
                JOIN seccion s ON aa.id_seccion = s.id_seccion
                ORDER BY aa.anio_lectivo DESC, g.numero_grado, s.letra_seccion
            """
            # Filtrar por docente si no es admin
            if current_user.rol == 'docente':
                query = query.replace("ORDER BY", "WHERE aa.id_docente = (SELECT id_referencia FROM usuario WHERE id_usuario = %s) ORDER BY")
                await cursor.execute(query, (current_user.id_usuario,))
            else:
                await cursor.execute(query)
            
            return await cursor.fetchall()

@router.post("/", response_model=AsignacionAcademica)
async def crear_asignacion(asignacion: AsignacionAcademicaCreate, current_user = Depends(get_current_admin), db: Database = Depends(get_db)):
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            await cursor.execute(
                """
                INSERT INTO asignacion_academica (id_docente, id_curso, id_grado, id_seccion, anio_lectivo)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (asignacion.id_docente, asignacion.id_curso, asignacion.id_grado, asignacion.id_seccion, asignacion.anio_lectivo)
            )
            id_asignacion = cursor.lastrowid
            await conn.commit()
            await cursor.execute("SELECT * FROM asignacion_academica WHERE id_asignacion = %s", (id_asignacion,))
            return await cursor.fetchone()

@router.delete("/{id_asignacion}")
async def eliminar_asignacion(id_asignacion: int, current_user = Depends(get_current_admin), db: Database = Depends(get_db)):
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            await cursor.execute("DELETE FROM asignacion_academica WHERE id_asignacion = %s", (id_asignacion,))
            await conn.commit()
            return {"message": "Asignación eliminada exitosamente"}
