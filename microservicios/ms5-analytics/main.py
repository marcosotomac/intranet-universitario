from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import boto3
from pyathena import connect
from pyathena.pandas.cursor import PandasCursor
import pandas as pd
import os
import logging
from datetime import datetime, timedelta
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_DEFAULT_REGION = os.getenv("AWS_DEFAULT_REGION", "us-east-1")
ATHENA_S3_OUTPUT_LOCATION = os.getenv("ATHENA_S3_OUTPUT_LOCATION")
ATHENA_DATABASE = os.getenv("ATHENA_DATABASE", "intranet_analytics")

# FastAPI app
app = FastAPI(
    title="MS5 - Analytics API",
    description="Microservicio de analytics que consulta datos desde AWS Athena",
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


class KPIResponse(BaseModel):
    metric: str
    value: float
    description: str
    timestamp: datetime
    filters: Dict[str, Any]


class AprobacionKPI(BaseModel):
    curso: str
    seccion: str
    total_estudiantes: int
    aprobados: int
    desaprobados: int
    tasa_aprobacion: float
    promedio_general: float


class DistribucionNotasKPI(BaseModel):
    curso: str
    rango_notas: str
    cantidad_estudiantes: int
    porcentaje: float


class UsoBibliotecaKPI(BaseModel):
    escuela: str
    total_prestamos: int
    estudiantes_activos: int
    libros_mas_prestados: List[Dict[str, Any]]
    promedio_prestamos_por_estudiante: float


class EngagementComunicadosKPI(BaseModel):
    facultad: str
    total_comunicados: int
    promedio_interacciones: float
    temas_populares: List[str]

# Athena connection


def get_athena_connection():
    """Create Athena connection using pyathena"""
    try:
        return connect(
            aws_access_key_id=AWS_ACCESS_KEY_ID,
            aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
            s3_staging_dir=ATHENA_S3_OUTPUT_LOCATION,
            region_name=AWS_DEFAULT_REGION,
            cursor_class=PandasCursor
        )
    except Exception as e:
        logger.error(f"Error connecting to Athena: {e}")
        raise HTTPException(
            status_code=500, detail="Error conectando a AWS Athena")


def execute_athena_query(query: str) -> pd.DataFrame:
    """Execute query in Athena and return DataFrame"""
    try:
        conn = get_athena_connection()
        cursor = conn.cursor()

        logger.info(f"Executing Athena query: {query[:100]}...")
        df = cursor.execute(query).as_pandas()
        cursor.close()
        conn.close()

        return df
    except Exception as e:
        logger.error(f"Error executing Athena query: {e}")
        raise HTTPException(
            status_code=500, detail=f"Error ejecutando consulta: {str(e)}")

# Health check endpoint


@app.get("/health")
async def health_check():
    try:
        # Test Athena connection
        test_query = f"SELECT 1 as test FROM {ATHENA_DATABASE}.usuarios_data LIMIT 1"
        execute_athena_query(test_query)

        return {
            "status": "healthy",
            "service": "ms5-analytics",
            "athena_database": ATHENA_DATABASE,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "service": "ms5-analytics",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }


@app.get("/kpi/aprobacion", response_model=List[AprobacionKPI])
async def get_kpi_aprobacion(
    curso: Optional[str] = Query(
        None, description="Filtrar por código de curso"),
    periodo: Optional[str] = Query("2024-1", description="Periodo académico"),
    escuela: Optional[str] = Query(None, description="Filtrar por escuela")
):
    """
    KPI de tasa de aprobación por curso y sección
    """
    try:
        # Consulta SQL que une tablas de cursos, matriculas y usuarios
        where_clauses = ["m.estado_aprobacion IS NOT NULL"]

        if curso:
            where_clauses.append(f"c.codigo = '{curso}'")
        if periodo:
            where_clauses.append(f"m.periodo_academico = '{periodo}'")
        if escuela:
            where_clauses.append(f"u.escuela = '{escuela}'")

        where_clause = " AND ".join(where_clauses)

        query = f"""
        SELECT 
            c.codigo as curso,
            s.codigo as seccion,
            COUNT(*) as total_estudiantes,
            SUM(CASE WHEN m.estado_aprobacion = 'APROBADO' THEN 1 ELSE 0 END) as aprobados,
            SUM(CASE WHEN m.estado_aprobacion = 'DESAPROBADO' THEN 1 ELSE 0 END) as desaprobados,
            ROUND(
                CAST(SUM(CASE WHEN m.estado_aprobacion = 'APROBADO' THEN 1 ELSE 0 END) AS DOUBLE) / 
                COUNT(*) * 100, 2
            ) as tasa_aprobacion,
            ROUND(AVG(m.nota_final), 2) as promedio_general
        FROM {ATHENA_DATABASE}.matriculas_data m
        JOIN {ATHENA_DATABASE}.secciones_data s ON m.seccion_id = s.id
        JOIN {ATHENA_DATABASE}.cursos_data c ON s.curso_id = c.id
        JOIN {ATHENA_DATABASE}.usuarios_data u ON m.estudiante_id = u.id
        WHERE {where_clause}
        GROUP BY c.codigo, s.codigo, c.nombre
        ORDER BY tasa_aprobacion DESC
        """

        df = execute_athena_query(query)

        results = []
        for _, row in df.iterrows():
            results.append(AprobacionKPI(
                curso=row['curso'],
                seccion=row['seccion'],
                total_estudiantes=int(row['total_estudiantes']),
                aprobados=int(row['aprobados']),
                desaprobados=int(row['desaprobados']),
                tasa_aprobacion=float(row['tasa_aprobacion']),
                promedio_general=float(row['promedio_general'])
            ))

        return results

    except Exception as e:
        logger.error(f"Error getting aprobacion KPI: {e}")
        raise HTTPException(
            status_code=500, detail=f"Error obteniendo KPI de aprobación: {str(e)}")


@app.get("/kpi/distribucion-notas", response_model=List[DistribucionNotasKPI])
async def get_kpi_distribucion_notas(
    curso: Optional[str] = Query(
        None, description="Filtrar por código de curso"),
    periodo: Optional[str] = Query("2024-1", description="Periodo académico")
):
    """
    KPI de distribución de notas por rangos
    """
    try:
        where_clauses = ["m.nota_final IS NOT NULL"]

        if curso:
            where_clauses.append(f"c.codigo = '{curso}'")
        if periodo:
            where_clauses.append(f"m.periodo_academico = '{periodo}'")

        where_clause = " AND ".join(where_clauses)

        query = f"""
        SELECT 
            c.codigo as curso,
            CASE 
                WHEN m.nota_final >= 0 AND m.nota_final < 11 THEN '0-10 (Desaprobado)'
                WHEN m.nota_final >= 11 AND m.nota_final < 14 THEN '11-13 (Aprobado)'
                WHEN m.nota_final >= 14 AND m.nota_final < 17 THEN '14-16 (Bueno)'
                WHEN m.nota_final >= 17 AND m.nota_final <= 20 THEN '17-20 (Excelente)'
                ELSE 'Sin calificar'
            END as rango_notas,
            COUNT(*) as cantidad_estudiantes
        FROM {ATHENA_DATABASE}.matriculas_data m
        JOIN {ATHENA_DATABASE}.secciones_data s ON m.seccion_id = s.id
        JOIN {ATHENA_DATABASE}.cursos_data c ON s.curso_id = c.id
        WHERE {where_clause}
        GROUP BY c.codigo, 
            CASE 
                WHEN m.nota_final >= 0 AND m.nota_final < 11 THEN '0-10 (Desaprobado)'
                WHEN m.nota_final >= 11 AND m.nota_final < 14 THEN '11-13 (Aprobado)'
                WHEN m.nota_final >= 14 AND m.nota_final < 17 THEN '14-16 (Bueno)'
                WHEN m.nota_final >= 17 AND m.nota_final <= 20 THEN '17-20 (Excelente)'
                ELSE 'Sin calificar'
            END
        ORDER BY c.codigo, cantidad_estudiantes DESC
        """

        df = execute_athena_query(query)

        # Calcular porcentajes por curso
        results = []
        for curso_code in df['curso'].unique():
            curso_df = df[df['curso'] == curso_code]
            total_estudiantes = curso_df['cantidad_estudiantes'].sum()

            for _, row in curso_df.iterrows():
                porcentaje = (row['cantidad_estudiantes'] /
                              total_estudiantes) * 100
                results.append(DistribucionNotasKPI(
                    curso=row['curso'],
                    rango_notas=row['rango_notas'],
                    cantidad_estudiantes=int(row['cantidad_estudiantes']),
                    porcentaje=round(porcentaje, 2)
                ))

        return results

    except Exception as e:
        logger.error(f"Error getting distribucion notas KPI: {e}")
        raise HTTPException(
            status_code=500, detail=f"Error obteniendo distribución de notas: {str(e)}")


@app.get("/kpi/uso-biblioteca", response_model=List[UsoBibliotecaKPI])
async def get_kpi_uso_biblioteca(
    escuela: Optional[str] = Query(None, description="Filtrar por escuela"),
    fecha_inicio: Optional[str] = Query(
        None, description="Fecha inicio (YYYY-MM-DD)"),
    fecha_fin: Optional[str] = Query(
        None, description="Fecha fin (YYYY-MM-DD)")
):
    """
    KPI de uso de biblioteca por escuela
    """
    try:
        where_clauses = ["p.estado IN ('ACTIVO', 'DEVUELTO')"]

        if escuela:
            where_clauses.append(f"u.escuela = '{escuela}'")
        if fecha_inicio:
            where_clauses.append(
                f"DATE(p.fecha_prestamo) >= DATE('{fecha_inicio}')")
        if fecha_fin:
            where_clauses.append(
                f"DATE(p.fecha_prestamo) <= DATE('{fecha_fin}')")

        where_clause = " AND ".join(where_clauses)

        query = f"""
        SELECT 
            u.escuela,
            COUNT(*) as total_prestamos,
            COUNT(DISTINCT u.id) as estudiantes_activos,
            ROUND(CAST(COUNT(*) AS DOUBLE) / COUNT(DISTINCT u.id), 2) as promedio_prestamos_por_estudiante
        FROM {ATHENA_DATABASE}.prestamos_data p
        JOIN {ATHENA_DATABASE}.usuarios_data u ON p.usuario_id = u.id
        WHERE {where_clause}
        GROUP BY u.escuela
        ORDER BY total_prestamos DESC
        """

        df = execute_athena_query(query)

        # Query para libros más prestados por escuela
        libros_query = f"""
        SELECT 
            u.escuela,
            l.titulo,
            COUNT(*) as veces_prestado
        FROM {ATHENA_DATABASE}.prestamos_data p
        JOIN {ATHENA_DATABASE}.usuarios_data u ON p.usuario_id = u.id
        JOIN {ATHENA_DATABASE}.libros_data l ON p.libro_id = l.id
        WHERE {where_clause}
        GROUP BY u.escuela, l.titulo
        ORDER BY u.escuela, veces_prestado DESC
        """

        libros_df = execute_athena_query(libros_query)

        results = []
        for _, row in df.iterrows():
            # Obtener top 5 libros más prestados para esta escuela
            escuela_libros = libros_df[libros_df['escuela']
                                       == row['escuela']].head(5)
            libros_mas_prestados = [
                {"titulo": libro['titulo'], "veces_prestado": int(
                    libro['veces_prestado'])}
                for _, libro in escuela_libros.iterrows()
            ]

            results.append(UsoBibliotecaKPI(
                escuela=row['escuela'],
                total_prestamos=int(row['total_prestamos']),
                estudiantes_activos=int(row['estudiantes_activos']),
                libros_mas_prestados=libros_mas_prestados,
                promedio_prestamos_por_estudiante=float(
                    row['promedio_prestamos_por_estudiante'])
            ))

        return results

    except Exception as e:
        logger.error(f"Error getting uso biblioteca KPI: {e}")
        raise HTTPException(
            status_code=500, detail=f"Error obteniendo KPI de biblioteca: {str(e)}")


@app.get("/kpi/engagement-comunicados", response_model=List[EngagementComunicadosKPI])
async def get_kpi_engagement_comunicados(
    facultad: Optional[str] = Query(None, description="Filtrar por facultad"),
    mes: Optional[str] = Query(None, description="Filtrar por mes (YYYY-MM)")
):
    """
    KPI de engagement con comunicados por facultad
    """
    try:
        # Nota: Esta tabla requiere datos de comunicados que se implementarían en el sistema real
        where_clauses = ["c.estado = 'ACTIVO'"]

        if facultad:
            where_clauses.append(f"c.facultad = '{facultad}'")
        if mes:
            where_clauses.append(
                f"DATE_FORMAT(c.fecha_publicacion, '%Y-%m') = '{mes}'")

        where_clause = " AND ".join(where_clauses)

        # Query simulado para demostración (en implementación real vendría de tabla de comunicados)
        query = f"""
        SELECT 
            'Ingeniería' as facultad,
            15 as total_comunicados,
            8.5 as promedio_interacciones
        UNION ALL
        SELECT 
            'Medicina' as facultad,
            12 as total_comunicados,
            6.2 as promedio_interacciones
        UNION ALL
        SELECT 
            'Derecho' as facultad,
            10 as total_comunicados,
            7.8 as promedio_interacciones
        """

        df = execute_athena_query(query)

        results = []
        for _, row in df.iterrows():
            # Temas populares simulados (en implementación real vendría de análisis de texto)
            temas_populares = ["Exámenes", "Eventos", "Becas", "Conferencias"]

            results.append(EngagementComunicadosKPI(
                facultad=row['facultad'],
                total_comunicados=int(row['total_comunicados']),
                promedio_interacciones=float(row['promedio_interacciones']),
                temas_populares=temas_populares
            ))

        return results

    except Exception as e:
        logger.error(f"Error getting engagement comunicados KPI: {e}")
        raise HTTPException(
            status_code=500, detail=f"Error obteniendo KPI de comunicados: {str(e)}")


@app.get("/analytics/dashboard-summary")
async def get_dashboard_summary():
    """
    Resumen general para dashboard con métricas clave
    """
    try:
        # Queries para métricas principales
        queries = {
            "total_estudiantes": f"SELECT COUNT(*) as total FROM {ATHENA_DATABASE}.usuarios_data WHERE rol = 'estudiante'",
            "cursos_activos": f"SELECT COUNT(*) as total FROM {ATHENA_DATABASE}.cursos_data WHERE estado = true",
            "prestamos_activos": f"SELECT COUNT(*) as total FROM {ATHENA_DATABASE}.prestamos_data WHERE estado = 'ACTIVO'",
            "tasa_aprobacion_general": f"""
                SELECT ROUND(
                    CAST(SUM(CASE WHEN estado_aprobacion = 'APROBADO' THEN 1 ELSE 0 END) AS DOUBLE) / 
                    COUNT(*) * 100, 2
                ) as tasa 
                FROM {ATHENA_DATABASE}.matriculas_data 
                WHERE estado_aprobacion IS NOT NULL
            """
        }

        results = {}
        for key, query in queries.items():
            try:
                df = execute_athena_query(query)
                if key == "tasa_aprobacion_general":
                    results[key] = float(
                        df.iloc[0]['tasa']) if not df.empty else 0.0
                else:
                    results[key] = int(df.iloc[0]['total']
                                       ) if not df.empty else 0
            except Exception as e:
                logger.warning(f"Error in query {key}: {e}")
                results[key] = 0

        return {
            "total_estudiantes": results.get("total_estudiantes", 0),
            "cursos_activos": results.get("cursos_activos", 0),
            "prestamos_activos": results.get("prestamos_activos", 0),
            "tasa_aprobacion_general": results.get("tasa_aprobacion_general", 0.0),
            "timestamp": datetime.now().isoformat()
        }

    except Exception as e:
        logger.error(f"Error getting dashboard summary: {e}")
        raise HTTPException(
            status_code=500, detail=f"Error obteniendo resumen del dashboard: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8005))
    uvicorn.run(app, host="0.0.0.0", port=port)
