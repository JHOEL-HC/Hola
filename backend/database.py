import aiomysql
import os
from contextlib import asynccontextmanager
import logging

logger = logging.getLogger(__name__)

# Configuración de la base de datos
DB_CONFIG = {
    'host': '127.0.0.1',
    'port': 3306,
    'user': 'root',
    'password': '2486',
    'db': 'honoris_school',
    'charset': 'utf8mb4',
    'autocommit': False
}

class Database:
    def __init__(self):
        self.pool = None
    
    async def connect(self):
        """Crear pool de conexiones"""
        try:
            self.pool = await aiomysql.create_pool(
                minsize=1,
                maxsize=10,
                **DB_CONFIG
            )
            logger.info("✅ Pool de conexiones a MariaDB creado")
        except Exception as e:
            logger.error(f"❌ Error al crear pool de conexiones: {e}")
            raise
    
    async def disconnect(self):
        """Cerrar pool de conexiones"""
        if self.pool:
            self.pool.close()
            await self.pool.wait_closed()
            logger.info("✅ Pool de conexiones cerrado")
    
    @asynccontextmanager
    async def get_connection(self):
        """Obtener conexión del pool"""
        async with self.pool.acquire() as conn:
            yield conn
    
    @asynccontextmanager
    async def get_cursor(self, conn):
        """Obtener cursor de una conexión"""
        async with conn.cursor(aiomysql.DictCursor) as cursor:
            yield cursor

# Instancia global
db = Database()

async def get_db():
    """Dependency para FastAPI"""
    return db