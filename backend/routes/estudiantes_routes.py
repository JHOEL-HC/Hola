from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse
from database import get_db, Database
from auth import get_current_admin, get_current_user
from models import Estudiante, EstudianteCreate, EstudianteUpdate, EstudianteDetalle, ResultadoImportacion
from auth import get_password_hash
from utils.excel_handler import ExcelHandler
from utils.pdf_handler import PDFHandler
from utils.validators import Validators
import logging
import io

router = APIRouter(prefix="/estudiantes", tags=["Estudiantes"])
logger = logging.getLogger(__name__)

@router.get("/", response_model=list[EstudianteDetalle])
async def get_estudiantes(
    skip: int = 0,
    limit: int = 100,
    current_user = Depends(get_current_user),
    db: Database = Depends(get_db)
):
    """Obtener lista de estudiantes"""
    try:
        async with db.get_connection() as conn:
            async with db.get_cursor(conn) as cursor:
                await cursor.execute(
                    """
                    SELECT e.*, s.letra_seccion, g.numero_grado
                    FROM estudiante e
                    LEFT JOIN seccion s ON e.id_seccion = s.id_seccion
                    LEFT JOIN grado g ON s.id_grado = g.id_grado
                    ORDER BY e.apellidos, e.nombres
                    LIMIT %s OFFSET %s
                    """,
                    (limit, skip)
                )
                estudiantes = await cursor.fetchall()
                return estudiantes
    except Exception as e:
        logger.error(f"Error al obtener estudiantes: {e}")
        raise HTTPException(status_code=500, detail="Error al obtener estudiantes")

@router.get("/{id_estudiante}", response_model=EstudianteDetalle)
async def get_estudiante(
    id_estudiante: int,
    current_user = Depends(get_current_user),
    db: Database = Depends(get_db)
):
    """Obtener estudiante por ID"""
    try:
        async with db.get_connection() as conn:
            async with db.get_cursor(conn) as cursor:
                await cursor.execute(
                    """
                    SELECT e.*, s.letra_seccion, g.numero_grado
                    FROM estudiante e
                    LEFT JOIN seccion s ON e.id_seccion = s.id_seccion
                    LEFT JOIN grado g ON s.id_grado = g.id_grado
                    WHERE e.id_estudiante = %s
                    """,
                    (id_estudiante,)
                )
                estudiante = await cursor.fetchone()
                if not estudiante:
                    raise HTTPException(status_code=404, detail="Estudiante no encontrado")
                return estudiante
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error al obtener estudiante: {e}")
        raise HTTPException(status_code=500, detail="Error al obtener estudiante")

