# 🎓 Sistema de Intranet Universitario

Un sistema completo de gestión universitaria construido con arquitectura de microservicios, diseñado para proporcionar funcionalidades académicas, bibliotecarias y analíticas de manera escalable y eficiente.

## 🌟 Características Principales

- **🔐 Gestión de Usuarios**: Sistema completo de autenticación y autorización
- **📚 Gestión Académica**: Cursos, matrículas, notas y reportes académicos
- **📖 Sistema Bibliotecario**: Catálogo, préstamos, búsquedas y estadísticas
- **📊 Business Intelligence**: KPIs, dashboards ejecutivos y análisis predictivo
- **🎯 Orquestación de Servicios**: Agregación de datos y vistas consolidadas
- **🌐 Frontend Moderno**: Interfaz React responsive y user-friendly

## 🏗️ Arquitectura

### Microservicios

1. **MS1 - Usuarios** (FastAPI + MySQL)

   - Gestión de usuarios y roles
   - Autenticación y autorización
   - Puerto: 8001

2. **MS2 - Cursos** (Spring Boot + PostgreSQL)

   - Gestión de cursos académicos
   - Matrículas y notas
   - Puerto: 8002

3. **MS3 - Biblioteca** (Node.js + MongoDB)

   - Catálogo de libros
   - Sistema de préstamos
   - Puerto: 8003

4. **MS4 - Orquestador** (FastAPI)

   - Agregación de datos
   - Dashboards unificados
   - Puerto: 8004

5. **MS5 - Analytics** (FastAPI + AWS Athena)
   - Inteligencia de negocios
   - KPIs y métricas
   - Puerto: 8005

### Frontend

- **React** con Vite
- Tailwind CSS para estilos
- React Router para navegación
- Chart.js para visualizaciones

## 🚀 Instalación y Ejecución

### Prerrequisitos

- Docker y Docker Compose
- Node.js 18+
- Git

### Levantar los Microservicios

```bash
# Clonar el repositorio
git clone <repository-url>
cd Intranet

# Levantar todos los servicios con Docker
docker-compose up -d

# Verificar que todos los servicios estén corriendo
docker-compose ps
```

### Configurar el Frontend

```bash
cd frontend

# Instalar dependencias
npm install

# Ejecutar en modo desarrollo
npm run dev
```

## 📡 Endpoints Principales

### MS1 - Usuarios (FastAPI)

- `GET /usuarios` - Listar usuarios
- `POST /usuarios` - Crear usuario
- `GET /roles` - Listar roles

### MS2 - Cursos (Spring Boot)

- `GET /cursos` - Listar cursos
- `POST /matriculas` - Crear matrícula
- `GET /notas` - Consultar notas

### MS3 - Biblioteca (Node.js)

- `GET /libros` - Catálogo de libros
- `POST /prestamos` - Crear préstamo
- `GET /prestamos/usuario/:id` - Préstamos por usuario

### MS4 - Orquestador (FastAPI)

- `GET /dashboard/estudiante/:id` - Dashboard estudiante
- `GET /dashboard/profesor/:id` - Dashboard profesor

### MS5 - Analytics (FastAPI)

- `GET /kpis` - KPIs principales
- `GET /reportes/matriculas` - Reporte de matrículas
- `GET /reportes/biblioteca` - Estadísticas biblioteca

## 🐳 Docker

El proyecto incluye una configuración completa de Docker Compose con:

- Servicios de aplicación
- Bases de datos (MySQL, PostgreSQL, MongoDB)
- Redes personalizadas
- Volúmenes persistentes
- Health checks

### Comandos útiles

```bash
# Levantar servicios
docker-compose up -d

# Ver logs
docker-compose logs -f [servicio]

# Reiniciar un servicio
docker-compose restart [servicio]

# Detener todos los servicios
docker-compose down

# Limpiar volúmenes
docker-compose down -v
```

## 📊 Datos de Prueba

Cada microservicio incluye seeders para poblar la base de datos:

- **MS1**: 20,000+ usuarios con diferentes roles
- **MS2**: Cursos, secciones y matrículas
- **MS3**: 25,000+ libros con datos realistas
- **MS4**: No requiere datos (orquestador)
- **MS5**: Conecta con AWS Athena para analytics

## 🔧 Configuración de Desarrollo

### Variables de Entorno

Crear archivos `.env` en cada microservicio:

```bash
# MS1 - usuarios/.env
MYSQL_HOST=mysql
MYSQL_USER=root
MYSQL_PASSWORD=password
MYSQL_DATABASE=usuarios_db

# MS2 - cursos/.env
POSTGRES_HOST=postgres
POSTGRES_USER=postgres
POSTGRES_PASSWORD=password
POSTGRES_DB=cursos_db

# MS3 - biblioteca/.env
MONGODB_URI=mongodb://mongo:27017/biblioteca_db

# MS5 - analytics/.env
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret
AWS_REGION=us-east-1
```

## 🎯 Funcionalidades

### Dashboard Principal

- Estadísticas generales
- Comunicados recientes
- Accesos rápidos

### Gestión de Perfil

- Información personal
- Datos académicos
- Configuración de cuenta

### Cursos

- Visualización de cursos matriculados
- Catálogo completo de cursos
- Notas y evaluaciones

### Biblioteca

- Búsqueda de libros
- Gestión de préstamos
- Historial de lecturas

### Analytics

- KPIs académicos
- Gráficos y estadísticas
- Reportes institucionales

## 🔍 Swagger Documentation

Cada microservicio expone documentación Swagger:

- MS1: http://localhost:8001/docs
- MS2: http://localhost:8002/swagger-ui.html
- MS3: http://localhost:8003/api-docs
- MS4: http://localhost:8004/docs
- MS5: http://localhost:8005/docs

## 🧪 Testing

```bash
# Testing del frontend
cd frontend
npm test

# Testing de microservicios
docker-compose exec ms1-usuarios pytest
docker-compose exec ms2-cursos ./mvnw test
```

## 📈 Monitoreo

- Health checks configurados en Docker Compose
- Logs centralizados con Docker
- Métricas de aplicación disponibles

## 🚀 Despliegue en Producción

### AWS Deployment

1. Configurar AWS ECS/EKS
2. Setup de RDS para bases de datos
3. Configurar Application Load Balancer
4. Implementar AWS Athena para analytics

### Variables de Producción

- Configurar secrets management
- Setup de SSL/TLS
- Configuración de dominios

## 👥 Contribución

1. Fork del proyecto
2. Crear feature branch
3. Commit cambios
4. Push a la rama
5. Crear Pull Request

## 📝 Licencia

Este proyecto es desarrollado para fines académicos.

## 📞 Soporte

Para soporte técnico o consultas:

- Email: soporte@universidad.edu.pe
- Documentación: [Wiki del proyecto]

---

**Desarrollado con ❤️ para la Universidad**
