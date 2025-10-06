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


class IngestaBiblioteca:
    def __init__(self):
        self.ms3_url = os.getenv('MS3_URL', 'http://localhost:8003')
        self.s3_bucket = os.getenv('S3_BUCKET', 'intranet-analytics-data')
        self.aws_region = os.getenv('AWS_REGION', 'us-east-1')

        # Cliente S3
        self.s3_client = boto3.client(
            's3',
            region_name=self.aws_region,
            aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
            aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY')
        )

    def obtener_libros(self):
        """Obtiene todos los libros desde MS3"""
        try:
            response = requests.get(f"{self.ms3_url}/libros")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error obteniendo libros: {e}")
            return []

    def obtener_prestamos(self):
        """Obtiene todos los préstamos desde MS3"""
        try:
            response = requests.get(f"{self.ms3_url}/prestamos")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error obteniendo préstamos: {e}")
            return []

    def obtener_deudas(self):
        """Obtiene todas las deudas desde MS3"""
        try:
            response = requests.get(f"{self.ms3_url}/deudas")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error obteniendo deudas: {e}")
            return []

    def procesar_datos(self, libros, prestamos, deudas):
        """Procesa y estructura los datos para analytics"""
        timestamp = datetime.now()

        # Convertir a DataFrames
        dfs = {}

        if libros:
            df_libros = pd.DataFrame(libros)
            # Normalizar campos MongoDB
            if '_id' in df_libros.columns:
                df_libros['id'] = df_libros['_id'].astype(str)
                df_libros.drop('_id', axis=1, inplace=True)

            df_libros['fecha_ingesta'] = timestamp
            df_libros['fuente'] = 'ms3-biblioteca'
            dfs['libros'] = df_libros

        if prestamos:
            df_prestamos = pd.DataFrame(prestamos)
            # Normalizar campos MongoDB
            if '_id' in df_prestamos.columns:
                df_prestamos['id'] = df_prestamos['_id'].astype(str)
                df_prestamos.drop('_id', axis=1, inplace=True)

            df_prestamos['fecha_ingesta'] = timestamp
            df_prestamos['fuente'] = 'ms3-biblioteca'
            dfs['prestamos'] = df_prestamos

        if deudas:
            df_deudas = pd.DataFrame(deudas)
            # Normalizar campos MongoDB
            if '_id' in df_deudas.columns:
                df_deudas['id'] = df_deudas['_id'].astype(str)
                df_deudas.drop('_id', axis=1, inplace=True)

            df_deudas['fecha_ingesta'] = timestamp
            df_deudas['fuente'] = 'ms3-biblioteca'
            dfs['deudas'] = df_deudas

        return dfs

    def subir_a_s3(self, df, tabla, fecha):
        """Sube DataFrame a S3 con particionado por fecha"""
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
            logger.error(f"Error subiendo {tabla} a S3: {e}")
            return False

    def ejecutar_ingesta(self):
        """Ejecuta el proceso completo de ingesta"""
        logger.info("Iniciando ingesta de biblioteca...")

        # Obtener datos
        libros = self.obtener_libros()
        prestamos = self.obtener_prestamos()
        deudas = self.obtener_deudas()

        # Procesar datos
        dfs = self.procesar_datos(libros, prestamos, deudas)
        timestamp = datetime.now()

        # Subir cada tabla a S3
        exitos = []
        for tabla, df in dfs.items():
            if not df.empty:
                exito = self.subir_a_s3(df, tabla, timestamp)
                exitos.append(exito)
                logger.info(f"Tabla {tabla}: {len(df)} registros")

        if all(exitos) and exitos:
            logger.info("Ingesta de biblioteca completada exitosamente")
            return True
        else:
            logger.error("Error en la ingesta de biblioteca")
            return False


def main():
    """Función principal para ejecución del script"""
    ingesta = IngestaBiblioteca()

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
