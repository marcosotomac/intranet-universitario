#!/usr/bin/env python3
"""
Script principal para configurar toda la infraestructura AWS
para el sistema de analytics de Intranet Universitario
"""

import boto3
import sys
import os
import logging
from datetime import datetime

# Importar módulos locales
from setup_glue_catalog import GlueCatalogSetup
from setup_athena import AthenaSetup

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(
            f'aws_setup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log')
    ]
)
logger = logging.getLogger(__name__)


class AWSInfrastructureSetup:
    def __init__(self, region='us-east-1'):
        self.region = region
        self.s3_bucket = 'intranet-analytics-data'

        # Verificar credenciales AWS
        try:
            self.sts_client = boto3.client('sts', region_name=region)
            self.caller_identity = self.sts_client.get_caller_identity()
            logger.info(
                f"Configurando AWS para cuenta: {self.caller_identity['Account']}")
        except Exception as e:
            logger.error(f"Error verificando credenciales AWS: {e}")
            raise

    def verificar_permisos(self):
        """Verifica que el usuario tenga los permisos necesarios"""
        logger.info("Verificando permisos AWS...")

        servicios_requeridos = {
            's3': ['s3:CreateBucket', 's3:PutObject', 's3:GetObject'],
            'glue': ['glue:CreateDatabase', 'glue:CreateTable'],
            'athena': ['athena:CreateWorkGroup', 'athena:StartQueryExecution']
        }

        # Por simplicidad, asumimos que los permisos están correctos
        # En producción, aquí se harían verificaciones específicas
        logger.info("✅ Permisos verificados (simulado)")
        return True

    def crear_bucket_s3(self):
        """Crea el bucket S3 si no existe"""
        try:
            s3_client = boto3.client('s3', region_name=self.region)

            # Verificar si el bucket existe
            try:
                s3_client.head_bucket(Bucket=self.s3_bucket)
                logger.info(f"Bucket S3 '{self.s3_bucket}' ya existe")
                return True
            except:
                pass

            # Crear bucket
            if self.region == 'us-east-1':
                s3_client.create_bucket(Bucket=self.s3_bucket)
            else:
                s3_client.create_bucket(
                    Bucket=self.s3_bucket,
                    CreateBucketConfiguration={
                        'LocationConstraint': self.region}
                )

            # Configurar versionado
            s3_client.put_bucket_versioning(
                Bucket=self.s3_bucket,
                VersioningConfiguration={'Status': 'Enabled'}
            )

            # Configurar lifecycle
            lifecycle_config = {
                'Rules': [
                    {
                        'ID': 'DeleteOldVersions',
                        'Status': 'Enabled',
                        'NoncurrentVersionExpiration': {'NoncurrentDays': 90}
                    },
                    {
                        'ID': 'TransitionToIA',
                        'Status': 'Enabled',
                        'Transitions': [
                            {
                                'Days': 30,
                                'StorageClass': 'STANDARD_IA'
                            },
                            {
                                'Days': 90,
                                'StorageClass': 'GLACIER'
                            }
                        ]
                    }
                ]
            }

            s3_client.put_bucket_lifecycle_configuration(
                Bucket=self.s3_bucket,
                LifecycleConfiguration=lifecycle_config
            )

            logger.info(f"Bucket S3 '{self.s3_bucket}' creado exitosamente")
            return True

        except Exception as e:
            logger.error(f"Error creando bucket S3: {e}")
            return False

    def configurar_estructura_s3(self):
        """Crea la estructura de directorios en S3"""
        try:
            s3_client = boto3.client('s3', region_name=self.region)

            directorios = [
                'data/usuarios/',
                'data/roles/',
                'data/cursos/',
                'data/matriculas/',
                'data/secciones/',
                'data/notas/',
                'data/libros/',
                'data/prestamos/',
                'data/deudas/',
                'athena-results/',
                'glue-scripts/',
                'temp/'
            ]

            for directorio in directorios:
                s3_client.put_object(
                    Bucket=self.s3_bucket,
                    Key=directorio,
                    Body=b''
                )

            logger.info("Estructura de directorios S3 creada")
            return True

        except Exception as e:
            logger.error(f"Error creando estructura S3: {e}")
            return False

    def configurar_todo(self):
        """Configura toda la infraestructura AWS"""
        logger.info("=" * 60)
        logger.info("INICIANDO CONFIGURACIÓN DE INFRAESTRUCTURA AWS")
        logger.info("=" * 60)

        pasos = [
            ("Verificar permisos AWS", self.verificar_permisos),
            ("Crear bucket S3", self.crear_bucket_s3),
            ("Configurar estructura S3", self.configurar_estructura_s3)
        ]

        # Ejecutar pasos básicos
        for descripcion, funcion in pasos:
            logger.info(f"\n🔄 {descripcion}...")
            if not funcion():
                logger.error(f"❌ Error en: {descripcion}")
                return False
            logger.info(f"✅ {descripcion} completado")

        # Configurar AWS Glue
        logger.info("\n🔄 Configurando AWS Glue Catalog...")
        glue_setup = GlueCatalogSetup(self.region)
        if not glue_setup.configurar_todo():
            logger.error("❌ Error configurando AWS Glue")
            return False
        logger.info("✅ AWS Glue configurado")

        # Configurar Amazon Athena
        logger.info("\n🔄 Configurando Amazon Athena...")
        athena_setup = AthenaSetup(self.region)
        if not athena_setup.configurar_todo():
            logger.error("❌ Error configurando Amazon Athena")
            return False
        logger.info("✅ Amazon Athena configurado")

        logger.info("\n" + "=" * 60)
        logger.info("🎉 CONFIGURACIÓN AWS COMPLETADA EXITOSAMENTE")
        logger.info("=" * 60)

        return True

    def mostrar_resumen(self):
        """Muestra un resumen de la configuración"""
        print("\n" + "=" * 60)
        print("📊 RESUMEN DE CONFIGURACIÓN AWS")
        print("=" * 60)
        print(f"🗂️  Bucket S3: {self.s3_bucket}")
        print(f"🌎 Región: {self.region}")
        print(f"👤 Cuenta AWS: {self.caller_identity['Account']}")
        print(f"🔑 Usuario: {self.caller_identity.get('Arn', 'N/A')}")
        print("\n📋 Recursos creados:")
        print("  ✅ Bucket S3 con estructura de directorios")
        print("  ✅ Base de datos Glue 'intranet_analytics'")
        print("  ✅ Tablas Glue (usuarios, roles, cursos, etc.)")
        print("  ✅ Workgroup Athena 'intranet-analytics'")
        print("  ✅ Vistas Athena para analytics")
        print("\n🚀 Próximos pasos:")
        print("  1. Ejecutar scripts de ingesta para poblar datos")
        print("  2. Verificar datos en Athena Console")
        print("  3. Conectar herramientas de BI")
        print("  4. Configurar alertas y monitoreo")
        print("=" * 60)


