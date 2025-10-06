# 🚀 Configuración AWS para Analytics

Este directorio contiene todos los scripts y configuraciones necesarios para establecer la infraestructura de analytics en AWS para el sistema de Intranet Universitario.

## 📁 Estructura de Archivos

```
aws-config/
├── setup_aws_complete.py       # Script principal de configuración
├── setup_glue_catalog.py       # Configuración del catálogo AWS Glue
├── setup_athena.py             # Configuración de Amazon Athena
├── verify_setup.py             # Verificación de configuración
├── athena_queries.sql          # Consultas SQL para Athena
├── requirements.txt            # Dependencias Python
├── .env.aws.example           # Plantilla de variables de entorno
└── README.md                  # Esta documentación
```

## 🏗️ Arquitectura de Analytics

```
Microservicios → Ingesta Scripts → S3 → AWS Glue → Amazon Athena → BI Tools
```

### Componentes AWS

1. **Amazon S3** - Almacenamiento de datos (Data Lake)
2. **AWS Glue** - Catálogo de datos y ETL
3. **Amazon Athena** - Motor de consultas SQL
4. **AWS IAM** - Gestión de permisos

## 📋 Prerrequisitos

### 1. Credenciales AWS

```bash
# Configurar AWS CLI
aws configure

# O exportar variables de entorno
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_REGION=us-east-1
```

### 2. Permisos IAM Requeridos

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:CreateBucket",
        "s3:PutObject",
        "s3:GetObject",
        "s3:ListBucket",
        "s3:DeleteObject"
      ],
      "Resource": [
        "arn:aws:s3:::intranet-analytics-data",
        "arn:aws:s3:::intranet-analytics-data/*"
      ]
    },
    {
      "Effect": "Allow",
      "Action": [
        "glue:CreateDatabase",
        "glue:CreateTable",
        "glue:GetDatabase",
        "glue:GetTable",
        "glue:GetTables"
      ],
      "Resource": "*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "athena:CreateWorkGroup",
        "athena:StartQueryExecution",
        "athena:GetQueryExecution",
        "athena:GetQueryResults"
      ],
      "Resource": "*"
    }
  ]
}
```

### 3. Dependencias Python

```bash
pip install -r requirements.txt
```

## 🚀 Configuración Rápida

### Opción 1: Script Automático (Recomendado)

```bash
# Configurar variables de entorno
cp .env.aws.example .env.aws
# Editar .env.aws con tus credenciales

# Ejecutar configuración completa
python setup_aws_complete.py

# Verificar configuración
python verify_setup.py
```

### Opción 2: Configuración Manual

```bash
# 1. Configurar AWS Glue
python setup_glue_catalog.py

# 2. Configurar Amazon Athena
python setup_athena.py

# 3. Verificar todo
python verify_setup.py
```

## 📊 Recursos Creados

### Amazon S3

- **Bucket**: `intranet-analytics-data`
- **Estructura de directorios**:
  ```
  data/
  ├── usuarios/
  ├── roles/
  ├── cursos/
  ├── matriculas/
  ├── libros/
  ├── prestamos/
  └── ...
  athena-results/
  glue-scripts/
  temp/
  ```

### AWS Glue

- **Base de datos**: `intranet_analytics`
- **Tablas**:
  - `usuarios` - Datos de usuarios del sistema
  - `roles` - Roles y permisos
  - `cursos` - Información de cursos
  - `matriculas` - Matrículas de estudiantes
  - `libros` - Catálogo de biblioteca
  - `prestamos` - Préstamos de libros

### Amazon Athena

- **Workgroup**: `intranet-analytics`
- **Vistas**:
  - `vista_usuarios_por_rol`
  - `vista_matriculas_por_curso`
- **Configuración**:
  - Resultados en S3
  - Límite de escaneo: 1GB por consulta
  - Métricas CloudWatch habilitadas

## 🔍 Consultas de Ejemplo

### 1. Resumen de Usuarios por Rol

```sql
SELECT * FROM vista_usuarios_por_rol;
```

### 2. Top 10 Cursos Más Populares

```sql
SELECT
    curso_nombre,
    total_matriculas,
    matriculas_activas
FROM vista_matriculas_por_curso
ORDER BY total_matriculas DESC
LIMIT 10;
```

### 3. Actividad de Biblioteca

```sql
SELECT
    categoria,
    COUNT(*) as total_libros,
    COUNT(CASE WHEN disponible = true THEN 1 END) as disponibles
