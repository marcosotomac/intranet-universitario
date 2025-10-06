import boto3
import json
import time
import logging
from datetime import datetime

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GlueCatalogSetup:
    def __init__(self, region='us-east-1'):
        self.region = region
        self.glue_client = boto3.client('glue', region_name=region)
        self.database_name = 'intranet_analytics'
        self.s3_bucket = 'intranet-analytics-data'

    def crear_database(self):
        """Crea la base de datos en AWS Glue"""
        try:
            self.glue_client.create_database(
                DatabaseInput={
                    'Name': self.database_name,
                    'Description': 'Base de datos para analytics de intranet universitario',
                    'Parameters': {
                        'classification': 'parquet',
                        'created_by': 'intranet-system',
                        'created_date': datetime.now().isoformat()
                    }
                }
            )
            logger.info(
                f"Base de datos '{self.database_name}' creada exitosamente")
            return True
        except self.glue_client.exceptions.AlreadyExistsException:
            logger.info(f"Base de datos '{self.database_name}' ya existe")
            return True
        except Exception as e:
            logger.error(f"Error creando base de datos: {e}")
            return False

    def crear_tabla_usuarios(self):
        """Crea la tabla de usuarios en Glue Catalog"""
        table_input = {
            'Name': 'usuarios',
            'Description': 'Tabla de usuarios del sistema',
            'StorageDescriptor': {
                'Columns': [
                    {'Name': 'id', 'Type': 'bigint',
                        'Comment': 'ID único del usuario'},
                    {'Name': 'nombre', 'Type': 'string',
                        'Comment': 'Nombre completo del usuario'},
                    {'Name': 'email', 'Type': 'string',
                        'Comment': 'Email del usuario'},
                    {'Name': 'telefono', 'Type': 'string',
                        'Comment': 'Teléfono del usuario'},
                    {'Name': 'rol_id', 'Type': 'bigint',
                        'Comment': 'ID del rol asignado'},
                    {'Name': 'fecha_creacion', 'Type': 'timestamp',
                        'Comment': 'Fecha de creación del usuario'},
                    {'Name': 'fecha_ingesta', 'Type': 'timestamp',
                        'Comment': 'Fecha de ingesta a S3'},
                    {'Name': 'fuente', 'Type': 'string',
                        'Comment': 'Fuente de los datos'}
                ],
                'Location': f's3://{self.s3_bucket}/data/usuarios/',
                'InputFormat': 'org.apache.hadoop.mapred.TextInputFormat',
                'OutputFormat': 'org.apache.hadoop.hive.ql.io.HiveIgnoreKeyTextOutputFormat',
                'SerdeInfo': {
                    'SerializationLibrary': 'org.apache.hadoop.hive.ql.io.parquet.serde.ParquetHiveSerDe'
                }
            },
            'PartitionKeys': [
                {'Name': 'year', 'Type': 'string'},
                {'Name': 'month', 'Type': 'string'},
                {'Name': 'day', 'Type': 'string'}
            ],
            'Parameters': {
                'classification': 'parquet',
                'typeOfData': 'file'
            }
        }

        return self._crear_tabla('usuarios', table_input)

    def crear_tabla_roles(self):
        """Crea la tabla de roles en Glue Catalog"""
        table_input = {
            'Name': 'roles',
            'Description': 'Tabla de roles del sistema',
            'StorageDescriptor': {
                'Columns': [
                    {'Name': 'id', 'Type': 'bigint',
                        'Comment': 'ID único del rol'},
                    {'Name': 'nombre', 'Type': 'string',
                        'Comment': 'Nombre del rol'},
                    {'Name': 'descripcion', 'Type': 'string',
                        'Comment': 'Descripción del rol'},
                    {'Name': 'fecha_ingesta', 'Type': 'timestamp',
                        'Comment': 'Fecha de ingesta a S3'},
                    {'Name': 'fuente', 'Type': 'string',
                        'Comment': 'Fuente de los datos'}
                ],
                'Location': f's3://{self.s3_bucket}/data/roles/',
                'InputFormat': 'org.apache.hadoop.mapred.TextInputFormat',
                'OutputFormat': 'org.apache.hadoop.hive.ql.io.HiveIgnoreKeyTextOutputFormat',
                'SerdeInfo': {
                    'SerializationLibrary': 'org.apache.hadoop.hive.ql.io.parquet.serde.ParquetHiveSerDe'
                }
            },
            'PartitionKeys': [
                {'Name': 'year', 'Type': 'string'},
                {'Name': 'month', 'Type': 'string'},
                {'Name': 'day', 'Type': 'string'}
            ],
            'Parameters': {
                'classification': 'parquet',
                'typeOfData': 'file'
            }
        }

        return self._crear_tabla('roles', table_input)

    def crear_tabla_cursos(self):
        """Crea la tabla de cursos en Glue Catalog"""
        table_input = {
            'Name': 'cursos',
            'Description': 'Tabla de cursos académicos',
            'StorageDescriptor': {
                'Columns': [
                    {'Name': 'id', 'Type': 'bigint',
                        'Comment': 'ID único del curso'},
                    {'Name': 'nombre', 'Type': 'string',
                        'Comment': 'Nombre del curso'},
                    {'Name': 'codigo', 'Type': 'string',
                        'Comment': 'Código del curso'},
                    {'Name': 'descripcion', 'Type': 'string',
                        'Comment': 'Descripción del curso'},
                    {'Name': 'creditos', 'Type': 'int',
                        'Comment': 'Número de créditos'},
                    {'Name': 'fecha_ingesta', 'Type': 'timestamp',
                        'Comment': 'Fecha de ingesta a S3'},
                    {'Name': 'fuente', 'Type': 'string',
                        'Comment': 'Fuente de los datos'}
                ],
                'Location': f's3://{self.s3_bucket}/data/cursos/',
                'InputFormat': 'org.apache.hadoop.mapred.TextInputFormat',
                'OutputFormat': 'org.apache.hadoop.hive.ql.io.HiveIgnoreKeyTextOutputFormat',
                'SerdeInfo': {
                    'SerializationLibrary': 'org.apache.hadoop.hive.ql.io.parquet.serde.ParquetHiveSerDe'
                }
            },
            'PartitionKeys': [
                {'Name': 'year', 'Type': 'string'},
                {'Name': 'month', 'Type': 'string'},
                {'Name': 'day', 'Type': 'string'}
            ],
            'Parameters': {
                'classification': 'parquet',
                'typeOfData': 'file'
            }
        }

        return self._crear_tabla('cursos', table_input)

    def crear_tabla_matriculas(self):
        """Crea la tabla de matrículas en Glue Catalog"""
        table_input = {
            'Name': 'matriculas',
            'Description': 'Tabla de matrículas de estudiantes',
            'StorageDescriptor': {
                'Columns': [
                    {'Name': 'id', 'Type': 'bigint',
                        'Comment': 'ID único de la matrícula'},
                    {'Name': 'estudiante_id', 'Type': 'bigint',
                        'Comment': 'ID del estudiante'},
                    {'Name': 'curso_id', 'Type': 'bigint',
                        'Comment': 'ID del curso'},
                    {'Name': 'seccion_id', 'Type': 'bigint',
                        'Comment': 'ID de la sección'},
                    {'Name': 'fecha_matricula', 'Type': 'timestamp',
                        'Comment': 'Fecha de matrícula'},
                    {'Name': 'estado', 'Type': 'string',
                        'Comment': 'Estado de la matrícula'},
                    {'Name': 'fecha_ingesta', 'Type': 'timestamp',
                        'Comment': 'Fecha de ingesta a S3'},
                    {'Name': 'fuente', 'Type': 'string',
                        'Comment': 'Fuente de los datos'}
                ],
                'Location': f's3://{self.s3_bucket}/data/matriculas/',
                'InputFormat': 'org.apache.hadoop.mapred.TextInputFormat',
                'OutputFormat': 'org.apache.hadoop.hive.ql.io.HiveIgnoreKeyTextOutputFormat',
                'SerdeInfo': {
                    'SerializationLibrary': 'org.apache.hadoop.hive.ql.io.parquet.serde.ParquetHiveSerDe'
                }
            },
            'PartitionKeys': [
                {'Name': 'year', 'Type': 'string'},
                {'Name': 'month', 'Type': 'string'},
                {'Name': 'day', 'Type': 'string'}
            ],
            'Parameters': {
                'classification': 'parquet',
                'typeOfData': 'file'
            }
        }

        return self._crear_tabla('matriculas', table_input)

    def crear_tabla_libros(self):
        """Crea la tabla de libros en Glue Catalog"""
        table_input = {
            'Name': 'libros',
            'Description': 'Tabla de libros de la biblioteca',
            'StorageDescriptor': {
                'Columns': [
                    {'Name': 'id', 'Type': 'string',
                        'Comment': 'ID único del libro'},
                    {'Name': 'titulo', 'Type': 'string',
                        'Comment': 'Título del libro'},
                    {'Name': 'autor', 'Type': 'string',
                        'Comment': 'Autor del libro'},
                    {'Name': 'isbn', 'Type': 'string',
                        'Comment': 'ISBN del libro'},
                    {'Name': 'anio', 'Type': 'int',
                        'Comment': 'Año de publicación'},
                    {'Name': 'editorial', 'Type': 'string', 'Comment': 'Editorial'},
                    {'Name': 'categoria', 'Type': 'string',
                        'Comment': 'Categoría del libro'},
                    {'Name': 'disponible', 'Type': 'boolean',
                        'Comment': 'Disponibilidad del libro'},
                    {'Name': 'fecha_ingesta', 'Type': 'timestamp',
                        'Comment': 'Fecha de ingesta a S3'},
                    {'Name': 'fuente', 'Type': 'string',
                        'Comment': 'Fuente de los datos'}
                ],
                'Location': f's3://{self.s3_bucket}/data/libros/',
                'InputFormat': 'org.apache.hadoop.mapred.TextInputFormat',
                'OutputFormat': 'org.apache.hadoop.hive.ql.io.HiveIgnoreKeyTextOutputFormat',
                'SerdeInfo': {
                    'SerializationLibrary': 'org.apache.hadoop.hive.ql.io.parquet.serde.ParquetHiveSerDe'
                }
            },
            'PartitionKeys': [
                {'Name': 'year', 'Type': 'string'},
                {'Name': 'month', 'Type': 'string'},
                {'Name': 'day', 'Type': 'string'}
            ],
            'Parameters': {
                'classification': 'parquet',
                'typeOfData': 'file'
            }
        }

        return self._crear_tabla('libros', table_input)

    def crear_tabla_prestamos(self):
        """Crea la tabla de préstamos en Glue Catalog"""
        table_input = {
            'Name': 'prestamos',
            'Description': 'Tabla de préstamos de biblioteca',
            'StorageDescriptor': {
                'Columns': [
                    {'Name': 'id', 'Type': 'string',
                        'Comment': 'ID único del préstamo'},
                    {'Name': 'usuario_id', 'Type': 'bigint',
                        'Comment': 'ID del usuario'},
                    {'Name': 'libro_id', 'Type': 'string',
                        'Comment': 'ID del libro'},
                    {'Name': 'fecha_prestamo', 'Type': 'timestamp',
                        'Comment': 'Fecha del préstamo'},
                    {'Name': 'fecha_devolucion', 'Type': 'timestamp',
                        'Comment': 'Fecha de devolución'},
                    {'Name': 'estado', 'Type': 'string',
                        'Comment': 'Estado del préstamo'},
                    {'Name': 'fecha_ingesta', 'Type': 'timestamp',
                        'Comment': 'Fecha de ingesta a S3'},
                    {'Name': 'fuente', 'Type': 'string',
                        'Comment': 'Fuente de los datos'}
                ],
                'Location': f's3://{self.s3_bucket}/data/prestamos/',
                'InputFormat': 'org.apache.hadoop.mapred.TextInputFormat',
                'OutputFormat': 'org.apache.hadoop.hive.ql.io.HiveIgnoreKeyTextOutputFormat',
                'SerdeInfo': {
                    'SerializationLibrary': 'org.apache.hadoop.hive.ql.io.parquet.serde.ParquetHiveSerDe'
                }
            },
            'PartitionKeys': [
                {'Name': 'year', 'Type': 'string'},
                {'Name': 'month', 'Type': 'string'},
                {'Name': 'day', 'Type': 'string'}
            ],
            'Parameters': {
                'classification': 'parquet',
                'typeOfData': 'file'
            }
        }

        return self._crear_tabla('prestamos', table_input)

    def _crear_tabla(self, nombre_tabla, table_input):
        """Método auxiliar para crear tablas"""
        try:
            self.glue_client.create_table(
                DatabaseName=self.database_name,
                TableInput=table_input
            )
            logger.info(f"Tabla '{nombre_tabla}' creada exitosamente")
            return True
        except self.glue_client.exceptions.AlreadyExistsException:
            logger.info(f"Tabla '{nombre_tabla}' ya existe")
            return True
        except Exception as e:
            logger.error(f"Error creando tabla '{nombre_tabla}': {e}")
            return False

    def configurar_todo(self):
        """Configura toda la infraestructura de Glue"""
        logger.info("Iniciando configuración de AWS Glue Catalog...")

        # Crear base de datos
        if not self.crear_database():
            return False

        # Crear todas las tablas
        tablas = [
            self.crear_tabla_usuarios,
            self.crear_tabla_roles,
            self.crear_tabla_cursos,
            self.crear_tabla_matriculas,
            self.crear_tabla_libros,
            self.crear_tabla_prestamos
        ]

        exitos = []
        for crear_tabla_func in tablas:
            exito = crear_tabla_func()
            exitos.append(exito)
            time.sleep(1)  # Pequeña pausa entre creaciones

        if all(exitos):
            logger.info("Configuración de AWS Glue completada exitosamente")
            return True
        else:
            logger.error("Error en la configuración de AWS Glue")
            return False


def main():
    """Función principal"""
    setup = GlueCatalogSetup()
    success = setup.configurar_todo()

    if success:
        print("\n✅ Configuración de AWS Glue Catalog completada")
        print(f"📊 Base de datos: {setup.database_name}")
        print(f"🗂️  Tablas creadas: usuarios, roles, cursos, matriculas, libros, prestamos")
        print(f"📍 Ubicación S3: s3://{setup.s3_bucket}/data/")
    else:
        print("❌ Error en la configuración")
        exit(1)


if __name__ == "__main__":
    main()
