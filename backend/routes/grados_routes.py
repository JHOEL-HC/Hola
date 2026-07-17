from fastapi import APIRouter, Depends, HTTPException
from database import get_db, Database
from auth import get_current_admin, get_current_user
from models import Grado, GradoCreate

router = APIRouter(prefix="/grados", tags=["Grados"])

@router.get("/", response_model=list[Grado])
async def get_grados(current_user = Depends(get_current_user), db: Database = Depends(get_db)):
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            await cursor.execute("SELECT * FROM grado ORDER BY numero_grado")
            return await cursor.fetchall()

@router.post("/", response_model=Grado)
async def crear_grado(grado: GradoCreate, current_user = Depends(get_current_admin), db: Database = Depends(get_db)):
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            await cursor.execute("INSERT INTO grado (numero_grado) VALUES (%s)", (grado.numero_grado,))
            id_grado = cursor.lastrowid
            await conn.commit()
            await cursor.execute("SELECT * FROM grado WHERE id_grado = %s", (id_grado,))
            return await cursor.fetchone()

@router.delete("/{id_grado}")
async def eliminar_grado(id_grado: int, current_user = Depends(get_current_admin), db: Database = Depends(get_db)):
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            await cursor.execute("DELETE FROM grado WHERE id_grado = %s", (id_grado,))
            await conn.commit()
            return {"message": "Grado eliminado exitosamente"}
