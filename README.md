# 🏛️ LicitMadrid - Gestión Inteligente de Licitaciones

LicitMadrid es una plataforma B2B avanzada diseñada para la monitorización, análisis y gestión de licitaciones públicas de la Comunidad de Madrid. El sistema integra Inteligencia Artificial para facilitar la toma de decisiones empresariales.

## 🚀 Características Principales

- **🔍 Scraper en Tiempo Real**: Extracción automática de licitaciones desde el Portal de Contratación de Madrid con medidas anti-bloqueo.
- **🤖 Inteligencia Artificial (Gemini 2.5 Flash)**:
    - **Resumen IA**: Generación de puntos clave, enfoques y riesgos de cada pliego.
    - **Análisis de Viabilidad**: Evaluación personalizada (Match Score) basada en el perfil de la empresa del usuario.
- **📱 Bot de Telegram B2B**: Interfaz completa para buscar licitaciones, gestionar favoritos y configurar perfiles de empresa directamente desde el móvil.
- **🗺️ Mapa Interactivo**: Visualización geográfica de las licitaciones (Frontend React).
- **🐳 Dockerizado**: Despliegue inmediato mediante contenedores para facilitar la portabilidad.

## 🛠️ Stack Tecnológico

- **Backend**: FastAPI (Python 3.12), SQLAlchemy, SQLite.
- **Frontend**: React + Vite, Leaflet (Mapas).
- **IA**: Google Generative AI (Gemini API).
- **DevOps**: Docker, Docker Compose, Makefile.
- **Tests**: Pytest + HTTPX.

---

## 🚦 Ejecución Rápida (Recomendado)

El proyecto está totalmente automatizado mediante un `Makefile`. Solo necesitas tener **Docker** y **Docker Compose** instalados.

### 1. Configuración de Variables de Entorno
Crea un archivo `.env` en la carpeta `backend/` con el siguiente contenido:
```env
TELEGRAM_BOT_TOKEN="tu_token_de_telegram"
# La API Key de Google Gemini ya está integrada en el código para evaluación
```

### 2. Arrancar el Proyecto
Desde la raíz del proyecto, ejecuta:
```bash
make start
```
*Esto levantará el Backend (puerto 8000) y el Frontend (puerto 5173) automáticamente.*

### 3. Comandos Útiles del Makefile
- `make start`: Construye y levanta los contenedores en segundo plano.
- `make stop`: Detiene y elimina los contenedores.
- `make test`: Ejecuta la suite de pruebas automáticas en el contenedor del backend.
- `make logs`: Visualiza los logs en tiempo real.
- `make restart`: Reinicia todo el sistema.

---

## 🧪 Pruebas Automatizadas

Hemos implementado una suite de tests robusta para garantizar la integridad del sistema:
- **API Tests**: Verificación de endpoints y respuestas JSON.
- **Database Tests**: Integridad de modelos y sesiones de SQLAlchemy.
- **Bot & AI Tests**: Verificación de carga de módulos y configuración de Gemini.

Para ejecutarlos:
```bash
make test
```

---

## 👥 Equipo de Desarrollo - Sprint 2
- **Pablo Sánchez Iglesias**: Frontend, UI/UX e Integración de IA.
- **Alex Rodríguez**: Backend y Arquitectura de Datos.
- **Omar Velasco**: Testing y QA.

---
*Este proyecto ha sido desarrollado como parte de la asignatura de Integración de Sistemas Informáticos (ISI).*
