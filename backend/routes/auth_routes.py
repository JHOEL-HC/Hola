from fastapi import APIRouter, Depends, HTTPException, status
from models import LoginRequest, Token, Usuario, CambioPassword
from database import get_db, Database
from auth import verify_password, get_password_hash, create_access_token, get_current_user
from datetime import timedelta, datetime
import logging

router = APIRouter(prefix="/auth", tags=["Autenticación"])
logger = logging.getLogger(__name__)

@router.post("/login", response_model=Token)
async def login(credentials: LoginRequest, db: Database = Depends(get_db)):
    """
    Iniciar sesión
    """
    try:
        async with db.get_connection() as conn:
            async with db.get_cursor(conn) as cursor:
                # Buscar usuario
                await cursor.execute(
                    """
                    SELECT u.id_usuario, u.username, u.password_hash, u.rol, u.id_referencia, u.activo
                    FROM usuario u
                    WHERE u.username = %s
                    """,
                    (credentials.username,)
                )
                user = await cursor.fetchone()
                
                if not user or not verify_password(credentials.password, user['password_hash']):
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Usuario o contraseña incorrectos"
                    )
                
                if not user['activo']:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Usuario desactivado"
                    )
                
                # Actualizar último acceso
                await cursor.execute(
                    "UPDATE usuario SET ultimo_acceso = %s WHERE id_usuario = %s",
                    (datetime.now(), user['id_usuario'])
                )
                await conn.commit()
                
                # Obtener información adicional según el rol
                user_info = {
                    "id_usuario": user['id_usuario'],
                    "username": user['username'],
                    "rol": user['rol'],
                    "id_referencia": user['id_referencia']
                }
                
                if user['rol'] == 'docente' and user['id_referencia']:
                    await cursor.execute(
                        "SELECT nombres, apellidos, correo_electronico FROM docente WHERE id_docente = %s",
                        (user['id_referencia'],)
                    )
                    docente = await cursor.fetchone()
                    if docente:
                        user_info['nombres'] = docente['nombres']
                        user_info['apellidos'] = docente['apellidos']
                        user_info['correo'] = docente['correo_electronico']
                
                elif user['rol'] == 'estudiante' and user['id_referencia']:
                    await cursor.execute(
                        "SELECT nombres, apellidos, correo_institucional FROM estudiante WHERE id_estudiante = %s",
                        (user['id_referencia'],)
                    )
                    estudiante = await cursor.fetchone()
                    if estudiante:
                        user_info['nombres'] = estudiante['nombres']
                        user_info['apellidos'] = estudiante['apellidos']
                        user_info['correo'] = estudiante['correo_institucional']
                
                # Crear token
                access_token = create_access_token(
                    data={
                        "sub": user['username'],
                        "rol": user['rol'],
                        "id_usuario": user['id_usuario'],
                        "id_referencia": user['id_referencia']
                    }
                )
                
                return {
                    "access_token": access_token,
                    "token_type": "bearer",
                    "user": user_info
                }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error en login: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al iniciar sesión"
        )

@router.get("/me")
async def get_me(current_user = Depends(get_current_user), db: Database = Depends(get_db)):
    """
    Obtener información del usuario actual
    """
    try:
        async with db.get_connection() as conn:
            async with db.get_cursor(conn) as cursor:
                await cursor.execute(
                    """
                    SELECT u.id_usuario, u.username, u.rol, u.id_referencia, u.activo, u.fecha_creacion
                    FROM usuario u
                    WHERE u.id_usuario = %s
                    """,
                    (current_user.id_usuario,)
                )
                user = await cursor.fetchone()
                
                if not user:
                    raise HTTPException(status_code=404, detail="Usuario no encontrado")
                
                return user
    
    except Exception as e:
        logger.error(f"Error al obtener usuario: {e}")
        raise HTTPException(status_code=500, detail="Error al obtener información del usuario")

@router.post("/cambiar-password")
async def cambiar_password(
    datos: CambioPassword,
    current_user = Depends(get_current_user),
    db: Database = Depends(get_db)
):
    """
    Cambiar contraseña del usuario actual
    """
    try:
        # Validar que las contraseñas nuevas coincidan
        if datos.password_nueva != datos.confirmar_password:
            raise HTTPException(status_code=400, detail="Las contraseñas nuevas no coinciden")
        
        if len(datos.password_nueva) < 6:
            raise HTTPException(status_code=400, detail="La contraseña debe tener al menos 6 caracteres")
        
        async with db.get_connection() as conn:
            async with db.get_cursor(conn) as cursor:
                # Verificar contraseña actual
                await cursor.execute(
                    "SELECT password_hash FROM usuario WHERE id_usuario = %s",
                    (current_user.id_usuario,)
                )
                user = await cursor.fetchone()
                
                if not user or not verify_password(datos.password_actual, user['password_hash']):
                    raise HTTPException(status_code=401, detail="Contraseña actual incorrecta")
                
                # Actualizar contraseña
                new_hash = get_password_hash(datos.password_nueva)
                await cursor.execute(
                    "UPDATE usuario SET password_hash = %s WHERE id_usuario = %s",
                    (new_hash, current_user.id_usuario)
                )
                await conn.commit()
                
                return {"message": "Contraseña actualizada exitosamente"}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error al cambiar contraseña: {e}")
        raise HTTPException(status_code=500, detail="Error al cambiar contraseña")
