# 📈 MS5 - Analytics y Business Intelligence

Microservicio desarrollado con **FastAPI** y **AWS Athena** para proporcionar capacidades de Business Intelligence y analytics avanzado del sistema de intranet universitario.

## 🏗️ Arquitectura

- **Framework**: FastAPI
- **Data Warehouse**: Amazon Athena
- **Storage**: Amazon S3 (via ingesta)
- **Cliente**: PyAthena + Boto3
- **Puerto**: 8005
- **Documentación**: http://localhost:8005/docs

## 🎯 Propósito

El MS5 proporciona:

- KPIs y métricas institucionales
- Reportes analíticos avanzados
- Dashboards ejecutivos
- Inteligencia de negocios para toma de decisiones
- Análisis predictivo y tendencias

## 🔌 Endpoints API

### KPIs Principales

- `GET /kpis` - KPIs principales del sistema
- `GET /kpis/academicos` - Métricas académicas
- `GET /kpis/biblioteca` - Métricas de biblioteca
- `GET /kpis/usuarios` - Métricas de usuarios

### Reportes Analíticos

- `GET /reportes/matriculas` - Análisis de matrículas
- `GET /reportes/rendimiento` - Análisis de rendimiento académico
- `GET /reportes/biblioteca` - Análisis de uso de biblioteca
- `GET /reportes/tendencias` - Análisis de tendencias temporales

### Dashboards Ejecutivos

- `GET /dashboard/institucional` - Dashboard de alta dirección
- `GET /dashboard/academico` - Dashboard académico
- `GET /dashboard/biblioteca` - Dashboard de biblioteca
- `GET /dashboard/financiero` - Dashboard financiero

### Análisis Comparativo

- `GET /comparativo/periodos` - Comparación entre períodos
- `GET /comparativo/facultades` - Comparación entre facultades
- `GET /comparativo/cursos` - Comparación entre cursos

### Predicciones

- `GET /predicciones/matriculas` - Predicción de matrículas
- `GET /predicciones/demanda` - Predicción de demanda de cursos
- `GET /predicciones/biblioteca` - Predicción de uso de biblioteca

### Health Check

- `GET /health` - Estado del servicio y conectividad AWS

## 🚀 Instalación y Ejecución

### Con Docker (Recomendado)

```bash
# Desde el directorio raíz del proyecto
docker-compose up ms5-analytics
```

### Desarrollo Local

```bash
# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno AWS
export AWS_ACCESS_KEY_ID="your_access_key"
export AWS_SECRET_ACCESS_KEY="your_secret_key"
export AWS_REGION="us-east-1"
export ATHENA_DATABASE="intranet_analytics"
export S3_STAGING_LOCATION="s3://intranet-analytics-data/athena-results/"

# Ejecutar servidor
uvicorn main:app --host 0.0.0.0 --port 8005 --reload
```

## 📝 Configuración

### Variables de Entorno

```bash
AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
AWS_REGION=us-east-1
ATHENA_DATABASE=intranet_analytics
ATHENA_WORKGROUP=intranet-analytics
S3_STAGING_LOCATION=s3://intranet-analytics-data/athena-results/
CACHE_TTL=3600
MAX_CONCURRENT_QUERIES=5
```

### Cliente Athena

```python
from pyathena import connect
import pandas as pd
import boto3

class AthenaClient:
    def __init__(self):
        self.connection = connect(
            s3_staging_dir=os.getenv('S3_STAGING_LOCATION'),
            region_name=os.getenv('AWS_REGION'),
            work_group=os.getenv('ATHENA_WORKGROUP', 'intranet-analytics')
        )

    def execute_query(self, query: str) -> pd.DataFrame:
        """Ejecuta query en Athena y retorna DataFrame"""
        try:
            df = pd.read_sql(query, self.connection)
            return df
        except Exception as e:
            logger.error(f"Error ejecutando query: {e}")
            raise

    def execute_query_async(self, query: str) -> str:
        """Ejecuta query asíncrona y retorna execution_id"""
        cursor = self.connection.cursor()
        cursor.execute(query)
        return cursor.query_id
```

## 📊 KPIs Implementados

### KPIs Académicos

