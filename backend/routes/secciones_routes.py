from fastapi import APIRouter, Depends, HTTPException
from database import get_db, Database
from auth import get_current_admin, get_current_user
from models import Seccion, SeccionCreate, SeccionDetalle

router = APIRouter(prefix="/secciones", tags=["Secciones"])

@router.get("/", response_model=list[SeccionDetalle])
async def get_secciones(current_user = Depends(get_current_user), db: Database = Depends(get_db)):
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            await cursor.execute(
                """
                SELECT s.*, g.numero_grado 
                FROM seccion s 
                JOIN grado g ON s.id_grado = g.id_grado 
                ORDER BY g.numero_grado, s.letra_seccion
                """
            )
            return await cursor.fetchall()

@router.post("/", response_model=Seccion)
async def crear_seccion(seccion: SeccionCreate, current_user = Depends(get_current_admin), db: Database = Depends(get_db)):
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            await cursor.execute(
                "INSERT INTO seccion (letra_seccion, id_grado) VALUES (%s, %s)",
                (seccion.letra_seccion, seccion.id_grado)
            )
            id_seccion = cursor.lastrowid
            await conn.commit()
            await cursor.execute("SELECT * FROM seccion WHERE id_seccion = %s", (id_seccion,))
            return await cursor.fetchone()

@router.delete("/{id_seccion}")
async def eliminar_seccion(id_seccion: int, current_user = Depends(get_current_admin), db: Database = Depends(get_db)):
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            await cursor.execute("DELETE FROM seccion WHERE id_seccion = %s", (id_seccion,))
            await conn.commit()
            return {"message": "Sección eliminada exitosamente"}
