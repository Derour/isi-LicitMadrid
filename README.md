# LicitMadrid - Backend Automático (Sprint 2)

Este repositorio contiene la arquitectura backend del proyecto universitario **LicitMadrid**. 
Se ha desarrollado un Scraper 100% robusto enfocado a extraer licitaciones públicas, con medidas antibloqueo y servido mediante una API REST en FastAPI lista para ser consumida por el Frontend (CORS habilitado).

## Características principales desarrolladas:
- **`scraper.py`**: Motor inteligente con simulación de cabeceras (`User-Agent`) para evitar firewalls gubernamentales (WAF). Incorpora además un sistema de **caché de emergencia (Fallback)** para garantizar demostraciones 100% funcionales incluso si el servidor bloquea las IPs de conexión de las redes de la facultad.
- **`main.py`**: Controlador de API (FastAPI) preparado con rutas, middleware de CORS (para admitir conexiones Frontend JavaScript puras) y gestión JSON.
- **`.gitignore` y Embalaje**: Configurado para excluir dependencias innecesarias virtuales (`.venv`), manteniendo el código ligero y profesional.

---

## 💻 Instrucciones para ejecutar (Especial para profesores en Linux / Mac)

El código es multiplataforma y corre nativamente en distribuciones Linux sin problemas. 

### 1. Preparar el entorno
Es necesario tener instalado Python 3. Clonamos el repositorio y entramos en la carpeta del backend:
```bash
git clone https://github.com/Derour/isi-LicitMadrid.git
cd isi-LicitMadrid/LicitMadrid
```

### 2. Instalar dependencias
Instalamos los requisitos del proyecto (se recomienda el uso de un entorno virtual `python3 -m venv .venv && source .venv/bin/activate` si lo desea):
```bash
pip3 install -r requirements.txt
```

### 3. Ejecutar el servidor
Arrancamos el motor de Uvicorn/FastAPI utilizando el módulo de Python:
```bash
python3 -m uvicorn main:app --reload
```

### 4. Prueba del profesor
- Comprobación general (Health Check): `http://127.0.0.1:8000/`
- **Extracción de Datos (El Endpoint principal):** `http://127.0.0.1:8000/api/licitaciones`
   *(Aquí obtendrá el objeto JSON puro listo para el React/JS)*
- Documentación Interactiva (Swagger UI generada sola): `http://127.0.0.1:8000/docs`
