#!/usr/bin/env python3
"""
Script para verificar que toda la configuración AWS esté correcta
"""

import boto3
import sys
import logging
from datetime import datetime
from botocore.exceptions import ClientError, NoCredentialsError

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AWSVerification:
    def __init__(self, region='us-east-1'):
        self.region = region
        self.s3_bucket = 'intranet-analytics-data'
        self.database_name = 'intranet_analytics'
        self.workgroup_name = 'intranet-analytics'

        try:
            self.s3_client = boto3.client('s3', region_name=region)
            self.glue_client = boto3.client('glue', region_name=region)
            self.athena_client = boto3.client('athena', region_name=region)
        except NoCredentialsError:
            logger.error("❌ Credenciales AWS no encontradas")
            sys.exit(1)

    def verificar_s3(self):
        """Verifica bucket S3 y estructura"""
        logger.info("🔍 Verificando bucket S3...")

        try:
            # Verificar que el bucket existe
            self.s3_client.head_bucket(Bucket=self.s3_bucket)
            logger.info(f"✅ Bucket '{self.s3_bucket}' existe")

            # Verificar estructura de directorios
            directorios_esperados = [
                'data/usuarios/',
                'data/roles/',
                'data/cursos/',
                'data/matriculas/',
                'data/libros/',
                'data/prestamos/',
                'athena-results/'
            ]

            response = self.s3_client.list_objects_v2(
                Bucket=self.s3_bucket,
                Delimiter='/'
            )

            directorios_existentes = []
            if 'CommonPrefixes' in response:
                directorios_existentes = [prefix['Prefix']
                                          for prefix in response['CommonPrefixes']]

            for directorio in directorios_esperados:
                if directorio in directorios_existentes or self._existe_directorio(directorio):
                    logger.info(f"✅ Directorio '{directorio}' existe")
                else:
                    logger.warning(
                        f"⚠️  Directorio '{directorio}' no encontrado")

            return True

        except ClientError as e:
            logger.error(f"❌ Error verificando S3: {e}")
            return False

    def _existe_directorio(self, directorio):
        """Verifica si un directorio existe en S3"""
        try:
            response = self.s3_client.list_objects_v2(
                Bucket=self.s3_bucket,
                Prefix=directorio,
                MaxKeys=1
            )
            return 'Contents' in response
        except:
            return False

    def verificar_glue(self):
        """Verifica configuración de AWS Glue"""
        logger.info("🔍 Verificando AWS Glue...")

        try:
            # Verificar base de datos
            self.glue_client.get_database(Name=self.database_name)
            logger.info(f"✅ Base de datos '{self.database_name}' existe")

            # Verificar tablas
            tablas_esperadas = ['usuarios', 'roles',
                                'cursos', 'matriculas', 'libros', 'prestamos']

            response = self.glue_client.get_tables(
                DatabaseName=self.database_name)
            tablas_existentes = [tabla['Name']
                                 for tabla in response['TableList']]

            for tabla in tablas_esperadas:
                if tabla in tablas_existentes:
                    logger.info(f"✅ Tabla '{tabla}' existe")
                else:
                    logger.warning(f"⚠️  Tabla '{tabla}' no encontrada")

            logger.info(
                f"📋 Total de tablas encontradas: {len(tablas_existentes)}")
            return True

        except ClientError as e:
            logger.error(f"❌ Error verificando Glue: {e}")
            return False

    def verificar_athena(self):
        """Verifica configuración de Amazon Athena"""
        logger.info("🔍 Verificando Amazon Athena...")

        try:
            # Verificar workgroup
            self.athena_client.get_work_group(WorkGroup=self.workgroup_name)
            logger.info(f"✅ Workgroup '{self.workgroup_name}' existe")

            # Ejecutar consulta de prueba
            consulta_prueba = f"SELECT COUNT(*) as total_tablas FROM information_schema.tables WHERE table_schema = '{self.database_name}'"

            response = self.athena_client.start_query_execution(
                QueryString=consulta_prueba,
                QueryExecutionContext={'Database': self.database_name},
                WorkGroup=self.workgroup_name
            )

            query_id = response['QueryExecutionId']
            logger.info(f"✅ Consulta de prueba ejecutada (ID: {query_id})")

            return True

        except ClientError as e:
            logger.error(f"❌ Error verificando Athena: {e}")
            return False

    def verificar_conectividad(self):
        """Verifica conectividad general con AWS"""
        logger.info("🔍 Verificando conectividad AWS...")

        try:
            sts_client = boto3.client('sts', region_name=self.region)
            identity = sts_client.get_caller_identity()

            logger.info(f"✅ Conectado como: {identity.get('Arn')}")
            logger.info(f"📍 Cuenta AWS: {identity['Account']}")
            logger.info(f"🌎 Región: {self.region}")

            return True

        except ClientError as e:
            logger.error(f"❌ Error de conectividad: {e}")
            return False

    def verificar_permisos(self):
        """Verifica permisos básicos"""
        logger.info("🔍 Verificando permisos...")

        permisos_ok = True

        # Verificar permisos S3
        try:
            self.s3_client.list_objects_v2(Bucket=self.s3_bucket, MaxKeys=1)
            logger.info("✅ Permisos S3: ListObjects")
        except ClientError:
            logger.error("❌ Sin permisos S3: ListObjects")
            permisos_ok = False

        # Verificar permisos Glue
        try:
            self.glue_client.get_databases()
            logger.info("✅ Permisos Glue: GetDatabases")
        except ClientError:
            logger.error("❌ Sin permisos Glue: GetDatabases")
            permisos_ok = False

        # Verificar permisos Athena
        try:
            self.athena_client.list_work_groups()
            logger.info("✅ Permisos Athena: ListWorkGroups")
        except ClientError:
            logger.error("❌ Sin permisos Athena: ListWorkGroups")
            permisos_ok = False

        return permisos_ok

    def ejecutar_verificacion_completa(self):
        """Ejecuta verificación completa"""
        logger.info("=" * 60)
        logger.info("🔍 VERIFICACIÓN DE CONFIGURACIÓN AWS")
        logger.info("=" * 60)

        verificaciones = [
            ("Conectividad AWS", self.verificar_conectividad),
            ("Permisos básicos", self.verificar_permisos),
            ("Bucket S3", self.verificar_s3),
            ("AWS Glue", self.verificar_glue),
            ("Amazon Athena", self.verificar_athena)
        ]

        resultados = []

        for nombre, funcion in verificaciones:
            logger.info(f"\n🔄 Verificando {nombre}...")
            resultado = funcion()
            resultados.append((nombre, resultado))

            if resultado:
                logger.info(f"✅ {nombre}: OK")
            else:
                logger.error(f"❌ {nombre}: ERROR")

        # Resumen
        logger.info("\n" + "=" * 60)
        logger.info("📋 RESUMEN DE VERIFICACIÓN")
        logger.info("=" * 60)

        exitosos = sum(1 for _, resultado in resultados if resultado)
        total = len(resultados)

        for nombre, resultado in resultados:
            status = "✅" if resultado else "❌"
            logger.info(f"{status} {nombre}")

        logger.info(
            f"\n📈 Resultado: {exitosos}/{total} verificaciones exitosas")

        if exitosos == total:
            logger.info("🎉 ¡Toda la configuración está correcta!")
            return True
        else:
            logger.warning("⚠️  Algunas verificaciones fallaron")
            return False


def main():
    """Función principal"""
    import argparse

    parser = argparse.ArgumentParser(
        description='Verificar configuración AWS para Intranet Analytics'
    )
    parser.add_argument(
        '--region',
        default='us-east-1',
        help='Región AWS (default: us-east-1)'
    )

    args = parser.parse_args()

    try:
        verificador = AWSVerification(args.region)
        success = verificador.ejecutar_verificacion_completa()

        sys.exit(0 if success else 1)

    except KeyboardInterrupt:
        logger.info("\n⛔ Verificación cancelada")
        sys.exit(1)
    except Exception as e:
        logger.error(f"❌ Error inesperado: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
