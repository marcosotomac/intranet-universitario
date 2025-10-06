# 👥 MS1 - Gestión de Usuarios y Roles

Microservicio desarrollado con **FastAPI** y **MySQL** para la gestión completa de usuarios y roles del sistema de intranet universitario.

## 🏗️ Arquitectura

- **Framework**: FastAPI
- **Base de Datos**: MySQL 8.0
- **ORM**: SQLAlchemy
- **Puerto**: 8001
- **Documentación**: http://localhost:8001/docs

## 📊 Modelo de Datos

### Tabla: usuarios

```sql
CREATE TABLE usuarios (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    telefono VARCHAR(20),
    rol_id BIGINT,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (rol_id) REFERENCES roles(id)
);
```

### Tabla: roles

```sql
CREATE TABLE roles (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT
);
```

## 🔌 Endpoints API

### Usuarios

- `GET /usuarios` - Listar todos los usuarios
- `GET /usuarios/{id}` - Obtener usuario por ID
- `POST /usuarios` - Crear nuevo usuario
- `PUT /usuarios/{id}` - Actualizar usuario
- `DELETE /usuarios/{id}` - Eliminar usuario
- `GET /usuarios/email/{email}` - Buscar por email

### Roles

- `GET /roles` - Listar todos los roles
- `GET /roles/{id}` - Obtener rol por ID
- `POST /roles` - Crear nuevo rol
- `PUT /roles/{id}` - Actualizar rol
- `DELETE /roles/{id}` - Eliminar rol

### Health Check

- `GET /health` - Estado del servicio

## 🚀 Instalación y Ejecución

### Con Docker (Recomendado)

```bash
# Desde el directorio raíz del proyecto
docker-compose up ms1-usuarios
```

### Desarrollo Local

```bash
# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
export DATABASE_URL="mysql://root:password@localhost:3306/usuarios_db"

# Ejecutar servidor
uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

## 🌱 Datos de Prueba

El servicio incluye un seeder que genera **20,000+ usuarios** con datos realistas usando Faker.

### Roles Predefinidos

- **Administrador**: Acceso completo al sistema
- **Estudiante**: Acceso a cursos y biblioteca
- **Profesor**: Gestión de cursos asignados
- **Bibliotecario**: Gestión de biblioteca
- **Secretario**: Gestión administrativa

## 🔄 Integración con Otros Servicios

Este microservicio es consumido por:

- **MS2 (Cursos)**: Para validar estudiantes y profesores
- **MS3 (Biblioteca)**: Para autenticar usuarios
- **MS4 (Orquestador)**: Para obtener información de usuarios

---

**Desarrollado para el Sistema de Intranet Universitario**

- **Framework**: FastAPI
- **Base de datos**: MySQL 8.0
- **ORM**: SQLAlchemy
- **Lenguaje**: Python 3.11

## Estructura del proyecto

```
ms1-usuarios/
├── main.py           # Aplicación FastAPI principal
├── requirements.txt  # Dependencias Python
├── Dockerfile       # Imagen Docker
├── seed.py          # Script para datos de prueba
└── README.md        # Este archivo
```

## Modelos de datos

### Usuario

- id (PK)
- nombre, apellido
- documento (único)
- email (único)
- telefono, foto_url
- facultad, escuela
- estado, fechas

### Rol

- id (PK)
- nombre (único)
- descripcion
- estado, fecha_creacion

### UsuarioRol

- id (PK)
- usuario_id (FK)
- rol_id (FK)
- fecha_asignacion, estado

## Endpoints principales

### Usuarios

- `POST /usuarios` - Crear usuario
- `GET /usuarios` - Listar usuarios
- `GET /usuarios/{id}` - Obtener usuario por ID
- `GET /usuarios/email/{email}` - Obtener usuario por email
- `GET /usuarios/documento/{documento}` - Obtener usuario por documento
- `PUT /usuarios/{id}` - Actualizar usuario
- `DELETE /usuarios/{id}` - Eliminar usuario (soft delete)

### Roles

- `POST /roles` - Crear rol
- `GET /roles` - Listar roles
- `GET /roles/{id}` - Obtener rol por ID

### Usuario-Rol

- `POST /usuario-rol` - Asignar rol a usuario
- `GET /usuarios/{id}/roles` - Obtener roles de usuario
- `GET /roles/{id}/usuarios` - Obtener usuarios de rol

## Desarrollo local

1. Instalar dependencias:

```bash
pip install -r requirements.txt
```

2. Configurar base de datos MySQL y variables de entorno:

```bash
export DATABASE_URL="mysql+pymysql://usuarios_user:usuarios_pass@localhost:3306/usuarios_db"
```

3. Ejecutar aplicación:

```bash
python main.py
```

4. Ejecutar seeder (datos de prueba):

```bash
python seed.py
```

## Docker

1. Construir imagen:

```bash
docker build -t ms1-usuarios .
```

2. Ejecutar contenedor:

```bash
docker run -p 8001:8001 -e DATABASE_URL="mysql+pymysql://..." ms1-usuarios
```

## Documentación API

- Swagger UI: http://localhost:8001/docs
- ReDoc: http://localhost:8001/redoc

## Health Check

- Endpoint: `GET /health`
- Respuesta: `{"status": "healthy", "service": "ms1-usuarios"}`
