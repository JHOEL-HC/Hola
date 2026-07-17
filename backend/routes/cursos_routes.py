from fastapi import APIRouter, Depends, HTTPException
from database import get_db, Database
from auth import get_current_admin, get_current_user
from models import Curso, CursoCreate, CursoUpdate

router = APIRouter(prefix="/cursos", tags=["Cursos"])

@router.get("/", response_model=list[Curso])
async def get_cursos(skip: int = 0, limit: int = 100, current_user = Depends(get_current_user), db: Database = Depends(get_db)):
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            await cursor.execute("SELECT * FROM curso ORDER BY nombre_curso LIMIT %s OFFSET %s", (limit, skip))
            return await cursor.fetchall()

@router.post("/", response_model=Curso)
async def crear_curso(curso: CursoCreate, current_user = Depends(get_current_admin), db: Database = Depends(get_db)):
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            await cursor.execute(
                "INSERT INTO curso (nombre_curso, descripcion) VALUES (%s, %s)",
                (curso.nombre_curso, curso.descripcion)
            )
            id_curso = cursor.lastrowid
            await conn.commit()
            await cursor.execute("SELECT * FROM curso WHERE id_curso = %s", (id_curso,))
            return await cursor.fetchone()

@router.put("/{id_curso}", response_model=Curso)
async def actualizar_curso(id_curso: int, curso: CursoUpdate, current_user = Depends(get_current_admin), db: Database = Depends(get_db)):
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            await cursor.execute("SELECT id_curso FROM curso WHERE id_curso = %s", (id_curso,))
            if not await cursor.fetchone():
                raise HTTPException(status_code=404, detail="Curso no encontrado")
            
            updates = []
            params = []
            if curso.nombre_curso:
                updates.append("nombre_curso = %s")
                params.append(curso.nombre_curso)
            if curso.descripcion is not None:
                updates.append("descripcion = %s")
                params.append(curso.descripcion)
            
            if updates:
                params.append(id_curso)
                await cursor.execute(f"UPDATE curso SET {', '.join(updates)} WHERE id_curso = %s", tuple(params))
                await conn.commit()
            
            await cursor.execute("SELECT * FROM curso WHERE id_curso = %s", (id_curso,))
            return await cursor.fetchone()

@router.delete("/{id_curso}")
async def eliminar_curso(id_curso: int, current_user = Depends(get_current_admin), db: Database = Depends(get_db)):
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            await cursor.execute("SELECT id_curso FROM curso WHERE id_curso = %s", (id_curso,))
            if not await cursor.fetchone():
                raise HTTPException(status_code=404, detail="Curso no encontrado")
            await cursor.execute("DELETE FROM curso WHERE id_curso = %s", (id_curso,))
            await conn.commit()
            return {"message": "Curso eliminado exitosamente"}
