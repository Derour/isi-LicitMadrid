from sqlalchemy import create_engine, Column, String, Date, Float
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import date, timedelta
import os

# Determinar la ruta de la base de datos (en el directorio actual del backend)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'licitaciones.db')}"

# Configurar SQLAlchemy
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Licitacion(Base):
    __tablename__ = "licitaciones"

    id = Column(String, primary_key=True, index=True)
    titulo = Column(String, index=True)
    enlace = Column(String)
    fecha_publicacion = Column(String)  # Guardamos la fecha que da el BOE como string original
    descripcion = Column(String)
    tipo = Column(String, index=True)  # Nuevo campo para filtrar por tipo
    organo = Column(String, index=True, nullable=True) # Sede Oficial / Órgano de Contratación
    fecha_fin_oferta = Column(String) # Fecha fin de presentación de oferta
    
    # Campo Premium
    presupuesto = Column(Float, nullable=True)
    distancia_km = Column(Float, nullable=True)
    competencia_estimada = Column(String, nullable=True)
    
    # Campo para calcular y gestionar la expiración automática
    fecha_expiracion_dt = Column(Date, index=True)

class TelegramUser(Base):
    __tablename__ = "telegram_users"
    
    chat_id = Column(String, primary_key=True, index=True)
    state = Column(String, default="START")  # Para manejar el estado de la conversación si es necesario
    username = Column(String, nullable=True)
    
    # Campos de Perfil B2B
    empresa_sector = Column(String, nullable=True)
    empresa_tamano = Column(String, nullable=True)
    ubicacion_ref = Column(String, nullable=True) # "Lat,Lon" o "Calle, Ciudad"

class Favorito(Base):
    __tablename__ = "favoritos"
    
    id = Column(String, primary_key=True, index=True) # UUID
    chat_id = Column(String, index=True) # FK a TelegramUser
    licitacion_id = Column(String, index=True) # FK a Licitacion

class Suscripcion(Base):
    __tablename__ = "suscripciones"
    
    id = Column(String, primary_key=True, index=True) # UUID
    chat_id = Column(String, index=True) # FK a TelegramUser
    tipo = Column(String, nullable=True)
    organo = Column(String, nullable=True)

# Crea las tablas si no existen
def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
