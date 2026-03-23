# 🏛️ LicitMadrid - Repositorio Principal (Sprint 2)

Bienvenido al repositorio oficial del MVP de **LicitMadrid**, desarrollado para la asignatura de Integración de Sistemas Informáticos (ISI). 

Este proyecto tiene como objetivo extraer, geolocalizar y mostrar en un mapa interactivo las licitaciones de obras públicas del Ayuntamiento de Madrid, permitiendo a los usuarios monitorizarlas de forma visual y recibir alertas.

---

## 🔀 Estructura del Repositorio (Ramas de Desarrollo)

Para mantener el código ordenado, evitar conflictos y aplicar metodologías ágiles, hemos dividido el desarrollo del **Sprint 2** en ramas independientes. 

⚠️ **IMPORTANTE PARA LA EVALUACIÓN:** El código fuente, los prototipos y las instrucciones de ejecución detalladas se encuentran en sus respectivas ramas. Por favor, cambia a la rama correspondiente para evaluar cada módulo:

### 1. Rama `Backend` 
Contiene la arquitectura del servidor y el motor de extracción de datos.
- **Tecnologías:** Python 3, FastAPI, BeautifulSoup4.
- **Hitos del Sprint 2:** Scraper robusto con medidas antibloqueo (User-Agent simulación) y API REST con endpoints y CORS configurados.
- 📄 *Consulta el `README.md` de esta rama para ver las instrucciones de despliegue con Uvicorn.*

### 2. Rama `Frontend`
Contiene el Mockup de la Interfaz Gráfica (GUI) y la Experiencia de Usuario (UX).
- **Tecnologías:** React 18, Vite 4, Leaflet.
- **Hitos del Sprint 2:** Dashboard interactivo, renderizado de mapa base (OpenStreetMap) y marcadores geolocalizados con *Popups* interactivos basados en datos de prueba (Mockup).
- 📄 *Consulta el `README.md` de esta rama para ver las instrucciones de arranque con Node/npm.*

---

## 👥 Equipo de Desarrollo
- **Backend & Arquitectura de Datos:** Alex Rodríguez
- **Frontend & UI/UX:** Pablo Sánchez
- **Testing & QA:** Omar Velasco

*Documentación y código entregados para la evaluación del Sprint 2.*
