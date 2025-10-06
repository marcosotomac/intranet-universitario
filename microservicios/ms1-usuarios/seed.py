from main import Usuario, Rol, UsuarioRol, Base
import os
import sys
from faker import Faker
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import logging

# Add the parent directory to the path to import main
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database configuration
DATABASE_URL = os.getenv(
    "DATABASE_URL", "mysql+pymysql://usuarios_user:usuarios_pass@localhost:3306/usuarios_db")


def seed_database():
    """Seed database with fake data"""
    fake = Faker('es_ES')  # Spanish locale for realistic data

    engine = create_engine(DATABASE_URL)
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    db = SessionLocal()

    try:
        # Check if data already exists
        if db.query(Usuario).count() > 0:
            logger.info("Database already has data. Skipping seed.")
            return

        logger.info("Starting database seeding...")

        # Create roles first
        roles_data = [
            {"nombre": "admin", "descripcion": "Administrador del sistema"},
            {"nombre": "docente", "descripcion": "Docente universitario"},
            {"nombre": "estudiante", "descripcion": "Estudiante universitario"},
            {"nombre": "administrativo", "descripcion": "Personal administrativo"}
        ]

        roles = []
        for rol_data in roles_data:
            rol = Rol(**rol_data)
            db.add(rol)
            roles.append(rol)

        db.commit()
        logger.info(f"Created {len(roles)} roles")

        # Facultades y escuelas típicas de universidades peruanas
        facultades = [
            "Ingeniería", "Medicina", "Derecho", "Educación",
            "Ciencias Económicas", "Ciencias Sociales", "Arquitectura",
            "Psicología", "Administración", "Comunicaciones"
        ]

        escuelas = {
            "Ingeniería": ["Ingeniería de Sistemas", "Ingeniería Civil", "Ingeniería Industrial", "Ingeniería Electrónica"],
            "Medicina": ["Medicina Humana", "Enfermería", "Obstetricia", "Odontología"],
            "Derecho": ["Derecho"],
            "Educación": ["Educación Inicial", "Educación Primaria", "Educación Secundaria"],
            "Ciencias Económicas": ["Economía", "Contabilidad"],
            "Ciencias Sociales": ["Sociología", "Antropología", "Trabajo Social"],
            "Arquitectura": ["Arquitectura", "Urbanismo"],
            "Psicología": ["Psicología"],
            "Administración": ["Administración de Empresas", "Marketing"],
            "Comunicaciones": ["Ciencias de la Comunicación", "Periodismo"]
        }

        # Create users in batches for better performance
        batch_size = 1000
        total_users = 20000

        users_created = 0
        for batch_start in range(0, total_users, batch_size):
            batch_users = []

            for i in range(batch_start, min(batch_start + batch_size, total_users)):
                facultad = fake.random_element(facultades)
                escuela = fake.random_element(escuelas[facultad])

                usuario = Usuario(
                    nombre=fake.first_name(),
                    apellido=fake.last_name(),
                    documento=fake.unique.random_number(
                        digits=8, fix_len=True),
                    email=f"user{i}@universidad.edu.pe",
                    telefono=fake.phone_number()[:15],
                    foto_url=f"https://randomuser.me/api/portraits/{'men' if fake.boolean() else 'women'}/{fake.random_int(1, 99)}.jpg",
                    facultad=facultad,
                    escuela=escuela,
                    estado=True
                )
                batch_users.append(usuario)

            db.add_all(batch_users)
            db.commit()
            users_created += len(batch_users)
            logger.info(f"Created {users_created}/{total_users} users")

        # Assign roles to users
        logger.info("Assigning roles to users...")
        usuarios = db.query(Usuario).all()

        # Assign roles: 80% students, 15% teachers, 4% admin staff, 1% admins
        role_distribution = [
            (roles[2], 0.80),  # estudiante
            (roles[1], 0.15),  # docente
            (roles[3], 0.04),  # administrativo
            (roles[0], 0.01),  # admin
        ]

        usuario_roles = []
        for usuario in usuarios:
            # Determine role based on distribution
            rand = fake.random.random()
            cumulative = 0
            selected_role = roles[2]  # default to student

            for role, percentage in role_distribution:
                cumulative += percentage
                if rand <= cumulative:
                    selected_role = role
                    break

            usuario_rol = UsuarioRol(
                usuario_id=usuario.id,
                rol_id=selected_role.id,
                estado=True
            )
            usuario_roles.append(usuario_rol)

        # Insert role assignments in batches
        for i in range(0, len(usuario_roles), batch_size):
            batch_roles = usuario_roles[i:i + batch_size]
            db.add_all(batch_roles)
            db.commit()
            logger.info(
                f"Assigned roles to {min(i + batch_size, len(usuario_roles))}/{len(usuario_roles)} users")

        logger.info("Database seeding completed successfully!")
        logger.info(f"Total users created: {db.query(Usuario).count()}")
        logger.info(f"Total roles created: {db.query(Rol).count()}")
        logger.info(f"Total role assignments: {db.query(UsuarioRol).count()}")

    except Exception as e:
        logger.error(f"Error seeding database: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
