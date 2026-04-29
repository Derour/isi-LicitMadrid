import contextlib
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

import os
from database import init_db, DATABASE_URL
from scraper import ejecutar_scraper_madrid, obtener_licitaciones_bd

@contextlib.asynccontextmanager
async def lifespan(app: FastAPI):
    # Eliminar la BD antigua si existe para asegurar que se crea con el nuevo esquema 'tipo'
    db_path = DATABASE_URL.replace("sqlite:///", "")
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
            print("[API] Base de datos antigua eliminada para actualizar esquema.")
        except PermissionError:
            print("[API] No se pudo eliminar la base de datos (está en uso). Continuando...")
        
    # Inicializa la base de datos (crea las tablas si no existen)
    print("[API] Inicializando la Base de Datos SQLite...")
    init_db()
    
    # Inicializa y arranca el bot de Telegram
    from telegram_bot import init_bot, start_bot, stop_bot
    bot = init_bot()
    if bot:
        await start_bot()
    
    # Ejecuta un scrapeo inicial
    print("[API] Ejecutando extracción inicial...")
    ejecutar_scraper_madrid()
    
    # Configura el scheduler para actualizar cada 12 horas
    print("[API] Configurando el Scheduler en background (12 horas)...")
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        ejecutar_scraper_madrid,
        trigger=IntervalTrigger(hours=12),
        id='scraper_madrid_job',
        name='Actualiza Licitaciones de la Comunidad de Madrid',
        replace_existing=True
    )
    scheduler.start()
    
    yield
    
    # Apaga el scheduler al cerrar la API
    print("[API] Apagando Scheduler...")
    scheduler.shutdown()
    
    if bot:
        await stop_bot()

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
        "fuente": "Portal de Contratación de la Comunidad de Madrid (BD SQLite)",
        "licitaciones": datos
    }
