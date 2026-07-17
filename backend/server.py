from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from pathlib import Path
import os
import logging

# Importar database
from database import db

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Cargar variables de entorno
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Crear aplicación
app = FastAPI(
    title="Sistema de Asistencia Honoris School",
    description="API para control y gestión de asistencia escolar",
    version="1.0.0"
)

# Router principal con prefijo /api
api_router = APIRouter(prefix="/api")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Eventos de inicio y cierre
@app.on_event("startup")
async def startup():
    """Inicializar conexiones"""
    try:
        await db.connect()
        logger.info("✅ Aplicación iniciada correctamente")
    except Exception as e:
        logger.error(f"❌ Error al iniciar aplicación: {e}")
        raise

@app.on_event("shutdown")
async def shutdown():
    """Cerrar conexiones"""
    await db.disconnect()
    logger.info("✅ Aplicación cerrada correctamente")

# Ruta raíz
@api_router.get("/")
async def root():
    return {
        "message": "API Sistema de Asistencia Honoris School",
        "version": "1.0.0",
        "status": "active"
    }

# Importar y registrar rutas
try:
    from routes.auth_routes import router as auth_router
    from routes.dashboard_routes import router as dashboard_router
    from routes.estudiantes_routes import router as estudiantes_router
    from routes.docentes_routes import router as docentes_router
    from routes.cursos_routes import router as cursos_router
    from routes.grados_routes import router as grados_router
    from routes.secciones_routes import router as secciones_router
    from routes.asignaciones_routes import router as asignaciones_router
    from routes.asistencia_routes import router as asistencia_router
    from routes.reportes_routes import router as reportes_router
    from routes.auditoria_routes import router as auditoria_router
    
    # Registrar routers en el router principal
    api_router.include_router(auth_router)
    api_router.include_router(dashboard_router)
    api_router.include_router(estudiantes_router)
    api_router.include_router(docentes_router)
    api_router.include_router(cursos_router)
    api_router.include_router(grados_router)
    api_router.include_router(secciones_router)
    api_router.include_router(asignaciones_router)
    api_router.include_router(asistencia_router)
    api_router.include_router(reportes_router)
    api_router.include_router(auditoria_router)
    
    logger.info("✅ Rutas registradas correctamente")
except ImportError as e:
    logger.warning(f"⚠️ Algunas rutas no pudieron ser importadas: {e}")

# Incluir el router principal en la app
app.include_router(api_router)
