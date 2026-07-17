# PRD - Sistema de Control y Gestión de Asistencia Honoris School

## Problem Statement Original
Desarrollo de un sistema web completo de control y gestión de asistencia para la Institución Educativa Honoris School, con conexión a base de datos MariaDB existente. Sistema profesional listo para producción con múltiples roles, dashboard con estadísticas, gestión CRUD completa, sistema de asistencia, reportes en PDF/Excel/CSV, importación masiva desde Excel, auditoría y más.

## Stack Tecnológico
- **Frontend:** React 19 + Tailwind CSS + Chart.js + SweetAlert2
- **Backend:** FastAPI (Python) + aiomysql
- **Base de Datos:** MariaDB 10.11 (existente)
- **Autenticación:** JWT + bcrypt

## User Personas
1. **Administrador:** Control total del sistema, gestión de todas las entidades, reportes y auditoría
2. **Docente:** Gestión de sus cursos asignados, registro de asistencia, reportes de sus cursos
3. **Estudiante:** Consulta de su historial y porcentaje de asistencia

## Arquitectura del Sistema

### Base de Datos (MariaDB - honoris_school)
Tablas existentes utilizadas:
- `grado` - Grados escolares (1° a 11°)
- `seccion` - Secciones por grado (A, B, C...)
- `docente` - Información de docentes
- `curso` - Cursos disponibles
- `asignacion_academica` - Asignación de docente/curso/grado/sección/año
- `estudiante` - Información de estudiantes
- `asistencia` - Registros de asistencia por asignación/fecha
- `detalle_asistencia` - Detalle por estudiante con estado

Tablas agregadas:
- `usuario` - Autenticación (username, password_hash, rol, id_referencia)
- `auditoria` - Registro de actividades del sistema

### Backend (/app/backend)
```
├── server.py          # FastAPI app principal
├── database.py        # Pool de conexiones MariaDB (aiomysql)
├── models.py          # Modelos Pydantic
├── auth.py            # Autenticación JWT + bcrypt
├── routes/
│   ├── auth_routes.py         # Login, logout, cambio password
│   ├── dashboard_routes.py    # Estadísticas y gráficos
│   ├── estudiantes_routes.py  # CRUD + Importación Excel
│   ├── docentes_routes.py     # CRUD docentes
│   ├── cursos_routes.py       # CRUD cursos
│   ├── grados_routes.py       # CRUD grados
│   ├── secciones_routes.py    # CRUD secciones
│   ├── asignaciones_routes.py # CRUD asignaciones
│   ├── asistencia_routes.py   # Registro y consulta asistencia
│   ├── reportes_routes.py     # Excel, PDF, CSV
│   └── auditoria_routes.py    # Logs de actividad
└── utils/
    ├── excel_handler.py       # pandas + openpyxl
    ├── pdf_handler.py         # reportlab
    └── validators.py          # Validaciones
```

### Frontend (/app/frontend/src)
```
├── App.js             # Rutas principales con roles
├── context/
│   └── AuthContext.js # Estado de autenticación global
├── services/
│   └── api.js         # Cliente Axios con interceptores
├── components/
│   └── Layout.js      # Sidebar + Header + Content
└── pages/
    ├── Login.js       # Página de inicio de sesión
    ├── Dashboard.js   # Estadísticas y gráficos
    ├── Estudiantes.js # Gestión de estudiantes
    ├── Asistencia.js  # Registro de asistencia
    └── Historial.js   # Historial de asistencia
```

## Features Implementados (Enero 2026)

### ✅ Autenticación y Autorización
- Login con JWT
- 3 roles: administrador, docente, estudiante
- Rutas protegidas por rol
- Cambio de contraseña
- Sesión persistente en localStorage

### ✅ Dashboard
- 6 tarjetas de estadísticas (estudiantes, docentes, cursos, asistencias, tardanzas, faltas)
- Porcentaje general de asistencia con barra de progreso
- Gráfico de pastel con distribución de asistencia (Chart.js)
- Resumen del sistema con contadores

### ✅ Gestión de Estudiantes
- Listar con datos completos (grado y sección)
- Crear/Editar/Eliminar
- Descarga de plantilla Excel
- Importación masiva desde Excel con validaciones

### ✅ Gestión de Docentes, Cursos, Grados y Secciones
- CRUD completo desde backend
- APIs listas para uso

### ✅ Sistema de Asistencia
- Selección de asignación académica
- Carga automática de estudiantes de la sección
- Registro de 4 estados: Asistió, Tardanza, Falta, Justificado
- Observaciones por estudiante
- Validación de duplicados (misma asignación + fecha)

### ✅ Historial de Asistencia
- Consulta con filtros
- Vista con estados coloreados
- Filtrado por rol (estudiantes ven solo lo suyo)

### ✅ Reportes
- Exportación Excel de asistencia
- Exportación PDF de asistencia
- Exportación Excel de estudiantes
- Filtros por fecha, curso, estudiante, estado

### ✅ Auditoría
- Registro de acciones del sistema
- Consulta para administradores

## Backlog / Enhancements Futuros

### P0 (Alta Prioridad)
- [ ] Módulos de UI para Docentes, Cursos, Grados/Secciones, Asignaciones (backend listo)
- [ ] Módulo de UI para Reportes con filtros avanzados
- [ ] Módulo de UI para Auditoría
- [ ] Formularios modales para Crear/Editar Estudiantes

### P1 (Media Prioridad)
- [ ] Recuperación de contraseña por email
- [ ] Perfil de usuario con foto
- [ ] Búsqueda inteligente con autocomplete
- [ ] Paginación en todas las tablas
- [ ] Justificación de asistencia con archivos adjuntos

### P2 (Baja Prioridad)
- [ ] Notificaciones push
- [ ] Modo oscuro
- [ ] Multi-idioma
- [ ] Estadísticas avanzadas por estudiante
- [ ] Integración con calendario académico

## Credenciales de Prueba
Ver `/app/memory/test_credentials.md`

## Notas Técnicas
- MariaDB configurado con supervisor para auto-start
- Backend usa hot-reload
- Frontend con React 19 y CRACO
- Todos los endpoints requieren autenticación excepto `/api/` y `/api/auth/login`

## Fecha de Última Actualización
17 Enero 2026 - Sistema base completo funcionando con autenticación, dashboard, estudiantes y asistencia
