# 📊 Scripts de Ingesta de Datos

Este directorio contiene los scripts de ingesta para extraer datos de los microservicios y cargarlos en Amazon S3 para su posterior análisis con AWS Athena.

## 🏗️ Arquitectura de Ingesta

```
Microservicios → Scripts de Ingesta → S3 → AWS Glue → Amazon Athena
```

## 📁 Estructura de Archivos

```
ingesta/
├── ingesta_usuarios.py          # Extrae datos de MS1 (usuarios, roles)
├── ingesta_cursos.py            # Extrae datos de MS2 (cursos, matrículas, notas)
├── ingesta_biblioteca.py        # Extrae datos de MS3 (libros, préstamos, deudas)
├── requirements.txt             # Dependencias Python
├── Dockerfile.usuarios          # Container para ingesta de usuarios
├── Dockerfile.cursos            # Container para ingesta de cursos
├── Dockerfile.biblioteca        # Container para ingesta de biblioteca
├── docker-compose.ingesta.yml   # Orquestación de servicios de ingesta
├── .env.example                 # Plantilla de variables de entorno
└── README.md                    # Esta documentación
```

## 🔧 Configuración

### 1. Variables de Entorno

Copia `.env.example` a `.env` y configura las variables:

```bash
cp .env.example .env
```

Edita `.env` con tus credenciales AWS:

```bash
# Configuración AWS
AWS_ACCESS_KEY_ID=tu_access_key
AWS_SECRET_ACCESS_KEY=tu_secret_key
AWS_REGION=us-east-1
S3_BUCKET=intranet-analytics-data

# URLs de microservicios (por defecto apuntan a contenedores Docker)
MS1_URL=http://ms1-usuarios:8001
MS2_URL=http://ms2-cursos:8002
MS3_URL=http://ms3-biblioteca:8003

# Configuración de ejecución
MODO_EJECUCION=unica           # 'unica' o 'periodica'
INTERVALO_MINUTOS=60           # Para modo periódico
```

### 2. Bucket S3

Crear el bucket en AWS S3:

```bash
aws s3 mb s3://intranet-analytics-data --region us-east-1
```

## 🚀 Ejecución

### Opción 1: Docker Compose (Recomendado)

```bash
# Construir y ejecutar todos los servicios de ingesta
docker-compose -f docker-compose.ingesta.yml up -d

# Ver logs de todos los servicios
docker-compose -f docker-compose.ingesta.yml logs -f

# Ejecutar solo un servicio específico
docker-compose -f docker-compose.ingesta.yml up ingesta-usuarios

# Detener servicios
docker-compose -f docker-compose.ingesta.yml down
```

### Opción 2: Ejecución Individual

```bash
# Ejecutar ingesta única de usuarios
docker-compose -f docker-compose.ingesta.yml run --rm ingesta-usuarios

# Ejecutar ingesta única de cursos
docker-compose -f docker-compose.ingesta.yml run --rm ingesta-cursos

# Ejecutar ingesta única de biblioteca
docker-compose -f docker-compose.ingesta.yml run --rm ingesta-biblioteca
```

### Opción 3: Ejecución Local (Desarrollo)

```bash
# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
export AWS_ACCESS_KEY_ID=tu_key
export AWS_SECRET_ACCESS_KEY=tu_secret
export S3_BUCKET=intranet-analytics-data

# Ejecutar script
python ingesta_usuarios.py
```

## 📊 Estructura de Datos en S3

Los datos se organizan en S3 con particionado por fecha:

```
s3://intranet-analytics-data/
├── data/
│   ├── usuarios/
│   │   └── year=2024/month=10/day=06/
│   │       └── usuarios_20241006_143022.parquet
│   ├── roles/
│   │   └── year=2024/month=10/day=06/
│   │       └── roles_20241006_143022.parquet
│   ├── cursos/
│   │   └── year=2024/month=10/day=06/
│   │       └── cursos_20241006_143025.parquet
│   ├── matriculas/
│   │   └── year=2024/month=10/day=06/
│   │       └── matriculas_20241006_143025.parquet
│   ├── libros/
│   │   └── year=2024/month=10/day=06/
│   │       └── libros_20241006_143028.parquet
│   └── prestamos/
│       └── year=2024/month=10/day=06/
│           └── prestamos_20241006_143028.parquet
└── athena-results/          # Resultados de consultas Athena
```

