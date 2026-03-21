from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from scraper import obtener_licitaciones

app = FastAPI(
    title="LicitMadrid API", 
    description="API automática para extraer licitaciones del BOE (Sprint 2)",
    version="1.0.0"
)

# Configuración de CORS para que el frontend (React/Angular/JS) del amigo se pueda conectar sin errores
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
        "mensaje": "Bienvenido al Backend de LicitMadrid.",
        "docs_url": "/docs"
    }

@app.get("/api/licitaciones")
def get_licitaciones():
    datos = obtener_licitaciones()
    return {
        "total": len(datos), 
        "fuente": "BOE Contratos del Sector Público",
        "licitaciones": datos
    }
