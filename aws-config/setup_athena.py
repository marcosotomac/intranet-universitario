import boto3
import json
import time
import logging
from datetime import datetime

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AthenaSetup:
    def __init__(self, region='us-east-1'):
        self.region = region
        self.athena_client = boto3.client('athena', region_name=region)
        self.s3_client = boto3.client('s3', region_name=region)
        self.workgroup_name = 'intranet-analytics'
        self.database_name = 'intranet_analytics'
        self.s3_bucket = 'intranet-analytics-data'
        self.results_location = f's3://{self.s3_bucket}/athena-results/'

    def crear_workgroup(self):
        """Crea un workgroup dedicado para analytics de intranet"""
        try:
            configuration = {
                'ResultConfigurationUpdates': {
                    'OutputLocation': self.results_location,
                    'EncryptionConfiguration': {
                        'EncryptionOption': 'SSE_S3'
                    }
                },
                'EnforceWorkGroupConfiguration': True,
                'PublishCloudWatchMetrics': True,
                'BytesScannedCutoffPerQuery': 1000000000,  # 1GB limit
                'RequesterPaysEnabled': False
            }

            self.athena_client.create_work_group(
                Name=self.workgroup_name,
                Description='Workgroup para analytics de intranet universitario',
                Configuration=configuration,
                Tags=[
                    {'Key': 'Project', 'Value': 'Intranet-Universitario'},
                    {'Key': 'Environment', 'Value': 'Production'},
                    {'Key': 'Owner', 'Value': 'Analytics-Team'}
                ]
            )

            logger.info(
                f"Workgroup '{self.workgroup_name}' creado exitosamente")
            return True

        except self.athena_client.exceptions.InvalidRequestException as e:
            if 'already exists' in str(e):
                logger.info(f"Workgroup '{self.workgroup_name}' ya existe")
                return True
            else:
                logger.error(f"Error creando workgroup: {e}")
                return False
        except Exception as e:
            logger.error(f"Error inesperado creando workgroup: {e}")
            return False

    def ejecutar_consulta(self, consulta, descripcion=""):
        """Ejecuta una consulta en Athena"""
        try:
            response = self.athena_client.start_query_execution(
                QueryString=consulta,
                QueryExecutionContext={'Database': self.database_name},
                WorkGroup=self.workgroup_name
            )

            query_execution_id = response['QueryExecutionId']
            logger.info(
                f"Iniciando consulta: {descripcion} (ID: {query_execution_id})")

            # Esperar a que la consulta termine
            while True:
                response = self.athena_client.get_query_execution(
                    QueryExecutionId=query_execution_id
                )

                status = response['QueryExecution']['Status']['State']

                if status == 'SUCCEEDED':
                    logger.info(
                        f"Consulta completada exitosamente: {descripcion}")
                    return True
                elif status in ['FAILED', 'CANCELLED']:
                    error = response['QueryExecution']['Status'].get(
                        'StateChangeReason', 'Error desconocido')
                    logger.error(f"Consulta falló: {descripcion} - {error}")
                    return False

                time.sleep(2)

        except Exception as e:
            logger.error(f"Error ejecutando consulta '{descripcion}': {e}")
            return False

    def crear_vistas(self):
        """Crea las vistas principales para analytics"""

        # Vista 1: Usuarios por rol
        vista_usuarios_rol = """
        CREATE OR REPLACE VIEW vista_usuarios_por_rol AS
        SELECT 
            r.nombre as rol_nombre,
            r.descripcion as rol_descripcion,
            COUNT(u.id) as total_usuarios,
            COUNT(CASE WHEN u.fecha_creacion >= date_add('day', -30, current_date) THEN 1 END) as usuarios_ultimo_mes,
            MIN(u.fecha_creacion) as primer_registro,
            MAX(u.fecha_creacion) as ultimo_registro
        FROM usuarios u
        JOIN roles r ON u.rol_id = r.id
        GROUP BY r.id, r.nombre, r.descripcion
        ORDER BY total_usuarios DESC
        """

        # Vista 2: Matrículas por curso
        vista_matriculas_curso = """
        CREATE OR REPLACE VIEW vista_matriculas_por_curso AS
        SELECT 
            c.codigo as curso_codigo,
            c.nombre as curso_nombre,
            c.creditos,
            COUNT(m.id) as total_matriculas,
            COUNT(CASE WHEN m.estado = 'activa' THEN 1 END) as matriculas_activas,
            COUNT(CASE WHEN m.fecha_matricula >= date_add('month', -1, current_date) THEN 1 END) as matriculas_mes_actual,
            MIN(m.fecha_matricula) as primera_matricula,
            MAX(m.fecha_matricula) as ultima_matricula
        FROM cursos c
        LEFT JOIN matriculas m ON c.id = m.curso_id
        GROUP BY c.id, c.codigo, c.nombre, c.creditos
        ORDER BY total_matriculas DESC
        """

        vistas = [
            (vista_usuarios_rol, "Vista de usuarios por rol"),
            (vista_matriculas_curso, "Vista de matrículas por curso")
        ]

        exitos = []
        for consulta, descripcion in vistas:
            exito = self.ejecutar_consulta(consulta, descripcion)
            exitos.append(exito)
            time.sleep(5)  # Pausa entre consultas

        return all(exitos)

    def verificar_tablas(self):
        """Verifica que todas las tablas existan en el catálogo"""
        consulta_verificacion = """
        SELECT table_name, table_type
        FROM information_schema.tables 
        WHERE table_schema = 'intranet_analytics'
        ORDER BY table_name
        """

        return self.ejecutar_consulta(consulta_verificacion, "Verificación de tablas")

    def crear_consultas_ejemplo(self):
        """Crea algunas consultas de ejemplo para testing"""

        # Consulta de ejemplo 1: Top usuarios
        consulta_top_usuarios = """
        SELECT 
            nombre,
            email,
            fecha_creacion,
            COUNT(*) OVER() as total_usuarios
        FROM usuarios 
        LIMIT 10
        """

        # Consulta de ejemplo 2: Estadísticas de biblioteca
        consulta_biblioteca = """
        SELECT 
            categoria,
            COUNT(*) as total_libros,
            COUNT(CASE WHEN disponible = true THEN 1 END) as libros_disponibles
        FROM libros 
        GROUP BY categoria
        ORDER BY total_libros DESC
        """

        consultas = [
            (consulta_top_usuarios, "Top 10 usuarios"),
            (consulta_biblioteca, "Estadísticas de biblioteca")
        ]

        exitos = []
        for consulta, descripcion in consultas:
            exito = self.ejecutar_consulta(consulta, f"Ejemplo: {descripcion}")
            exitos.append(exito)
            time.sleep(3)

        return all(exitos)

    def configurar_todo(self):
        """Configura toda la infraestructura de Athena"""
        logger.info("Iniciando configuración de Amazon Athena...")

        # 1. Crear workgroup
        if not self.crear_workgroup():
            return False

        # 2. Verificar que las tablas existan
        logger.info("Verificando tablas en el catálogo...")
        if not self.verificar_tablas():
            logger.warning(
                "No se pudieron verificar las tablas. Continuando...")

        # 3. Crear vistas
        logger.info("Creando vistas de analytics...")
        if not self.crear_vistas():
            logger.warning("Error creando vistas. Continuando...")

        # 4. Ejecutar consultas de ejemplo
        logger.info("Ejecutando consultas de ejemplo...")
        if not self.crear_consultas_ejemplo():
            logger.warning("Error en consultas de ejemplo. Continuando...")

        logger.info("Configuración de Amazon Athena completada")
        return True

    def obtener_informacion(self):
        """Retorna información de configuración"""
        return {
            'workgroup': self.workgroup_name,
            'database': self.database_name,
            'results_location': self.results_location,
            'region': self.region
        }


def main():
    """Función principal"""
    setup = AthenaSetup()
    success = setup.configurar_todo()

    if success:
        info = setup.obtener_informacion()
        print("\n✅ Configuración de Amazon Athena completada")
        print(f"🏢 Workgroup: {info['workgroup']}")
        print(f"🗃️  Database: {info['database']}")
        print(f"📊 Results Location: {info['results_location']}")
        print(f"🌎 Region: {info['region']}")
        print("\n📋 Próximos pasos:")
        print("1. Ejecutar scripts de ingesta para poblar las tablas")
        print("2. Usar Athena Console para ejecutar consultas")
        print("3. Conectar herramientas de BI (QuickSight, Tableau, etc.)")
    else:
        print("❌ Error en la configuración de Athena")
        exit(1)


if __name__ == "__main__":
    main()