## 🔄 Modos de Ejecución

### Modo Único

- Ejecuta la ingesta una sola vez
- Ideal para pruebas y cargas iniciales
- Configurar: `MODO_EJECUCION=unica`

### Modo Periódico

- Ejecuta la ingesta cada X minutos
- Ideal para mantener datos actualizados
- Configurar: `MODO_EJECUCION=periodica` y `INTERVALO_MINUTOS=60`

## 📈 Monitoreo y Logs

### Ver Logs en Tiempo Real

```bash
# Logs de todos los servicios
docker-compose -f docker-compose.ingesta.yml logs -f

# Logs de un servicio específico
docker-compose -f docker-compose.ingesta.yml logs -f ingesta-usuarios
```

### Estados de Contenedores

```bash
# Ver estado de servicios
docker-compose -f docker-compose.ingesta.yml ps

# Ver uso de recursos
docker stats ingesta-usuarios ingesta-cursos ingesta-biblioteca
```

## 🔍 Verificación de Datos

### Verificar Datos en S3

```bash
# Listar archivos en S3
aws s3 ls s3://intranet-analytics-data/data/ --recursive

# Verificar tamaño de archivos
aws s3 ls s3://intranet-analytics-data/data/usuarios/ --recursive --human-readable --summarize
```

### Verificar Conectividad

```bash
# Probar conexión a microservicios
curl http://localhost:8001/health  # MS1
curl http://localhost:8002/health  # MS2
curl http://localhost:8003/health  # MS3
```

## 🚨 Troubleshooting

### Problemas Comunes

**Error de credenciales AWS:**

```
Error: Unable to locate credentials
```

- Verificar que `AWS_ACCESS_KEY_ID` y `AWS_SECRET_ACCESS_KEY` estén configurados
- Verificar permisos de S3 para el usuario IAM

**Error de conectividad a microservicios:**

```
Error: Connection refused
```

- Verificar que los microservicios estén corriendo
- Verificar la red Docker `intranet-network`

**Error de permisos S3:**

```
Error: Access Denied
```

- Verificar permisos del bucket S3
- Verificar política IAM del usuario

### Comandos de Diagnóstico

```bash
# Verificar redes Docker
docker network ls
docker network inspect intranet-network

# Verificar conectividad entre contenedores
docker exec ingesta-usuarios ping ms1-usuarios

# Ver variables de entorno de un contenedor
docker exec ingesta-usuarios env | grep AWS
```

## 📋 Schema de Datos

### Usuarios (MS1)

```python
{
    'id': int,
    'nombre': str,
    'email': str,
    'telefono': str,
    'rol_id': int,
    'fecha_creacion': datetime,
    'fecha_ingesta': datetime,
    'fuente': 'ms1-usuarios'
}
```

### Cursos (MS2)

```python
{
    'id': int,
    'nombre': str,
    'codigo': str,
    'descripcion': str,
    'creditos': int,
    'fecha_ingesta': datetime,
    'fuente': 'ms2-cursos'
}
```

### Libros (MS3)

```python
{
    'id': str,
    'titulo': str,
    'autor': str,
    'isbn': str,
    'anio': int,
    'categoria': str,
    'disponible': bool,
    'fecha_ingesta': datetime,
    'fuente': 'ms3-biblioteca'
}
```

## 🔄 Próximos Pasos

1. **AWS Glue**: Configurar catálogo de datos
2. **Amazon Athena**: Crear tablas y vistas
3. **Scheduling**: Configurar AWS EventBridge para ejecución programada
4. **Alertas**: Configurar CloudWatch para monitoreo
5. **Optimización**: Implementar compresión y particionado avanzado

## 📞 Soporte

Para problemas relacionados con la ingesta de datos:

- Revisar logs: `docker-compose -f docker-compose.ingesta.yml logs`
- Verificar configuración AWS
- Contactar al equipo de DevOps
