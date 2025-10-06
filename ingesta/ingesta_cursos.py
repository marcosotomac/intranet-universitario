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


class IngestaCursos:
    def __init__(self):
        self.ms2_url = os.getenv('MS2_URL', 'http://localhost:8002')
        self.s3_bucket = os.getenv('S3_BUCKET', 'intranet-analytics-data')
        self.aws_region = os.getenv('AWS_REGION', 'us-east-1')

        # Cliente S3
        self.s3_client = boto3.client(
            's3',
            region_name=self.aws_region,
            aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
            aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY')
        )

    def obtener_cursos(self):
        """Obtiene todos los cursos desde MS2"""
        try:
            response = requests.get(f"{self.ms2_url}/cursos")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error obteniendo cursos: {e}")
            return []

    def obtener_matriculas(self):
        """Obtiene todas las matrículas desde MS2"""
        try:
            response = requests.get(f"{self.ms2_url}/matriculas")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error obteniendo matrículas: {e}")
            return []

    def obtener_secciones(self):
        """Obtiene todas las secciones desde MS2"""
        try:
            response = requests.get(f"{self.ms2_url}/secciones")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error obteniendo secciones: {e}")
            return []

    def obtener_notas(self):
        """Obtiene todas las notas desde MS2"""
        try:
            response = requests.get(f"{self.ms2_url}/notas")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error obteniendo notas: {e}")
            return []

    def procesar_datos(self, cursos, matriculas, secciones, notas):
        """Procesa y estructura los datos para analytics"""
        timestamp = datetime.now()

        # Convertir a DataFrames
        dfs = {}

        if cursos:
            df_cursos = pd.DataFrame(cursos)
            df_cursos['fecha_ingesta'] = timestamp
            df_cursos['fuente'] = 'ms2-cursos'
            dfs['cursos'] = df_cursos

        if matriculas:
            df_matriculas = pd.DataFrame(matriculas)
            df_matriculas['fecha_ingesta'] = timestamp
            df_matriculas['fuente'] = 'ms2-cursos'
            dfs['matriculas'] = df_matriculas

        if secciones:
            df_secciones = pd.DataFrame(secciones)
            df_secciones['fecha_ingesta'] = timestamp
            df_secciones['fuente'] = 'ms2-cursos'
            dfs['secciones'] = df_secciones

        if notas:
            df_notas = pd.DataFrame(notas)
            df_notas['fecha_ingesta'] = timestamp
            df_notas['fuente'] = 'ms2-cursos'
            dfs['notas'] = df_notas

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
        logger.info("Iniciando ingesta de cursos...")

        # Obtener datos
        cursos = self.obtener_cursos()
        matriculas = self.obtener_matriculas()
        secciones = self.obtener_secciones()
        notas = self.obtener_notas()

        # Procesar datos
        dfs = self.procesar_datos(cursos, matriculas, secciones, notas)
        timestamp = datetime.now()

        # Subir cada tabla a S3
        exitos = []
        for tabla, df in dfs.items():
            if not df.empty:
                exito = self.subir_a_s3(df, tabla, timestamp)
                exitos.append(exito)
                logger.info(f"Tabla {tabla}: {len(df)} registros")

        if all(exitos) and exitos:
            logger.info("Ingesta de cursos completada exitosamente")
            return True
        else:
            logger.error("Error en la ingesta de cursos")
            return False


def main():
    """Función principal para ejecución del script"""
    ingesta = IngestaCursos()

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
