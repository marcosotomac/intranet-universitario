from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import httpx
import asyncio
import os
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
MS1_BASE_URL = os.getenv("MS1_BASE_URL", "http://localhost:8001")
MS2_BASE_URL = os.getenv("MS2_BASE_URL", "http://localhost:8002")
MS3_BASE_URL = os.getenv("MS3_BASE_URL", "http://localhost:8003")

# FastAPI app
app = FastAPI(
    title="MS4 - Orquestador API",
    description="Microservicio orquestador que agrega datos de múltiples servicios",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic Models


class UsuarioResumen(BaseModel):
    id: int
    nombre: str
    apellido: str
    email: str
    facultad: Optional[str]
    escuela: Optional[str]
    rol: str


class CursoInfo(BaseModel):
    id: int
    codigo: str
    nombre: str
    creditos: int
    estado_matricula: Optional[str]
    nota_final: Optional[float]


class PrestamoInfo(BaseModel):
    id: str
    titulo_libro: str
    fecha_prestamo: datetime
    fecha_vencimiento: datetime
    estado: str


class ResumenEstudiante(BaseModel):
    usuario: UsuarioResumen
    cursos_actuales: List[CursoInfo]
    historial_academico: List[CursoInfo]
    prestamos_activos: List[PrestamoInfo]
    estadisticas: Dict[str, Any]


class DashboardDocente(BaseModel):
    usuario: UsuarioResumen
    secciones_asignadas: List[Dict[str, Any]]
    total_estudiantes: int
    promedio_general: float
    comunicados_recientes: List[Dict[str, Any]]

# HTTP Client with timeout


async def get_http_client():
    return httpx.AsyncClient(timeout=10.0)

# Health check endpoint


@app.get("/health")
async def health_check():
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            # Check all microservices
            tasks = [
                client.get(f"{MS1_BASE_URL}/health"),
                client.get(f"{MS2_BASE_URL}/health"),
                client.get(f"{MS3_BASE_URL}/health")
            ]

            responses = await asyncio.gather(*tasks, return_exceptions=True)

            services_status = {
                "ms1-usuarios": "healthy" if not isinstance(responses[0], Exception) and responses[0].status_code == 200 else "unhealthy",
                "ms2-cursos": "healthy" if not isinstance(responses[1], Exception) and responses[1].status_code == 200 else "unhealthy",
                "ms3-biblioteca": "healthy" if not isinstance(responses[2], Exception) and responses[2].status_code == 200 else "unhealthy"
            }

            overall_status = "healthy" if all(
                status == "healthy" for status in services_status.values()) else "degraded"

            return {
                "status": overall_status,
                "service": "ms4-orquestador",
                "dependencies": services_status,
                "timestamp": datetime.now().isoformat()
            }
    except Exception as e:
        logger.error(f"Health check error: {e}")
        return {
            "status": "unhealthy",
            "service": "ms4-orquestador",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }


@app.get("/estudiante/{estudiante_id}/resumen", response_model=ResumenEstudiante)
async def get_resumen_estudiante(estudiante_id: int):
    """
    Obtiene un resumen completo del estudiante agregando datos de los 3 microservicios
    """
    try:
        async with get_http_client() as client:
            # Obtener datos del usuario (MS1)
            logger.info(
                f"Obteniendo datos de usuario {estudiante_id} desde MS1")
            user_response = await client.get(f"{MS1_BASE_URL}/usuarios/{estudiante_id}")
            if user_response.status_code != 200:
                raise HTTPException(
                    status_code=404, detail="Usuario no encontrado")

            usuario_data = user_response.json()

            # Obtener roles del usuario (MS1)
            roles_response = await client.get(f"{MS1_BASE_URL}/usuarios/{estudiante_id}/roles")
            roles = roles_response.json() if roles_response.status_code == 200 else []
            rol_principal = roles[0]["nombre"] if roles else "estudiante"

            # Obtener matrículas del estudiante (MS2)
            logger.info(
                f"Obteniendo matrículas de estudiante {estudiante_id} desde MS2")
            matriculas_response = await client.get(f"{MS2_BASE_URL}/matriculas/estudiante/{estudiante_id}")
            matriculas = matriculas_response.json(
            ) if matriculas_response.status_code == 200 else []

            # Obtener préstamos activos (MS3)
            logger.info(
                f"Obteniendo préstamos de usuario {estudiante_id} desde MS3")
            prestamos_response = await client.get(f"{MS3_BASE_URL}/prestamos/usuario/{estudiante_id}")
            prestamos = prestamos_response.json() if prestamos_response.status_code == 200 else []

            # Procesar datos
            usuario_resumen = UsuarioResumen(
                id=usuario_data["id"],
                nombre=usuario_data["nombre"],
                apellido=usuario_data["apellido"],
                email=usuario_data["email"],
                facultad=usuario_data.get("facultad"),
                escuela=usuario_data.get("escuela"),
                rol=rol_principal
            )

            # Separar cursos actuales e historial
            periodo_actual = "2024-1"  # Esto debería venir de configuración
            cursos_actuales = []
            historial_academico = []

            for matricula in matriculas:
                curso_info = CursoInfo(
                    id=matricula.get("seccion", {}).get(
                        "curso", {}).get("id", 0),
                    codigo=matricula.get("seccion", {}).get(
                        "curso", {}).get("codigo", ""),
                    nombre=matricula.get("seccion", {}).get(
                        "curso", {}).get("nombre", ""),
                    creditos=matricula.get("seccion", {}).get(
                        "curso", {}).get("creditos", 0),
                    estado_matricula=matricula.get("estadoMatricula"),
                    nota_final=matricula.get("notaFinal")
                )

                if matricula.get("periodoAcademico") == periodo_actual:
                    cursos_actuales.append(curso_info)
                else:
                    historial_academico.append(curso_info)

            # Procesar préstamos activos
            prestamos_activos = []
            for prestamo in prestamos:
                if prestamo.get("estado") in ["ACTIVO", "RENOVADO"]:
                    prestamo_info = PrestamoInfo(
                        id=prestamo["_id"],
                        titulo_libro=prestamo.get(
                            "libroId", {}).get("titulo", ""),
                        fecha_prestamo=datetime.fromisoformat(
                            prestamo["fechaPrestamo"].replace("Z", "+00:00")),
                        fecha_vencimiento=datetime.fromisoformat(
                            prestamo["fechaVencimiento"].replace("Z", "+00:00")),
                        estado=prestamo["estado"]
                    )
                    prestamos_activos.append(prestamo_info)

            # Calcular estadísticas
            creditos_actuales = sum(
                curso.creditos for curso in cursos_actuales)
            promedio_general = sum(curso.nota_final for curso in historial_academico if curso.nota_final) / len(
                [c for c in historial_academico if c.nota_final]) if historial_academico else 0.0

            estadisticas = {
                "creditos_actuales": creditos_actuales,
                "promedio_general": round(promedio_general, 2),
                "cursos_aprobados": len([c for c in historial_academico if c.nota_final and c.nota_final >= 11]),
                "prestamos_activos_count": len(prestamos_activos),
                "total_cursos": len(historial_academico)
            }

            return ResumenEstudiante(
                usuario=usuario_resumen,
                cursos_actuales=cursos_actuales,
                historial_academico=historial_academico,
                prestamos_activos=prestamos_activos,
                estadisticas=estadisticas
            )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting student summary: {e}")
        raise HTTPException(status_code=500, detail=f"Error interno: {str(e)}")


@app.get("/docente/{docente_id}/dashboard", response_model=DashboardDocente)
async def get_dashboard_docente(docente_id: int):
    """
    Obtiene dashboard del docente con información de sus secciones y estudiantes
    """
    try:
        async with get_http_client() as client:
            # Obtener datos del docente (MS1)
            logger.info(f"Obteniendo datos de docente {docente_id} desde MS1")
            user_response = await client.get(f"{MS1_BASE_URL}/usuarios/{docente_id}")
            if user_response.status_code != 200:
                raise HTTPException(
                    status_code=404, detail="Docente no encontrado")

            usuario_data = user_response.json()

            # Obtener roles del usuario (MS1)
            roles_response = await client.get(f"{MS1_BASE_URL}/usuarios/{docente_id}/roles")
            roles = roles_response.json() if roles_response.status_code == 200 else []
            rol_principal = roles[0]["nombre"] if roles else "docente"

            # TODO: Implementar obtención de secciones asignadas al docente (MS2)
            # Esta funcionalidad requiere endpoints adicionales en MS2

            usuario_resumen = UsuarioResumen(
                id=usuario_data["id"],
                nombre=usuario_data["nombre"],
                apellido=usuario_data["apellido"],
                email=usuario_data["email"],
                facultad=usuario_data.get("facultad"),
                escuela=usuario_data.get("escuela"),
                rol=rol_principal
            )

            # Datos mock para demostración (en implementación real vendrían de MS2)
            secciones_asignadas = [
                {
                    "seccion_id": 1,
                    "curso_codigo": "CS101",
                    "curso_nombre": "Introducción a la Programación",
                    "estudiantes_matriculados": 25,
                    "aula": "A-101"
                }
            ]

            comunicados_recientes = [
                {
                    "id": 1,
                    "titulo": "Examen Parcial - CS101",
                    "fecha": datetime.now().isoformat(),
                    "prioridad": "alta"
                }
            ]

            return DashboardDocente(
                usuario=usuario_resumen,
                secciones_asignadas=secciones_asignadas,
                total_estudiantes=25,
                promedio_general=14.5,
                comunicados_recientes=comunicados_recientes
            )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting teacher dashboard: {e}")
        raise HTTPException(status_code=500, detail=f"Error interno: {str(e)}")


@app.get("/usuarios/search")
async def search_usuarios(q: str, limit: int = 10):
    """
    Buscar usuarios y enriquecer con información de otros servicios
    """
    try:
        async with get_http_client() as client:
            # Buscar usuarios en MS1
            response = await client.get(f"{MS1_BASE_URL}/usuarios", params={"limit": limit})
            if response.status_code != 200:
                raise HTTPException(
                    status_code=500, detail="Error buscando usuarios")

            usuarios = response.json()

            # Filtrar por término de búsqueda (implementación simple)
            filtered_usuarios = [
                u for u in usuarios if
                q.lower() in u.get("nombre", "").lower() or
                q.lower() in u.get("apellido", "").lower() or
                q.lower() in u.get("email", "").lower()
            ]

            return filtered_usuarios[:limit]

    except Exception as e:
        logger.error(f"Error searching users: {e}")
        raise HTTPException(status_code=500, detail=f"Error interno: {str(e)}")


@app.get("/estadisticas/generales")
async def get_estadisticas_generales():
    """
    Obtiene estadísticas generales agregando datos de todos los microservicios
    """
    try:
        async with get_http_client() as client:
            # Obtener estadísticas de cada microservicio de forma paralela
            tasks = [
                # Solo para obtener total
                client.get(f"{MS1_BASE_URL}/usuarios", params={"limit": 1}),
                # Solo para obtener total
                client.get(f"{MS2_BASE_URL}/cursos", params={"limit": 1}),
                # Solo para obtener total
                client.get(f"{MS3_BASE_URL}/libros", params={"limit": 1})
            ]

            responses = await asyncio.gather(*tasks, return_exceptions=True)

            estadisticas = {
                "usuarios_activos": 0,
                "cursos_disponibles": 0,
                "libros_disponibles": 0,
                "prestamos_activos": 0,
                "timestamp": datetime.now().isoformat()
            }

            # Procesar respuestas (implementación simplificada)
            if not isinstance(responses[0], Exception) and responses[0].status_code == 200:
                # Extraer total de usuarios de la respuesta
                estadisticas["usuarios_activos"] = len(responses[0].json())

            if not isinstance(responses[1], Exception) and responses[1].status_code == 200:
                # Extraer total de cursos de la respuesta
                data = responses[1].json()
                if "pagination" in data:
                    estadisticas["cursos_disponibles"] = data["pagination"]["total"]

            if not isinstance(responses[2], Exception) and responses[2].status_code == 200:
                # Extraer total de libros de la respuesta
                data = responses[2].json()
                if "pagination" in data:
                    estadisticas["libros_disponibles"] = data["pagination"]["total"]

            return estadisticas

    except Exception as e:
        logger.error(f"Error getting general statistics: {e}")
        raise HTTPException(status_code=500, detail=f"Error interno: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8004))
    uvicorn.run(app, host="0.0.0.0", port=port)
