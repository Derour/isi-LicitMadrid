from sqlalchemy import create_engine, Column, String, Date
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
    
    # Campo para calcular y gestionar la expiración automática
    fecha_expiracion_dt = Column(Date, index=True)

# Crea las tablas si no existen
def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
