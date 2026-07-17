from fastapi import APIRouter, Depends, HTTPException
from database import get_db, Database
from auth import get_current_admin
from models import Auditoria

router = APIRouter(prefix="/auditoria", tags=["Auditoría"])

@router.get("/", response_model=list[Auditoria])
async def get_auditoria(
    skip: int = 0,
    limit: int = 100,
    current_user = Depends(get_current_admin),
    db: Database = Depends(get_db)
):
    """Obtener registros de auditoría"""
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            await cursor.execute(
                """
                SELECT a.*, u.username
                FROM auditoria a
                JOIN usuario u ON a.id_usuario = u.id_usuario
                ORDER BY a.fecha_hora DESC
                LIMIT %s OFFSET %s
                """,
                (limit, skip)
            )
            return await cursor.fetchall()

async def registrar_auditoria(
    id_usuario: int,
    accion: str,
    tabla_afectada: str = None,
    id_registro: int = None,
    detalles: str = None,
    ip_address: str = None,
    db: Database = None
):
    """Función helper para registrar auditoría"""
    if not db:
        return
    
    async with db.get_connection() as conn:
        async with db.get_cursor(conn) as cursor:
            await cursor.execute(
                """
                INSERT INTO auditoria (id_usuario, accion, tabla_afectada, id_registro, detalles, ip_address)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (id_usuario, accion, tabla_afectada, id_registro, detalles, ip_address)
            )
            await conn.commit()