FROM libros
GROUP BY categoria
ORDER BY total_libros DESC;
```

### 4. Dashboard Ejecutivo

```sql
SELECT
    COUNT(DISTINCT u.id) as total_usuarios,
    COUNT(DISTINCT c.id) as total_cursos,
    COUNT(DISTINCT l.id) as total_libros,
    COUNT(m.id) as total_matriculas,
    COUNT(p.id) as total_prestamos
FROM usuarios u
CROSS JOIN cursos c
CROSS JOIN libros l
LEFT JOIN matriculas m ON 1=1
LEFT JOIN prestamos p ON 1=1;
```

## 🔧 Configuración Avanzada

### Variables de Entorno

```bash
# AWS Configuration
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret
AWS_REGION=us-east-1

# S3 Configuration
S3_BUCKET=intranet-analytics-data
S3_STAGING_LOCATION=s3://intranet-analytics-data/athena-results/

# Glue Configuration
GLUE_DATABASE=intranet_analytics

# Athena Configuration
ATHENA_WORKGROUP=intranet-analytics
BYTES_SCANNED_CUTOFF=1000000000
```

### Personalización del Bucket

```bash
# Usar bucket personalizado
python setup_aws_complete.py --bucket my-custom-bucket --region eu-west-1
```

### Modo Dry-Run

```bash
# Ver qué se haría sin ejecutar
python setup_aws_complete.py --dry-run
```

## 📈 Monitoreo y Mantenimiento

### Verificación de Estado

```bash
# Verificación completa
python verify_setup.py

# Verificar solo conectividad
python verify_setup.py --check connectivity
```

### Consultas de Diagnóstico

```sql
-- Verificar frescura de datos
SELECT
    table_name,
    MAX(fecha_ingesta) as ultima_actualizacion,
    COUNT(*) as total_registros
FROM (
    SELECT 'usuarios' as table_name, fecha_ingesta FROM usuarios
    UNION ALL
    SELECT 'cursos' as table_name, fecha_ingesta FROM cursos
    UNION ALL
    SELECT 'libros' as table_name, fecha_ingesta FROM libros
)
GROUP BY table_name;

-- Verificar particiones
SHOW PARTITIONS usuarios;
```

### Limpieza de Recursos

```bash
# Script de limpieza (crear si necesario)
python cleanup_aws.py
```

## 🚨 Troubleshooting

### Problemas Comunes

**Error de credenciales:**

```
NoCredentialsError: Unable to locate credentials
```

- Verificar `aws configure` o variables de entorno
- Verificar permisos IAM

**Error de permisos:**

```
AccessDenied: User is not authorized to perform
```

- Revisar política IAM
- Verificar permisos del bucket S3

**Error de región:**

```
InvalidLocationConstraint: The specified location constraint is not valid
```

- Verificar que la región sea correcta
- Para `us-east-1` no se especifica LocationConstraint

**Consultas Athena fallan:**

```
SYNTAX_ERROR: Table does not exist
```

- Verificar que las tablas Glue existan
- Ejecutar `verify_setup.py`
- Verificar que los datos estén en S3

### Comandos de Diagnóstico

```bash
# Verificar AWS CLI
aws sts get-caller-identity

# Listar buckets
aws s3 ls

# Verificar base de datos Glue
aws glue get-database --name intranet_analytics

# Listar tablas Glue
aws glue get-tables --database-name intranet_analytics

# Verificar workgroup Athena
aws athena get-work-group --work-group intranet-analytics
```

## 📊 Métricas y Costos

### Estimación de Costos

- **S3**: ~$0.023/GB/mes
- **Glue Catalog**: Gratis (primeros 1M requests)
- **Athena**: $5/TB escaneado
- **Total estimado**: <$10/mes para datos de prueba

### Optimización

1. **Particionado**: Por fecha en S3
2. **Compresión**: Parquet con compresión
3. **Lifecycles**: Transición a Glacier después de 90 días
4. **Límites de escaneo**: 1GB por consulta en Athena

## 🔄 Próximos Pasos

1. **Ejecutar scripts de ingesta** para poblar datos
2. **Conectar herramientas de BI** (QuickSight, Tableau)
3. **Configurar alertas** en CloudWatch
4. **Automatizar reportes** con EventBridge/Lambda
5. **Implementar ML** con SageMaker

## 📞 Soporte

Para problemas con la configuración AWS:

- Revisar logs de configuración
- Ejecutar `verify_setup.py`
- Consultar documentación AWS
- Contactar al equipo de DevOps

---

**🎯 Objetivo**: Infraestructura de analytics robusta y escalable para insights de intranet universitario.