```python
@router.get("/kpis/academicos")
async def kpis_academicos():
    query = """
    SELECT
        COUNT(DISTINCT u.id) as total_estudiantes,
        COUNT(DISTINCT c.id) as total_cursos,
        COUNT(m.id) as total_matriculas,
        COUNT(CASE WHEN m.estado = 'activa' THEN 1 END) as matriculas_activas,
        ROUND(AVG(n.calificacion), 2) as promedio_general,
        COUNT(CASE WHEN n.calificacion >= 14 THEN 1 END) * 100.0 / COUNT(n.id) as tasa_aprobacion
    FROM usuarios u
    LEFT JOIN matriculas m ON u.id = m.estudiante_id
    LEFT JOIN cursos c ON m.curso_id = c.id
    LEFT JOIN notas n ON m.id = n.matricula_id
    WHERE u.rol_id = 2 -- Estudiantes
    """

    df = athena_client.execute_query(query)
    return df.to_dict('records')[0] if not df.empty else {}
```

### KPIs de Biblioteca

```python
@router.get("/kpis/biblioteca")
async def kpis_biblioteca():
    query = """
    SELECT
        COUNT(DISTINCT l.id) as total_libros,
        COUNT(CASE WHEN l.disponible = true THEN 1 END) as libros_disponibles,
        COUNT(p.id) as total_prestamos,
        COUNT(CASE WHEN p.estado = 'activo' THEN 1 END) as prestamos_activos,
        COUNT(CASE WHEN p.fecha_devolucion < CURRENT_DATE AND p.estado = 'activo' THEN 1 END) as prestamos_vencidos,
        ROUND(AVG(DATE_DIFF('day', p.fecha_prestamo, COALESCE(p.fecha_devolucion_real, CURRENT_DATE))), 1) as promedio_dias_prestamo
    FROM libros l
    LEFT JOIN prestamos p ON l.id = p.libro_id
    """

    df = athena_client.execute_query(query)
    return df.to_dict('records')[0] if not df.empty else {}
```

## 📈 Reportes Analíticos

### Análisis de Tendencias de Matrículas

```python
@router.get("/reportes/tendencias/matriculas")
async def tendencias_matriculas(periodo_meses: int = 12):
    query = f"""
    SELECT
        DATE_FORMAT(m.fecha_matricula, '%Y-%m') as periodo,
        COUNT(*) as total_matriculas,
        COUNT(DISTINCT m.estudiante_id) as estudiantes_unicos,
        COUNT(DISTINCT m.curso_id) as cursos_unicos,
        c.facultad,
        ROUND(AVG(c.creditos), 2) as promedio_creditos
    FROM matriculas m
    JOIN cursos c ON m.curso_id = c.id
    WHERE m.fecha_matricula >= DATE_ADD('month', -{periodo_meses}, CURRENT_DATE)
    GROUP BY DATE_FORMAT(m.fecha_matricula, '%Y-%m'), c.facultad
    ORDER BY periodo DESC, c.facultad
    """

    df = athena_client.execute_query(query)
    return {
        "periodo_analizado": f"Últimos {periodo_meses} meses",
        "tendencias": df.to_dict('records')
    }
```

### Top Cursos por Popularidad

```python
@router.get("/reportes/cursos/populares")
async def cursos_populares(limit: int = 20):
    query = f"""
    SELECT
        c.codigo,
        c.nombre,
        c.facultad,
        c.creditos,
        COUNT(m.id) as total_matriculas,
        COUNT(CASE WHEN m.estado = 'activa' THEN 1 END) as matriculas_activas,
        COUNT(DISTINCT m.estudiante_id) as estudiantes_unicos,
        ROUND(AVG(n.calificacion), 2) as promedio_notas,
        COUNT(CASE WHEN n.calificacion >= 14 THEN 1 END) * 100.0 / NULLIF(COUNT(n.id), 0) as tasa_aprobacion
    FROM cursos c
    LEFT JOIN matriculas m ON c.id = m.curso_id
    LEFT JOIN notas n ON m.id = n.matricula_id
    GROUP BY c.id, c.codigo, c.nombre, c.facultad, c.creditos
    HAVING COUNT(m.id) > 0
    ORDER BY total_matriculas DESC
    LIMIT {limit}
    """

    df = athena_client.execute_query(query)
    return {
        "top_cursos": df.to_dict('records'),
        "total_cursos_analizados": len(df)
    }
```

