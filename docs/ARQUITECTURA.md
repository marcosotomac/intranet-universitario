# 🏗️ Arquitectura del Sistema de Intranet Universitario

## 📋 Visión General

El Sistema de Intranet Universitario está diseñado como una arquitectura de microservicios distribuida que proporciona funcionalidades completas para la gestión académica, bibliotecaria y analítica de una institución universitaria.

## 🎯 Principios Arquitectónicos

- **Separación de Responsabilidades**: Cada microservicio maneja un dominio específico
- **Escalabilidad Horizontal**: Servicios independientes escalables según demanda
- **Tolerancia a Fallos**: Manejo de errores y degradación elegante
- **Observabilidad**: Logging, métricas y trazabilidad distribuida
- **Seguridad por Capas**: Autenticación, autorización y cifrado

## 🔧 Componentes del Sistema

### Core Microservices

#### MS1 - Usuarios (FastAPI + PostgreSQL)

- **Puerto**: 8001
- **Responsabilidad**: Gestión de usuarios, autenticación, roles
- **Base de Datos**: PostgreSQL con esquemas de usuarios, roles, perfiles
- **APIs**: CRUD usuarios, autenticación JWT, gestión de roles

#### MS2 - Cursos (Spring Boot + PostgreSQL)

- **Puerto**: 8002
- **Responsabilidad**: Gestión académica, cursos, matrículas, notas
- **Base de Datos**: PostgreSQL con esquemas académicos
- **APIs**: CRUD cursos, matrículas, notas, reportes académicos

#### MS3 - Biblioteca (Node.js + MongoDB)

- **Puerto**: 8003
- **Responsabilidad**: Sistema bibliotecario, préstamos, inventario
- **Base de Datos**: MongoDB con colecciones flexibles
- **APIs**: Catálogo, préstamos, búsquedas, estadísticas

### Integration Layer

#### MS4 - Orquestador (FastAPI Stateless)

- **Puerto**: 8004
- **Responsabilidad**: Agregación de datos, vistas consolidadas
- **Patrón**: API Gateway / Backend for Frontend (BFF)
- **Funcionalidad**: Dashboards integrados, búsquedas unificadas

#### MS5 - Analytics (FastAPI + AWS Athena)

- **Puerto**: 8005
- **Responsabilidad**: Business Intelligence, KPIs, reportes ejecutivos
- **Data Source**: Amazon S3 via pipeline de ingesta
- **Funcionalidad**: Análisis predictivo, dashboards ejecutivos

### Frontend Layer

#### React Application

- **Puerto**: 3000
- **Framework**: React 18 con hooks
- **Estado**: Context API / Redux
- **Routing**: React Router
- **UI**: Material-UI / Styled Components

### Data Pipeline

#### Ingesta Scripts

- **Tecnología**: Python + Docker
- **Destino**: Amazon S3
- **Formato**: Parquet particionado
- **Frecuencia**: Configurable (diario/semanal)

#### AWS Analytics Stack

- **S3**: Data Lake storage
- **Glue**: Data catalog y ETL
- **Athena**: Query engine para analytics
- **CloudWatch**: Monitoring y logging

## 🌐 Diagrama de Arquitectura

```
┌─────────────────────────────────────────────────────────────────┐
│                        FRONTEND LAYER                           │
├─────────────────────────────────────────────────────────────────┤
│  React App (Port 3000)                                         │
│  ├── Authentication Module                                      │
│  ├── Academic Management                                        │
│  ├── Library System                                            │
│  ├── Analytics Dashboard                                       │
│  └── User Management                                           │
└─────────────────────┬───────────────────────────────────────────┘
                      │ HTTP/REST API
┌─────────────────────┴───────────────────────────────────────────┐
│                    INTEGRATION LAYER                            │
├─────────────────────────────────────────────────────────────────┤
│  MS4 - Orquestador (Port 8004)     │  MS5 - Analytics (8005)   │
│  ├── Dashboard Aggregation         │  ├── KPI Calculation      │
│  ├── Cross-service Queries         │  ├── Business Reports     │
│  ├── Unified Search                │  ├── Predictive Analytics │
│  └── Data Consolidation            │  └── Executive Dashboards │
└─────────────┬───────────────────────┴─────────────┬─────────────┘
              │ Internal Service Mesh               │ AWS Athena
┌─────────────┴───────────────────────────────────────────┴───────┐
│                      CORE SERVICES                              │
├─────────────────────────────────────────────────────────────────┤
│ MS1-Usuarios  │  MS2-Cursos     │  MS3-Biblioteca               │
│ (Port 8001)   │  (Port 8002)    │  (Port 8003)                  │
│ FastAPI       │  Spring Boot    │  Node.js/Express              │
│ PostgreSQL    │  PostgreSQL     │  MongoDB                      │
└─────┬─────────┴─────┬───────────┴─────┬─────────────────────────┘
      │ Data Export   │ Data Export     │ Data Export
┌─────┴─────────────────────────────────┴─────────────────────────┐
│                    DATA PIPELINE                                │
├─────────────────────────────────────────────────────────────────┤
│  Ingesta Scripts (Python + Docker)                             │
│  ├── ingesta_usuarios.py                                       │
│  ├── ingesta_cursos.py                                         │
│  └── ingesta_biblioteca.py                                     │
└─────────────────────┬───────────────────────────────────────────┘
                      │ ETL Pipeline
┌─────────────────────┴───────────────────────────────────────────┐
│                      AWS STACK                                  │
├─────────────────────────────────────────────────────────────────┤
│  S3 Data Lake        │  Glue Catalog    │  Athena Query Engine  │
│  ├── Raw Data        │  ├── Tables      │  ├── SQL Queries      │
│  ├── Parquet Format  │  ├── Schemas     │  ├── Aggregations     │
│  └── Partitioned     │  └── Metadata    │  └── Analytics        │
└─────────────────────────────────────────────────────────────────┘
```

