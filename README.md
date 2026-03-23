# LicitMadrid - Backend Automático (Sprint 2)

Este repositorio contiene la arquitectura backend del proyecto universitario **LicitMadrid**. 
Se ha desarrollado un Scraper 100% robusto enfocado a extraer licitaciones públicas, con medidas antibloqueo y servido mediante una API REST en FastAPI lista para ser consumida por el Frontend (CORS habilitado).

## Características principales desarrolladas:
- **`scraper.py`**: Motor inteligente con simulación de cabeceras (`User-Agent`) para evitar firewalls gubernamentales (WAF). Incorpora además un sistema de **caché de emergencia (Fallback)** para garantizar demostraciones 100% funcionales incluso si el servidor bloquea las IPs de conexión de las redes de la facultad.
- **`main.py`**: Controlador de API (FastAPI) preparado con rutas, middleware de CORS (para admitir conexiones Frontend JavaScript puras) y gestión JSON.
- **`.gitignore` y Embalaje**: Configurado para excluir dependencias innecesarias virtuales (`.venv`), manteniendo el código ligero y profesional.
---
Como ejecutarlo esta explicado en el README.md de la rama Testing.

