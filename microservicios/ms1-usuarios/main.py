from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, relationship
from sqlalchemy.sql import func
from pydantic import BaseModel, EmailStr
from typing import Optional, List
import os
from datetime import datetime

# Database configuration
DATABASE_URL = os.getenv(
    "DATABASE_URL", "mysql+pymysql://usuarios_user:usuarios_pass@localhost:3306/usuarios_db")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database Models


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    apellido = Column(String(100), nullable=False)
    documento = Column(String(20), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    telefono = Column(String(20))
    foto_url = Column(Text)
    facultad = Column(String(100))
    escuela = Column(String(100))
    estado = Column(Boolean, default=True)
    fecha_creacion = Column(DateTime, default=func.now())
    fecha_actualizacion = Column(
        DateTime, default=func.now(), onupdate=func.now())

    # Relationships
    usuario_roles = relationship("UsuarioRol", back_populates="usuario")


class Rol(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(50), unique=True, nullable=False)
    descripcion = Column(Text)
    estado = Column(Boolean, default=True)
    fecha_creacion = Column(DateTime, default=func.now())

    # Relationships
    usuario_roles = relationship("UsuarioRol", back_populates="rol")


class UsuarioRol(Base):
    __tablename__ = "usuario_rol"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    rol_id = Column(Integer, ForeignKey("roles.id"), nullable=False)
    fecha_asignacion = Column(DateTime, default=func.now())
    estado = Column(Boolean, default=True)

    # Relationships
    usuario = relationship("Usuario", back_populates="usuario_roles")
    rol = relationship("Rol", back_populates="usuario_roles")

# Pydantic Models


class UsuarioCreate(BaseModel):
    nombre: str
    apellido: str
    documento: str
    email: EmailStr
    telefono: Optional[str] = None
    foto_url: Optional[str] = None
    facultad: Optional[str] = None
    escuela: Optional[str] = None


class UsuarioResponse(BaseModel):
    id: int
    nombre: str
    apellido: str
    documento: str
    email: str
    telefono: Optional[str]
    foto_url: Optional[str]
    facultad: Optional[str]
    escuela: Optional[str]
    estado: bool
    fecha_creacion: datetime

    class Config:
        from_attributes = True


class RolCreate(BaseModel):
    nombre: str
    descripcion: Optional[str] = None


class RolResponse(BaseModel):
    id: int
    nombre: str
    descripcion: Optional[str]
    estado: bool
    fecha_creacion: datetime

    class Config:
        from_attributes = True


class UsuarioRolCreate(BaseModel):
    usuario_id: int
    rol_id: int


class UsuarioRolResponse(BaseModel):
    id: int
    usuario_id: int
    rol_id: int
    fecha_asignacion: datetime
    estado: bool
    usuario: UsuarioResponse
    rol: RolResponse

    class Config:
        from_attributes = True


# FastAPI app
app = FastAPI(
    title="MS1 - Usuarios & Roles API",
    description="Microservicio para gestión de usuarios y roles del sistema Intranet Universitario",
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

# Dependency to get DB session


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Create tables
Base.metadata.create_all(bind=engine)

# Health check endpoint


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "ms1-usuarios"}

# Usuario endpoints


@app.post("/usuarios", response_model=UsuarioResponse)
async def create_usuario(usuario: UsuarioCreate, db: Session = Depends(get_db)):
    # Check if email or document already exists
    existing_user = db.query(Usuario).filter(
        (Usuario.email == usuario.email) | (
            Usuario.documento == usuario.documento)
    ).first()
    if existing_user:
        raise HTTPException(
            status_code=400, detail="Email o documento ya existe")

    db_usuario = Usuario(**usuario.dict())
    db.add(db_usuario)
    db.commit()
    db.refresh(db_usuario)
    return db_usuario


@app.get("/usuarios", response_model=List[UsuarioResponse])
async def get_usuarios(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    usuarios = db.query(Usuario).filter(
        Usuario.estado == True).offset(skip).limit(limit).all()
    return usuarios


@app.get("/usuarios/{usuario_id}", response_model=UsuarioResponse)
async def get_usuario(usuario_id: int, db: Session = Depends(get_db)):
    usuario = db.query(Usuario).filter(
        Usuario.id == usuario_id, Usuario.estado == True).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return usuario


@app.get("/usuarios/email/{email}", response_model=UsuarioResponse)
async def get_usuario_by_email(email: str, db: Session = Depends(get_db)):
    usuario = db.query(Usuario).filter(
        Usuario.email == email, Usuario.estado == True).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return usuario


@app.get("/usuarios/documento/{documento}", response_model=UsuarioResponse)
async def get_usuario_by_documento(documento: str, db: Session = Depends(get_db)):
    usuario = db.query(Usuario).filter(Usuario.documento ==
                                       documento, Usuario.estado == True).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return usuario


@app.put("/usuarios/{usuario_id}", response_model=UsuarioResponse)
async def update_usuario(usuario_id: int, usuario_update: UsuarioCreate, db: Session = Depends(get_db)):
    usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    for key, value in usuario_update.dict(exclude_unset=True).items():
        setattr(usuario, key, value)

    db.commit()
    db.refresh(usuario)
    return usuario


@app.delete("/usuarios/{usuario_id}")
async def delete_usuario(usuario_id: int, db: Session = Depends(get_db)):
    usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    usuario.estado = False
    db.commit()
    return {"message": "Usuario eliminado exitosamente"}

# Rol endpoints


@app.post("/roles", response_model=RolResponse)
async def create_rol(rol: RolCreate, db: Session = Depends(get_db)):
    existing_rol = db.query(Rol).filter(Rol.nombre == rol.nombre).first()
    if existing_rol:
        raise HTTPException(status_code=400, detail="Rol ya existe")

    db_rol = Rol(**rol.dict())
    db.add(db_rol)
    db.commit()
    db.refresh(db_rol)
    return db_rol


@app.get("/roles", response_model=List[RolResponse])
async def get_roles(db: Session = Depends(get_db)):
    roles = db.query(Rol).filter(Rol.estado == True).all()
    return roles


@app.get("/roles/{rol_id}", response_model=RolResponse)
async def get_rol(rol_id: int, db: Session = Depends(get_db)):
    rol = db.query(Rol).filter(Rol.id == rol_id, Rol.estado == True).first()
    if not rol:
        raise HTTPException(status_code=404, detail="Rol no encontrado")
    return rol

# Usuario-Rol endpoints


@app.post("/usuario-rol", response_model=UsuarioRolResponse)
async def assign_rol_to_usuario(usuario_rol: UsuarioRolCreate, db: Session = Depends(get_db)):
    # Check if usuario and rol exist
    usuario = db.query(Usuario).filter(
        Usuario.id == usuario_rol.usuario_id).first()
    rol = db.query(Rol).filter(Rol.id == usuario_rol.rol_id).first()

    if not usuario or not rol:
        raise HTTPException(
            status_code=404, detail="Usuario o rol no encontrado")

    # Check if assignment already exists
    existing_assignment = db.query(UsuarioRol).filter(
        UsuarioRol.usuario_id == usuario_rol.usuario_id,
        UsuarioRol.rol_id == usuario_rol.rol_id,
        UsuarioRol.estado == True
    ).first()

    if existing_assignment:
        raise HTTPException(
            status_code=400, detail="Rol ya asignado al usuario")

    db_usuario_rol = UsuarioRol(**usuario_rol.dict())
    db.add(db_usuario_rol)
    db.commit()
    db.refresh(db_usuario_rol)
    return db_usuario_rol


@app.get("/usuarios/{usuario_id}/roles", response_model=List[RolResponse])
async def get_usuario_roles(usuario_id: int, db: Session = Depends(get_db)):
    usuario_roles = db.query(UsuarioRol).filter(
        UsuarioRol.usuario_id == usuario_id,
        UsuarioRol.estado == True
    ).all()
    return [ur.rol for ur in usuario_roles]


@app.get("/roles/{rol_id}/usuarios", response_model=List[UsuarioResponse])
async def get_rol_usuarios(rol_id: int, db: Session = Depends(get_db)):
    usuario_roles = db.query(UsuarioRol).filter(
        UsuarioRol.rol_id == rol_id,
        UsuarioRol.estado == True
    ).all()
    return [ur.usuario for ur in usuario_roles]

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8001))
    uvicorn.run(app, host="0.0.0.0", port=port)