## 🔄 Flujos de Datos

### 1. Flujo de Autenticación

```
User → Frontend → MS1-Usuarios → JWT Token → All Services
```

### 2. Flujo Académico Típico

```
Student → Frontend → MS4-Orquestador → [MS1, MS2, MS3] → Consolidated Response
```

### 3. Flujo de Analytics

```
Ingesta Scripts → S3 → Glue Catalog → MS5-Analytics → Dashboard
```

### 4. Flujo de Búsqueda Unificada

```
User Query → MS4 → [MS1, MS2, MS3] → Aggregated Results → Frontend
```

## 🛡️ Seguridad

### Autenticación y Autorización

- **JWT Tokens**: Emitidos por MS1-Usuarios
- **RBAC**: Role-Based Access Control
- **API Gateway**: Validación centralizada en MS4

### Comunicación Inter-Servicios

- **HTTPS**: Cifrado en tránsito
- **Service Mesh**: Envoy proxy para seguridad
- **Secrets Management**: Variables de entorno cifradas

### Base de Datos

- **Encryption at Rest**: PostgreSQL/MongoDB cifrado
- **Connection Pooling**: Conexiones seguras
- **Backup Encryption**: Respaldos cifrados

## 📊 Monitoreo y Observabilidad

### Logging

```
Application Logs → Docker Logs → ELK Stack
```

### Métricas

```
Service Metrics → Prometheus → Grafana Dashboards
```

### Trazabilidad

```
Request ID → Distributed Tracing → Jaeger
```

### Health Checks

- **Endpoint**: `/health` en cada servicio
- **Checks**: Database connectivity, external services
- **Response**: Status, dependencies, version

## 🚀 Deployment Strategy

### Containerización

- **Docker**: Cada servicio en contenedor independiente
- **Docker Compose**: Orquestación local
- **Multi-stage Builds**: Optimización de imágenes

### Escalabilidad

- **Horizontal Scaling**: Múltiples instancias por servicio
- **Load Balancing**: Nginx como proxy reverso
- **Auto-scaling**: Basado en CPU/memoria

### CI/CD Pipeline

```
Git Push → GitHub Actions → Build → Test → Deploy → Monitor
```

## 🗄️ Estrategia de Datos

### Microservices Data Pattern

- **Database per Service**: Cada MS tiene su BD
- **Event Sourcing**: Para cambios críticos
- **CQRS**: Separación comando/consulta en analytics

### Data Consistency

- **Eventual Consistency**: Entre microservicios
- **Saga Pattern**: Para transacciones distribuidas
- **Compensation**: Rollback en caso de fallos

### Analytics Architecture

- **Lambda Architecture**: Batch + Stream processing
- **Data Lake**: S3 como repositorio central
- **Schema Evolution**: Versionado de esquemas

## 🔧 Patrones Implementados

### Architectural Patterns

- **Microservices**: Servicios independientes
- **API Gateway**: MS4 como punto de entrada
- **Backend for Frontend**: Vistas específicas por cliente

### Integration Patterns

- **Request/Response**: Comunicación síncrona
- **Event-Driven**: Para notificaciones
- **Circuit Breaker**: Tolerancia a fallos

### Data Patterns

- **Repository**: Abstracción de acceso a datos
- **DTO**: Data Transfer Objects
- **Mapper**: Transformación entre capas

## 📈 Métricas de Rendimiento

### SLA Targets

- **Availability**: 99.9% uptime
- **Response Time**: < 500ms para 95% requests
- **Throughput**: > 1000 requests/second
- **Error Rate**: < 1% of total requests

### Capacity Planning

- **Users**: Hasta 10,000 usuarios concurrentes
- **Storage**: 1TB de datos académicos
- **Analytics**: Processing de 100GB diarios

## 🔮 Roadmap Técnico

### Fase 1 (Actual)

- ✅ Microservicios básicos
- ✅ Frontend React
- ✅ Pipeline de ingesta
- ✅ Analytics básico

### Fase 2 (Próxima)

- 📋 Service Mesh (Istio)
- 📋 Event Streaming (Kafka)
- 📋 Advanced Analytics (ML)
- 📋 Mobile App

### Fase 3 (Futuro)

- 📋 Kubernetes Deployment
- 📋 Multi-region Setup
- 📋 AI/ML Integration
- 📋 Real-time Analytics

---

**Diseñado para escalabilidad, mantenibilidad y evolución continua**
