import contextlib
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

from database import init_db
from scraper import ejecutar_scraper_boe, obtener_licitaciones_bd

@contextlib.asynccontextmanager
async def lifespan(app: FastAPI):
    # Inicializa la base de datos (crea las tablas si no existen)
    print("[API] Inicializando la Base de Datos SQLite...")
    init_db()
    
    # Ejecuta un scrapeo inicial
    print("[API] Ejecutando extracción inicial...")
    ejecutar_scraper_boe()
    
    # Configura el scheduler para actualizar cada 12 horas
    print("[API] Configurando el Scheduler en background (12 horas)...")
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        ejecutar_scraper_boe,
        trigger=IntervalTrigger(hours=12),
        id='scraper_boe_job',
        name='Actualiza Licitaciones del BOE',
        replace_existing=True
    )
    scheduler.start()
    
    yield
    
    # Apaga el scheduler al cerrar la API
    print("[API] Apagando Scheduler...")
    scheduler.shutdown()

app = FastAPI(
    title="LicitMadrid API", 
    description="API automática para extraer licitaciones del BOE en la Comunidad de Madrid",
    version="2.0.0",
    lifespan=lifespan
)

# Configuración de CORS para que el frontend se pueda conectar sin errores
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción se debe cambiar al dominio del frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {
        "estado": "Online",
        "mensaje": "Bienvenido al Backend de LicitMadrid v2.0.",
        "docs_url": "/docs"
    }

@app.get("/api/licitaciones")
def get_licitaciones():
    datos = obtener_licitaciones_bd()
    return {
        "total": len(datos), 
        "fuente": "BOE Contratos del Sector Público (BD SQLite)",
        "licitaciones": datos
    }
