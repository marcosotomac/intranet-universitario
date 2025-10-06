import requests
import boto3
import pandas as pd
import json
from datetime import datetime
import os
import time
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class IngestaUsuarios:
    def __init__(self):
        self.ms1_url = os.getenv('MS1_URL', 'http://localhost:8001')
        self.s3_bucket = os.getenv('S3_BUCKET', 'intranet-analytics-data')
        self.aws_region = os.getenv('AWS_REGION', 'us-east-1')

        # Cliente S3
        self.s3_client = boto3.client(
            's3',
            region_name=self.aws_region,
            aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
            aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY')
        )

    def obtener_usuarios(self):
        """Obtiene todos los usuarios desde MS1"""
        try:
            response = requests.get(f"{self.ms1_url}/usuarios")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error obteniendo usuarios: {e}")
            return []

    def obtener_roles(self):
        """Obtiene todos los roles desde MS1"""
        try:
            response = requests.get(f"{self.ms1_url}/roles")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error obteniendo roles: {e}")
            return []

    def procesar_datos(self, usuarios, roles):
        """Procesa y estructura los datos para analytics"""
        # Convertir usuarios a DataFrame
        df_usuarios = pd.DataFrame(usuarios)
        df_roles = pd.DataFrame(roles)

        # Agregar metadatos de ingesta
        timestamp = datetime.now()
        df_usuarios['fecha_ingesta'] = timestamp
        df_usuarios['fuente'] = 'ms1-usuarios'

        df_roles['fecha_ingesta'] = timestamp
        df_roles['fuente'] = 'ms1-usuarios'

        return df_usuarios, df_roles

    def subir_a_s3(self, df, tabla, fecha):
        """Sube DataFrame a S3 con particionado por fecha"""
        fecha_str = fecha.strftime('%Y/%m/%d')
        timestamp_str = fecha.strftime('%Y%m%d_%H%M%S')

        # Estructura: bucket/tabla/year=2024/month=10/day=06/archivo.parquet
        s3_key = f"data/{tabla}/year={fecha.year}/month={fecha.month:02d}/day={fecha.day:02d}/{tabla}_{timestamp_str}.parquet"

        try:
            # Convertir a Parquet en memoria
            parquet_buffer = df.to_parquet(index=False)

            # Subir a S3
            self.s3_client.put_object(
                Bucket=self.s3_bucket,
                Key=s3_key,
                Body=parquet_buffer,
                ContentType='application/octet-stream'
            )

            logger.info(
                f"Datos subidos exitosamente a s3://{self.s3_bucket}/{s3_key}")
            return True

        except Exception as e:
            logger.error(f"Error subiendo a S3: {e}")
            return False

    def ejecutar_ingesta(self):
        """Ejecuta el proceso completo de ingesta"""
        logger.info("Iniciando ingesta de usuarios...")

        # Obtener datos
        usuarios = self.obtener_usuarios()
        roles = self.obtener_roles()

        if not usuarios or not roles:
            logger.warning("No se pudieron obtener datos de usuarios o roles")
            return False

        # Procesar datos
        df_usuarios, df_roles = self.procesar_datos(usuarios, roles)
        timestamp = datetime.now()

        # Subir a S3
        exito_usuarios = self.subir_a_s3(df_usuarios, 'usuarios', timestamp)
        exito_roles = self.subir_a_s3(df_roles, 'roles', timestamp)

        if exito_usuarios and exito_roles:
            logger.info(
                f"Ingesta completada: {len(usuarios)} usuarios, {len(roles)} roles")
            return True
        else:
            logger.error("Error en la ingesta")
            return False


def main():
    """Función principal para ejecución del script"""
    ingesta = IngestaUsuarios()

    # Modo de ejecución
    modo = os.getenv('MODO_EJECUCION', 'unica')  # 'unica' o 'periodica'
    # Por defecto cada hora
    intervalo = int(os.getenv('INTERVALO_MINUTOS', '60'))

    if modo == 'periodica':
        logger.info(f"Iniciando ingesta periódica cada {intervalo} minutos")
        while True:
            ingesta.ejecutar_ingesta()
            logger.info(
                f"Esperando {intervalo} minutos para la próxima ejecución...")
            time.sleep(intervalo * 60)
    else:
        logger.info("Ejecutando ingesta única")
        ingesta.ejecutar_ingesta()


if __name__ == "__main__":
    main()
