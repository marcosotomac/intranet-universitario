# 🔄 MS4 - Orquestador de Servicios

Microservicio desarrollado con **FastAPI** (sin base de datos) que actúa como agregador y orquestador de datos de los microservicios MS1, MS2 y MS3.

## 🏗️ Arquitectura

- **Framework**: FastAPI
- **Base de Datos**: Ninguna (Stateless)
- **Patrón**: API Gateway / Aggregator
- **Puerto**: 8004
- **Documentación**: http://localhost:8004/docs

## 🎯 Propósito

El MS4 no mantiene datos propios, sino que:

- Consume datos de MS1 (Usuarios), MS2 (Cursos) y MS3 (Biblioteca)
- Agrega y combina información de múltiples fuentes
- Proporciona vistas consolidadas para el frontend
- Actúa como punto de entrada unificado

## 🔌 Endpoints API

### Dashboards Integrados

- `GET /dashboard/estudiante/{id}` - Dashboard completo del estudiante
- `GET /dashboard/profesor/{id}` - Dashboard completo del profesor
- `GET /dashboard/general` - Estadísticas generales del sistema

### Resúmenes de Usuario

- `GET /resumen/estudiante/{id}` - Resumen académico y biblioteca
- `GET /resumen/profesor/{id}` - Cursos asignados y estadísticas
- `GET /resumen/usuario/{id}` - Información básica consolidada

### Búsquedas Unificadas

- `GET /buscar/usuario` - Búsqueda de usuarios con sus datos
- `GET /buscar/curso` - Búsqueda de cursos con matrículas
- `GET /buscar/libro` - Búsqueda de libros con disponibilidad

### Reportes Consolidados

- `GET /reportes/actividad/{usuarioId}` - Actividad completa del usuario
- `GET /reportes/academico/{estudianteId}` - Reporte académico completo
- `GET /reportes/biblioteca/{usuarioId}` - Historial de biblioteca

### Health Check

- `GET /health` - Estado del servicio y conectividad con otros MS

## 🚀 Instalación y Ejecución

### Con Docker (Recomendado)

```bash
# Desde el directorio raíz del proyecto
docker-compose up ms4-orquestador
```

### Desarrollo Local

```bash
# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
export MS1_URL="http://localhost:8001"
export MS2_URL="http://localhost:8002"
export MS3_URL="http://localhost:8003"

# Ejecutar servidor
uvicorn main:app --host 0.0.0.0 --port 8004 --reload
```

## 📝 Configuración

### Variables de Entorno

```bash
MS1_URL=http://ms1-usuarios:8001
MS2_URL=http://ms2-cursos:8002
MS3_URL=http://ms3-biblioteca:8003
TIMEOUT_SECONDS=30
RETRY_ATTEMPTS=3
CACHE_TTL=300
```

### Clientes HTTP

```python
from httpx import AsyncClient
import asyncio

class MicroserviceClient:
    def __init__(self):
        self.ms1_url = os.getenv('MS1_URL')
        self.ms2_url = os.getenv('MS2_URL')
        self.ms3_url = os.getenv('MS3_URL')
        self.timeout = int(os.getenv('TIMEOUT_SECONDS', 30))

    async def get_usuario(self, usuario_id: int):
        async with AsyncClient() as client:
            response = await client.get(f"{self.ms1_url}/usuarios/{usuario_id}")
            return response.json() if response.status_code == 200 else None
```

## 📊 Ejemplos de Aggregación

### Dashboard de Estudiante

```python
@router.get("/dashboard/estudiante/{estudiante_id}")
async def dashboard_estudiante(estudiante_id: int):
    # Obtener datos en paralelo
    usuario_task = client.get_usuario(estudiante_id)
    matriculas_task = client.get_matriculas_estudiante(estudiante_id)
    prestamos_task = client.get_prestamos_usuario(estudiante_id)

    usuario, matriculas, prestamos = await asyncio.gather(
        usuario_task, matriculas_task, prestamos_task
    )

    # Agregar información
    return {
        "usuario": usuario,
        "resumen_academico": {
            "cursos_actuales": len([m for m in matriculas if m['estado'] == 'activa']),
            "creditos_matriculados": sum(m['curso']['creditos'] for m in matriculas if m['estado'] == 'activa'),
            "promedio_general": calcular_promedio(matriculas)
        },
        "biblioteca": {
            "prestamos_activos": len([p for p in prestamos if p['estado'] == 'activo']),
            "libros_pendientes": [p['libro'] for p in prestamos if p['estado'] == 'activo'],
            "multas_pendientes": sum(p.get('multa', 0) for p in prestamos)
        },
        "notificaciones": generar_notificaciones(matriculas, prestamos)
    }
```

### Dashboard de Profesor

```python
@router.get("/dashboard/profesor/{profesor_id}")
async def dashboard_profesor(profesor_id: int):
    usuario = await client.get_usuario(profesor_id)
    cursos_asignados = await client.get_cursos_profesor(profesor_id)

    estadisticas = []
    for curso in cursos_asignados:
        matriculas = await client.get_matriculas_curso(curso['id'])
        notas = await client.get_notas_curso(curso['id'])

        estadisticas.append({
            "curso": curso,
            "total_estudiantes": len(matriculas),
            "promedio_curso": calcular_promedio_curso(notas),
            "tasa_aprobacion": calcular_tasa_aprobacion(notas)
        })

    return {
        "usuario": usuario,
        "cursos_asignados": estadisticas,
        "resumen": {
            "total_cursos": len(cursos_asignados),
            "total_estudiantes": sum(e['total_estudiantes'] for e in estadisticas),
            "promedio_general": calcular_promedio_profesor(estadisticas)
        }
    }
```

## 🔄 Manejo de Errores