## 🎯 Dashboard Ejecutivo

```python
@router.get("/dashboard/ejecutivo")
async def dashboard_ejecutivo():
    """Dashboard de alta dirección con métricas clave"""

    # Consulta consolidada para múltiples KPIs
    query = """
    WITH metricas_usuarios AS (
        SELECT
            COUNT(*) as total_usuarios,
            COUNT(CASE WHEN r.nombre = 'Estudiante' THEN 1 END) as total_estudiantes,
            COUNT(CASE WHEN r.nombre = 'Profesor' THEN 1 END) as total_profesores,
            COUNT(CASE WHEN u.fecha_creacion >= DATE_ADD('month', -1, CURRENT_DATE) THEN 1 END) as nuevos_mes
        FROM usuarios u
        JOIN roles r ON u.rol_id = r.id
    ),
    metricas_academicas AS (
        SELECT
            COUNT(DISTINCT c.id) as total_cursos,
            COUNT(m.id) as total_matriculas,
            COUNT(CASE WHEN m.estado = 'activa' THEN 1 END) as matriculas_activas,
            ROUND(AVG(n.calificacion), 2) as promedio_institucional
        FROM cursos c
        LEFT JOIN matriculas m ON c.id = m.curso_id
        LEFT JOIN notas n ON m.id = n.matricula_id
    ),
    metricas_biblioteca AS (
        SELECT
            COUNT(DISTINCT l.id) as total_libros,
            COUNT(p.id) as total_prestamos,
            COUNT(CASE WHEN p.estado = 'activo' THEN 1 END) as prestamos_activos
        FROM libros l
        LEFT JOIN prestamos p ON l.id = p.libro_id
    )
    SELECT
        mu.*,
        ma.*,
        mb.*,
        CURRENT_DATE as fecha_reporte
    FROM metricas_usuarios mu
    CROSS JOIN metricas_academicas ma
    CROSS JOIN metricas_biblioteca mb
    """

    df = athena_client.execute_query(query)

    if df.empty:
        return {"error": "No se pudieron obtener métricas"}

    data = df.to_dict('records')[0]

    return {
        "resumen_ejecutivo": {
            "usuarios": {
                "total": data['total_usuarios'],
                "estudiantes": data['total_estudiantes'],
                "profesores": data['total_profesores'],
                "nuevos_este_mes": data['nuevos_mes']
            },
            "academico": {
                "cursos_ofertados": data['total_cursos'],
                "matriculas_totales": data['total_matriculas'],
                "matriculas_activas": data['matriculas_activas'],
                "promedio_institucional": data['promedio_institucional']
            },
            "biblioteca": {
                "catalogo_libros": data['total_libros'],
                "prestamos_realizados": data['total_prestamos'],
                "prestamos_activos": data['prestamos_activos']
            }
        },
        "fecha_generacion": data['fecha_reporte'],
        "indicadores_clave": {
            "ratio_estudiantes_profesor": round(data['total_estudiantes'] / max(data['total_profesores'], 1), 1),
            "promedio_matriculas_curso": round(data['total_matriculas'] / max(data['total_cursos'], 1), 1),
            "tasa_uso_biblioteca": round(data['prestamos_activos'] / max(data['total_estudiantes'], 1) * 100, 1)
        }
    }
```

## 🔮 Análisis Predictivo