@router.post("/", response_model=Estudiante)
async def crear_estudiante(
    estudiante: EstudianteCreate,
    current_user = Depends(get_current_admin),
    db: Database = Depends(get_db)
):
    """Crear nuevo estudiante"""
    try:
        # Validaciones
        is_valid, error = Validators.validar_dni(estudiante.dni)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error)
        
        is_valid, error = Validators.validar_fecha_nacimiento(estudiante.fecha_nacimiento)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error)
        
        async with db.get_connection() as conn:
            async with db.get_cursor(conn) as cursor:
                # Verificar DNI duplicado
                await cursor.execute("SELECT id_estudiante FROM estudiante WHERE dni = %s", (estudiante.dni,))
                if await cursor.fetchone():
                    raise HTTPException(status_code=400, detail="DNI ya registrado")
                
                # Insertar estudiante
                await cursor.execute(
                    """
                    INSERT INTO estudiante (dni, nombres, apellidos, fecha_nacimiento, correo_institucional, id_seccion)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    (estudiante.dni, estudiante.nombres, estudiante.apellidos, 
                     estudiante.fecha_nacimiento, estudiante.correo_institucional, estudiante.id_seccion)
                )
                id_estudiante = cursor.lastrowid
                
                # Crear usuario si se proporcionó password
                if estudiante.password:
                    password_hash = get_password_hash(estudiante.password)
                    await cursor.execute(
                        """
                        INSERT INTO usuario (username, password_hash, rol, id_referencia)
                        VALUES (%s, %s, 'estudiante', %s)
                        """,
                        (f"estudiante{id_estudiante}", password_hash, id_estudiante)
                    )
                
                await conn.commit()
                
                # Obtener estudiante creado
                await cursor.execute("SELECT * FROM estudiante WHERE id_estudiante = %s", (id_estudiante,))
                return await cursor.fetchone()
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error al crear estudiante: {e}")
        raise HTTPException(status_code=500, detail="Error al crear estudiante")

@router.put("/{id_estudiante}", response_model=Estudiante)
async def actualizar_estudiante(
    id_estudiante: int,
    estudiante: EstudianteUpdate,
    current_user = Depends(get_current_admin),
    db: Database = Depends(get_db)
):
    """Actualizar estudiante"""
    try:
        async with db.get_connection() as conn:
            async with db.get_cursor(conn) as cursor:
                # Verificar que existe
                await cursor.execute("SELECT id_estudiante FROM estudiante WHERE id_estudiante = %s", (id_estudiante,))
                if not await cursor.fetchone():
                    raise HTTPException(status_code=404, detail="Estudiante no encontrado")
                
                # Construir query dinámico
                updates = []
                params = []
                
                if estudiante.dni:
                    updates.append("dni = %s")
                    params.append(estudiante.dni)
                if estudiante.nombres:
                    updates.append("nombres = %s")
                    params.append(estudiante.nombres)
                if estudiante.apellidos:
                    updates.append("apellidos = %s")
                    params.append(estudiante.apellidos)
                if estudiante.fecha_nacimiento:
                    updates.append("fecha_nacimiento = %s")
                    params.append(estudiante.fecha_nacimiento)
                if estudiante.correo_institucional:
                    updates.append("correo_institucional = %s")
                    params.append(estudiante.correo_institucional)
                if estudiante.id_seccion:
                    updates.append("id_seccion = %s")
                    params.append(estudiante.id_seccion)
                
                if updates:
                    params.append(id_estudiante)
                    query = f"UPDATE estudiante SET {', '.join(updates)} WHERE id_estudiante = %s"
                    await cursor.execute(query, tuple(params))
                    await conn.commit()
                
                # Obtener estudiante actualizado
                await cursor.execute("SELECT * FROM estudiante WHERE id_estudiante = %s", (id_estudiante,))
                return await cursor.fetchone()
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error al actualizar estudiante: {e}")
        raise HTTPException(status_code=500, detail="Error al actualizar estudiante")

@router.delete("/{id_estudiante}")
async def eliminar_estudiante(
    id_estudiante: int,
    current_user = Depends(get_current_admin),
    db: Database = Depends(get_db)
):
    """Eliminar estudiante"""
    try:
        async with db.get_connection() as conn:
            async with db.get_cursor(conn) as cursor:
                # Verificar que existe
                await cursor.execute("SELECT id_estudiante FROM estudiante WHERE id_estudiante = %s", (id_estudiante,))
                if not await cursor.fetchone():
                    raise HTTPException(status_code=404, detail="Estudiante no encontrado")
                
                # Eliminar usuario asociado
                await cursor.execute("DELETE FROM usuario WHERE id_referencia = %s AND rol = 'estudiante'", (id_estudiante,))
                
                # Eliminar estudiante
                await cursor.execute("DELETE FROM estudiante WHERE id_estudiante = %s", (id_estudiante,))
                await conn.commit()
                
                return {"message": "Estudiante eliminado exitosamente"}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error al eliminar estudiante: {e}")
        raise HTTPException(status_code=500, detail="Error al eliminar estudiante")

@router.get("/plantilla/descargar")
async def descargar_plantilla(current_user = Depends(get_current_admin)):
    """Descargar plantilla Excel para importación"""
    try:
        excel_data = ExcelHandler.crear_plantilla_estudiantes()
        return StreamingResponse(
            io.BytesIO(excel_data),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=plantilla_estudiantes.xlsx"}
        )
    except Exception as e:
        logger.error(f"Error al generar plantilla: {e}")
        raise HTTPException(status_code=500, detail="Error al generar plantilla")

@router.post("/importar", response_model=ResultadoImportacion)
async def importar_estudiantes(
    file: UploadFile = File(...),
    current_user = Depends(get_current_admin),
    db: Database = Depends(get_db)
):
    """Importar estudiantes desde Excel"""
    try:
        # Leer archivo
        contents = await file.read()
        estudiantes = ExcelHandler.leer_estudiantes_excel(contents)
        
        insertados = 0
        omitidos = 0
        errores = []
        
        async with db.get_connection() as conn:
            async with db.get_cursor(conn) as cursor:
                for est in estudiantes:
                    if 'error' in est:
                        errores.append(est)
                        omitidos += 1
                        continue
                    
                    try:
                        # Buscar sección
                        await cursor.execute(
                            """
                            SELECT s.id_seccion FROM seccion s
                            JOIN grado g ON s.id_grado = g.id_grado
                            WHERE g.numero_grado = %s AND s.letra_seccion = %s
                            """,
                            (est['numero_grado'], est['letra_seccion'])
                        )
                        seccion = await cursor.fetchone()
                        
                        if not seccion:
                            errores.append({"fila": est['fila'], "error": f"Grado {est['numero_grado']} Sección {est['letra_seccion']} no existe"})
                            omitidos += 1
                            continue
                        
                        # Verificar DNI duplicado
                        await cursor.execute("SELECT id_estudiante FROM estudiante WHERE dni = %s", (est['dni'],))
                        if await cursor.fetchone():
                            errores.append({"fila": est['fila'], "error": f"DNI {est['dni']} ya existe"})
                            omitidos += 1
                            continue
                        
                        # Insertar
                        await cursor.execute(
                            """
                            INSERT INTO estudiante (dni, nombres, apellidos, fecha_nacimiento, correo_institucional, id_seccion)
                            VALUES (%s, %s, %s, %s, %s, %s)
                            """,
                            (est['dni'], est['nombres'], est['apellidos'], est['fecha_nacimiento'],
                             est['correo_institucional'], seccion['id_seccion'])
                        )
                        insertados += 1
                    
                    except Exception as e:
                        errores.append({"fila": est.get('fila', '?'), "error": str(e)})
                        omitidos += 1
                
                await conn.commit()
        
        return ResultadoImportacion(
            total_registros=len(estudiantes),
            insertados=insertados,
            omitidos=omitidos,
            errores=errores
        )
    
    except Exception as e:
        logger.error(f"Error al importar estudiantes: {e}")
        raise HTTPException(status_code=500, detail=f"Error al importar: {str(e)}")
