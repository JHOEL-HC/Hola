from fastapi import APIRouter, Depends, HTTPException
from database import get_db, Database
from auth import get_current_admin, get_current_user, get_password_hash
from models import Docente, DocenteCreate, DocenteUpdate
import logging

router = APIRouter(prefix="/docentes", tags=["Docentes"])
logger = logging.getLogger(__name__)

@router.get("/", response_model=list[Docente])
async def get_docentes(skip: int = 0, limit: int = 100, current_user = Depends(get_current_user), db: Database = Depends(get_db)):
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            await cursor.execute("SELECT * FROM docente ORDER BY apellidos, nombres LIMIT %s OFFSET %s", (limit, skip))
            return await cursor.fetchall()

@router.get("/{id_docente}", response_model=Docente)
async def get_docente(id_docente: int, current_user = Depends(get_current_user), db: Database = Depends(get_db)):
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            await cursor.execute("SELECT * FROM docente WHERE id_docente = %s", (id_docente,))
            docente = await cursor.fetchone()
            if not docente:
                raise HTTPException(status_code=404, detail="Docente no encontrado")
            return docente

@router.post("/", response_model=Docente)
async def crear_docente(docente: DocenteCreate, current_user = Depends(get_current_admin), db: Database = Depends(get_db)):
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            await cursor.execute("SELECT id_docente FROM docente WHERE dni = %s", (docente.dni,))
            if await cursor.fetchone():
                raise HTTPException(status_code=400, detail="DNI ya registrado")
            
            await cursor.execute(
                "INSERT INTO docente (dni, nombres, apellidos, correo_electronico) VALUES (%s, %s, %s, %s)",
                (docente.dni, docente.nombres, docente.apellidos, docente.correo_electronico)
            )
            id_docente = cursor.lastrowid
            
            if docente.password:
                password_hash = get_password_hash(docente.password)
                await cursor.execute(
                    "INSERT INTO usuario (username, password_hash, rol, id_referencia) VALUES (%s, %s, 'docente', %s)",
                    (f"docente{id_docente}", password_hash, id_docente)
                )
            
            await conn.commit()
            await cursor.execute("SELECT * FROM docente WHERE id_docente = %s", (id_docente,))
            return await cursor.fetchone()

@router.put("/{id_docente}", response_model=Docente)
async def actualizar_docente(id_docente: int, docente: DocenteUpdate, current_user = Depends(get_current_admin), db: Database = Depends(get_db)):
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            await cursor.execute("SELECT id_docente FROM docente WHERE id_docente = %s", (id_docente,))
            if not await cursor.fetchone():
                raise HTTPException(status_code=404, detail="Docente no encontrado")
            
            updates = []
            params = []
            if docente.dni:
                updates.append("dni = %s")
                params.append(docente.dni)
            if docente.nombres:
                updates.append("nombres = %s")
                params.append(docente.nombres)
            if docente.apellidos:
                updates.append("apellidos = %s")
                params.append(docente.apellidos)
            if docente.correo_electronico:
                updates.append("correo_electronico = %s")
                params.append(docente.correo_electronico)
            
            if updates:
                params.append(id_docente)
                await cursor.execute(f"UPDATE docente SET {', '.join(updates)} WHERE id_docente = %s", tuple(params))
                await conn.commit()
            
            await cursor.execute("SELECT * FROM docente WHERE id_docente = %s", (id_docente,))
            return await cursor.fetchone()

@router.delete("/{id_docente}")
async def eliminar_docente(id_docente: int, current_user = Depends(get_current_admin), db: Database = Depends(get_db)):
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            await cursor.execute("SELECT id_docente FROM docente WHERE id_docente = %s", (id_docente,))
            if not await cursor.fetchone():
                raise HTTPException(status_code=404, detail="Docente no encontrado")
            
            await cursor.execute("DELETE FROM usuario WHERE id_referencia = %s AND rol = 'docente'", (id_docente,))
            await cursor.execute("DELETE FROM docente WHERE id_docente = %s", (id_docente,))
            await conn.commit()
            return {"message": "Docente eliminado exitosamente"}