```python
@router.get("/predicciones/demanda-cursos")
async def prediccion_demanda_cursos():
    """Predice demanda de cursos basado en tendencias históricas"""

    query = """
    SELECT
        c.codigo,
        c.nombre,
        c.facultad,
        DATE_FORMAT(m.fecha_matricula, '%Y-%m') as periodo,
        COUNT(m.id) as matriculas
    FROM cursos c
    JOIN matriculas m ON c.id = m.curso_id
    WHERE m.fecha_matricula >= DATE_ADD('year', -2, CURRENT_DATE)
    GROUP BY c.id, c.codigo, c.nombre, c.facultad, DATE_FORMAT(m.fecha_matricula, '%Y-%m')
    ORDER BY c.codigo, periodo
    """

    df = athena_client.execute_query(query)

    # Análisis de tendencias simple (en producción usar ML más sofisticado)
    predicciones = []

    for curso in df['codigo'].unique():
        curso_data = df[df['codigo'] == curso].sort_values('periodo')
        if len(curso_data) >= 6:  # Mínimo 6 meses de datos
            # Tendencia simple: promedio de últimos 3 meses vs 3 anteriores
            ultimos_3 = curso_data.tail(3)['matriculas'].mean()
            anteriores_3 = curso_data.tail(6).head(3)['matriculas'].mean()

            tendencia = (ultimos_3 - anteriores_3) / max(anteriores_3, 1) * 100

            predicciones.append({
                "curso": curso,
                "nombre": curso_data.iloc[0]['nombre'],
                "facultad": curso_data.iloc[0]['facultad'],
                "tendencia_pct": round(tendencia, 2),
                "prediccion_proxima": round(ultimos_3 * (1 + tendencia/100), 0),
                "promedio_historico": round(curso_data['matriculas'].mean(), 1)
            })

    return {
        "predicciones": sorted(predicciones, key=lambda x: abs(x['tendencia_pct']), reverse=True),
        "metodologia": "Análisis de tendencias basado en últimos 6 meses"
    }
```

## 💾 Sistema de Cache

```python
from functools import wraps
import json
import hashlib
from datetime import datetime, timedelta

class QueryCache:
    def __init__(self, ttl_seconds=3600):
        self.cache = {}
        self.ttl = ttl_seconds

    def get_key(self, query, params=None):
        content = query + str(params or {})
        return hashlib.md5(content.encode()).hexdigest()

    def get(self, query, params=None):
        key = self.get_key(query, params)
        if key in self.cache:
            data, timestamp = self.cache[key]
            if datetime.now() - timestamp < timedelta(seconds=self.ttl):
                return data
            else:
                del self.cache[key]
        return None

    def set(self, query, params, result):
        key = self.get_key(query, params)
        self.cache[key] = (result, datetime.now())

cache = QueryCache(ttl_seconds=3600)  # 1 hora

def cached_query(ttl=3600):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Generar clave de cache
            cache_key = f"{func.__name__}_{str(args)}_{str(kwargs)}"

            # Buscar en cache
            cached_result = cache.get(cache_key)
            if cached_result is not None:
                return cached_result

            # Ejecutar función y cachear resultado
            result = await func(*args, **kwargs)
            cache.set(cache_key, None, result)

            return result
        return wrapper
    return decorator

@cached_query(ttl=1800)  # 30 minutos
@router.get("/kpis")
async def get_kpis():
    # Implementación de KPIs...
    pass
```

## 🧪 Testing

```python
import pytest
from unittest.mock import Mock, patch
import pandas as pd

@pytest.fixture
def mock_athena_client():
    client = Mock()
    client.execute_query.return_value = pd.DataFrame({
        'total_usuarios': [1250],
        'total_cursos': [85],
        'promedio_general': [16.5]
    })
    return client

@pytest.mark.asyncio
async def test_kpis_academicos(mock_athena_client):
    with patch('athena_client', mock_athena_client):
        result = await kpis_academicos()
        assert 'total_usuarios' in result
        assert result['total_usuarios'] == 1250
```

## 📊 Ejemplos de Uso

### Obtener KPIs Generales

```bash
curl "http://localhost:8005/kpis"
```

### Dashboard Ejecutivo

```bash
curl "http://localhost:8005/dashboard/ejecutivo"
```

### Análisis de Tendencias

```bash
curl "http://localhost:8005/reportes/tendencias/matriculas?periodo_meses=6"
```

### Predicciones

```bash
curl "http://localhost:8005/predicciones/demanda-cursos"
```

## 🚨 Consideraciones de Producción

- **Optimización de Queries**: Usar particionado en S3
- **Límites de Costo**: Configurar límites en Athena
- **Monitoring**: CloudWatch para métricas de Athena
- **Backup**: Versionado de queries y configuraciones
- **Security**: IAM roles con permisos mínimos

## 📈 Métricas de Rendimiento

- Tiempo de respuesta de queries
- Datos escaneados por consulta
- Cache hit ratio
- Errores de conectividad AWS

---

**Desarrollado para el Sistema de Intranet Universitario**