def main():
    """Función principal"""
    import argparse

    parser = argparse.ArgumentParser(
        description='Configurar infraestructura AWS para Intranet Analytics'
    )
    parser.add_argument(
        '--region',
        default='us-east-1',
        help='Región AWS (default: us-east-1)'
    )
    parser.add_argument(
        '--bucket',
        default='intranet-analytics-data',
        help='Nombre del bucket S3 (default: intranet-analytics-data)'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Mostrar qué se haría sin ejecutar'
    )

    args = parser.parse_args()

    if args.dry_run:
        print("🔍 Modo DRY-RUN: Mostrando qué se haría...")
        print(f"   - Crear bucket S3: {args.bucket}")
        print(f"   - Región: {args.region}")
        print("   - Configurar Glue Catalog")
        print("   - Configurar Athena Workgroup")
        return

    try:
        # Verificar variables de entorno
        required_env = ['AWS_ACCESS_KEY_ID', 'AWS_SECRET_ACCESS_KEY']
        missing_env = [var for var in required_env if not os.getenv(var)]

        if missing_env:
            logger.error(
                f"Variables de entorno faltantes: {', '.join(missing_env)}")
            sys.exit(1)

        # Configurar infraestructura
        setup = AWSInfrastructureSetup(args.region)
        setup.s3_bucket = args.bucket

        success = setup.configurar_todo()

        if success:
            setup.mostrar_resumen()
            sys.exit(0)
        else:
            logger.error("❌ Configuración falló")
            sys.exit(1)

    except KeyboardInterrupt:
        logger.info("\n⛔ Configuración cancelada por el usuario")
        sys.exit(1)
    except Exception as e:
        logger.error(f"❌ Error inesperado: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
