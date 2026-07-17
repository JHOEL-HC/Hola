from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import Optional, List
from datetime import date, time, datetime
from enum import Enum

class RolEnum(str, Enum):
    administrador = "administrador"
    docente = "docente"
    estudiante = "estudiante"

class EstadoAsistenciaEnum(str, Enum):
    asistio = "Asistió"
    falta = "Falta"
    tardanza = "Tardanza"
    justificado = "Justificado"

# ============ MODELOS DE USUARIO Y AUTENTICACIÓN ============

class UsuarioBase(BaseModel):
    username: str
    rol: RolEnum
    id_referencia: Optional[int] = None
    activo: bool = True

class UsuarioCreate(UsuarioBase):
    password: str

class UsuarioUpdate(BaseModel):
    password: Optional[str] = None
    activo: Optional[bool] = None

class Usuario(UsuarioBase):
    id_usuario: int
    fecha_creacion: datetime
    ultimo_acceso: Optional[datetime] = None

class LoginRequest(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    user: dict

class TokenData(BaseModel):
    username: Optional[str] = None
    rol: Optional[str] = None
    id_usuario: Optional[int] = None

# ============ MODELOS DE GRADO ============

class GradoBase(BaseModel):
    numero_grado: int = Field(..., ge=1, le=11)

class GradoCreate(GradoBase):
    pass

class GradoUpdate(GradoBase):
    pass

class Grado(GradoBase):
    id_grado: int

# ============ MODELOS DE SECCIÓN ============

class SeccionBase(BaseModel):
    letra_seccion: str = Field(..., max_length=1)
    id_grado: int

class SeccionCreate(SeccionBase):
    pass

class SeccionUpdate(SeccionBase):
    pass

class Seccion(SeccionBase):
    id_seccion: int

class SeccionDetalle(Seccion):
    numero_grado: Optional[int] = None

# ============ MODELOS DE CURSO ============

class CursoBase(BaseModel):
    nombre_curso: str = Field(..., max_length=100)
    descripcion: Optional[str] = Field(None, max_length=255)

class CursoCreate(CursoBase):
    pass

class CursoUpdate(BaseModel):
    nombre_curso: Optional[str] = Field(None, max_length=100)
    descripcion: Optional[str] = Field(None, max_length=255)

class Curso(CursoBase):
    id_curso: int

# ============ MODELOS DE DOCENTE ============

class DocenteBase(BaseModel):
    dni: str = Field(..., min_length=8, max_length=8)
    nombres: str = Field(..., max_length=100)
    apellidos: str = Field(..., max_length=100)
    correo_electronico: EmailStr

class DocenteCreate(DocenteBase):
    password: Optional[str] = Field(None, description="Password para el usuario del docente")

class DocenteUpdate(BaseModel):
    dni: Optional[str] = Field(None, min_length=8, max_length=8)
    nombres: Optional[str] = Field(None, max_length=100)
    apellidos: Optional[str] = Field(None, max_length=100)
    correo_electronico: Optional[EmailStr] = None

class Docente(DocenteBase):
    id_docente: int

# ============ MODELOS DE ESTUDIANTE ============

class EstudianteBase(BaseModel):
    dni: str = Field(..., min_length=8, max_length=8)
    nombres: str = Field(..., max_length=100)
    apellidos: str = Field(..., max_length=100)
    fecha_nacimiento: date
    correo_institucional: Optional[EmailStr] = None
    id_seccion: int

class EstudianteCreate(EstudianteBase):
    password: Optional[str] = Field(None, description="Password para el usuario del estudiante")

class EstudianteUpdate(BaseModel):
    dni: Optional[str] = Field(None, min_length=8, max_length=8)
    nombres: Optional[str] = Field(None, max_length=100)
    apellidos: Optional[str] = Field(None, max_length=100)
    fecha_nacimiento: Optional[date] = None
    correo_institucional: Optional[EmailStr] = None
    id_seccion: Optional[int] = None

class Estudiante(EstudianteBase):
    id_estudiante: int

class EstudianteDetalle(Estudiante):
    letra_seccion: Optional[str] = None
    numero_grado: Optional[int] = None

# ============ MODELOS DE ASIGNACIÓN ACADÉMICA ============

class AsignacionAcademicaBase(BaseModel):
    id_docente: int
    id_curso: int
    id_grado: int
    id_seccion: int
    anio_lectivo: int = Field(..., ge=2020, le=2050)

class AsignacionAcademicaCreate(AsignacionAcademicaBase):
    pass

class AsignacionAcademicaUpdate(BaseModel):
    id_docente: Optional[int] = None
    id_curso: Optional[int] = None
    id_grado: Optional[int] = None
    id_seccion: Optional[int] = None
    anio_lectivo: Optional[int] = Field(None, ge=2020, le=2050)

class AsignacionAcademica(AsignacionAcademicaBase):
    id_asignacion: int

class AsignacionAcademicaDetalle(AsignacionAcademica):
    nombre_docente: Optional[str] = None
    nombre_curso: Optional[str] = None
    numero_grado: Optional[int] = None
    letra_seccion: Optional[str] = None

# ============ MODELOS DE ASISTENCIA ============

class AsistenciaBase(BaseModel):
    fecha: date
    hora_inicio: time
    id_asignacion: int

class AsistenciaCreate(AsistenciaBase):
    pass

class Asistencia(AsistenciaBase):
    id_asistencia: int

# ============ MODELOS DE DETALLE ASISTENCIA ============

class DetalleAsistenciaBase(BaseModel):
    estado: EstadoAsistenciaEnum
    observacion: Optional[str] = Field(None, max_length=255)
    id_asistencia: int
    id_estudiante: int

class DetalleAsistenciaCreate(BaseModel):
    id_estudiante: int
    estado: EstadoAsistenciaEnum
    observacion: Optional[str] = Field(None, max_length=255)

class DetalleAsistenciaUpdate(BaseModel):
    estado: Optional[EstadoAsistenciaEnum] = None
    observacion: Optional[str] = Field(None, max_length=255)

class DetalleAsistencia(DetalleAsistenciaBase):
    id_detalle: int

class DetalleAsistenciaCompleto(DetalleAsistencia):
    nombre_estudiante: Optional[str] = None
    dni_estudiante: Optional[str] = None

# ============ MODELO PARA REGISTRO DE ASISTENCIA COMPLETO ============

class RegistroAsistenciaCompleto(BaseModel):
    fecha: date
    hora_inicio: time
    id_asignacion: int
    estudiantes: List[DetalleAsistenciaCreate]

# ============ MODELOS DE AUDITORÍA ============

class AuditoriaBase(BaseModel):
    accion: str
    tabla_afectada: Optional[str] = None
    id_registro: Optional[int] = None
    detalles: Optional[str] = None
    ip_address: Optional[str] = None

class AuditoriaCreate(AuditoriaBase):
    id_usuario: int

class Auditoria(AuditoriaBase):
    id_auditoria: int
    id_usuario: int
    fecha_hora: datetime

# ============ MODELOS DE DASHBOARD ============

class EstadisticasDashboard(BaseModel):
    total_estudiantes: int
    total_docentes: int
    total_cursos: int
    total_asistencias: int
    total_tardanzas: int
    total_faltas: int
    porcentaje_asistencia: float

# ============ MODELOS DE REPORTES ============

class FiltroReporte(BaseModel):
    fecha_inicio: Optional[date] = None
    fecha_fin: Optional[date] = None
    id_curso: Optional[int] = None
    id_docente: Optional[int] = None
    id_estudiante: Optional[int] = None
    id_grado: Optional[int] = None
    id_seccion: Optional[int] = None
    estado: Optional[EstadoAsistenciaEnum] = None

# ============ MODELO DE IMPORTACIÓN EXCEL ============

class ResultadoImportacion(BaseModel):
    total_registros: int
    insertados: int
    omitidos: int
    errores: List[dict]

# ============ MODELO DE CAMBIO DE CONTRASEÑA ============

class CambioPassword(BaseModel):
    password_actual: str
    password_nueva: str
    confirmar_password: str