```python
from fastapi import HTTPException
import asyncio

async def safe_request(func, *args, **kwargs):
    """Ejecuta request con manejo de errores"""
    try:
        return await func(*args, **kwargs)
    except asyncio.TimeoutError:
        logger.warning(f"Timeout en {func.__name__}")
        return None
    except Exception as e:
        logger.error(f"Error en {func.__name__}: {e}")
        return None

@router.get("/resumen/usuario/{usuario_id}")
async def resumen_usuario(usuario_id: int):
    # Requests paralelos con manejo de errores
    results = await asyncio.gather(
        safe_request(client.get_usuario, usuario_id),
        safe_request(client.get_matriculas_estudiante, usuario_id),
        safe_request(client.get_prestamos_usuario, usuario_id),
        return_exceptions=True
    )

    usuario, matriculas, prestamos = results

    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    return {
        "usuario": usuario,
        "academico": matriculas or [],
        "biblioteca": prestamos or [],
        "errores": [r for r in results if isinstance(r, Exception)]
    }
```

## 💾 Sistema de Cache

```python
from functools import lru_cache
from datetime import datetime, timedelta

class SimpleCache:
    def __init__(self, ttl_seconds=300):
        self.cache = {}
        self.ttl = ttl_seconds

    def get(self, key):
        if key in self.cache:
            data, timestamp = self.cache[key]
            if datetime.now() - timestamp < timedelta(seconds=self.ttl):
                return data
            else:
                del self.cache[key]
        return None

    def set(self, key, value):
        self.cache[key] = (value, datetime.now())

cache = SimpleCache()

@lru_cache(maxsize=100)
async def get_usuario_cached(usuario_id: int):
    cached = cache.get(f"usuario_{usuario_id}")
    if cached:
        return cached

    usuario = await client.get_usuario(usuario_id)
    if usuario:
        cache.set(f"usuario_{usuario_id}", usuario)

    return usuario
```

## 📈 Métricas y Monitoreo

```python
from collections import defaultdict
from datetime import datetime

class MetricsCollector:
    def __init__(self):
        self.request_count = defaultdict(int)
        self.response_times = defaultdict(list)
        self.errors = defaultdict(int)

    def record_request(self, endpoint, response_time, status_code):
        self.request_count[endpoint] += 1
        self.response_times[endpoint].append(response_time)
        if status_code >= 400:
            self.errors[endpoint] += 1

    def get_stats(self):
        return {
            "requests": dict(self.request_count),
            "avg_response_time": {
                endpoint: sum(times) / len(times)
                for endpoint, times in self.response_times.items()
            },
            "errors": dict(self.errors)
        }

metrics = MetricsCollector()

@router.get("/metrics")
async def get_metrics():
    return metrics.get_stats()
```

## 🔍 Búsquedas Unificadas

```python
@router.get("/buscar/global")
async def busqueda_global(q: str, tipo: str = None):
    """Búsqueda unificada en todos los microservicios"""

    tasks = []

    if not tipo or tipo == "usuarios":
        tasks.append(client.buscar_usuarios(q))

    if not tipo or tipo == "cursos":
        tasks.append(client.buscar_cursos(q))

    if not tipo or tipo == "libros":
        tasks.append(client.buscar_libros(q))

    results = await asyncio.gather(*tasks, return_exceptions=True)

    return {
        "query": q,
        "resultados": {
            "usuarios": results[0] if len(results) > 0 and not isinstance(results[0], Exception) else [],
            "cursos": results[1] if len(results) > 1 and not isinstance(results[1], Exception) else [],
            "libros": results[2] if len(results) > 2 and not isinstance(results[2], Exception) else []
        }
    }
```

## 🧪 Testing

```python
import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock, patch

@pytest.mark.asyncio
async def test_dashboard_estudiante():
    with patch('client.get_usuario') as mock_usuario, \
         patch('client.get_matriculas_estudiante') as mock_matriculas, \
         patch('client.get_prestamos_usuario') as mock_prestamos:

        mock_usuario.return_value = {"id": 1, "nombre": "Test"}
        mock_matriculas.return_value = [{"estado": "activa", "curso": {"creditos": 4}}]
        mock_prestamos.return_value = [{"estado": "activo"}]

        async with AsyncClient(app=app, base_url="http://test") as ac:
            response = await ac.get("/dashboard/estudiante/1")

        assert response.status_code == 200
        data = response.json()
        assert data["usuario"]["id"] == 1
        assert data["resumen_academico"]["cursos_actuales"] == 1
```

## 📊 Ejemplos de Uso

### Obtener Dashboard de Estudiante

```bash
curl "http://localhost:8004/dashboard/estudiante/1"
```

### Búsqueda Global

```bash
curl "http://localhost:8004/buscar/global?q=programacion&tipo=cursos"
```

### Estado de Conectividad

```bash
curl "http://localhost:8004/health"
```

## 🔧 Configuración Avanzada

### Retry Logic

```python
import asyncio
from functools import wraps

def retry(max_attempts=3, delay=1):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            for attempt in range(max_attempts):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_attempts - 1:
                        raise e
                    await asyncio.sleep(delay * (2 ** attempt))
            return None
        return wrapper
    return decorator

@retry(max_attempts=3)
async def reliable_request(url):
    async with AsyncClient() as client:
        response = await client.get(url)
        response.raise_for_status()
        return response.json()
```

## 🚨 Consideraciones de Producción

- **Timeouts**: Configurar timeouts apropiados para evitar bloqueos
- **Circuit Breaker**: Implementar para manejar fallos de servicios
- **Load Balancing**: Distribuir carga entre instancias
- **Monitoring**: Métricas de latencia y disponibilidad
- **Logging**: Trazabilidad de requests entre servicios

---

**Desarrollado para el Sistema de Intranet Universitario**
