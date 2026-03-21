# LicitMadrid - Monitor de Licitaciones (Frontend MVP)

![React](https://img.shields.io/badge/React-18.2.0-blue.svg)
![Vite](https://img.shields.io/badge/Vite-4-purple.svg)
![Leaflet](https://img.shields.io/badge/Leaflet-1.9.4-green.svg)

## 📌 Contexto y Objetivo
Este directorio contiene el código del **MVP del Frontend**, desarrollado para la asignatura de **Integración de Sistemas Informáticos (Sprint 2)**. 

El objetivo es proveer una interfaz gráfica profesional tipo *Dashboard* interactivo para la exploración, geolocalización y monitorización de las licitaciones de obras públicas de Madrid.

## ⚙️ Arquitectura y Stack Tecnológico
Para cumplir con el diseño propuesto y garantizar el mejor rendimiento, se ha empleado el siguiente stack:

*   **React + Vite**: Configurado específicamente con Vite v4 para asegurar la compilación ultrarrápida manteniendo la compatibilidad de módulos.
*   **Leaflet & React-Leaflet**: Las librerías principales de mapas *Open-Source* para renderizar e interactuar con el mapa local. Los marcadores muestran mediante *Popups* interactivos el presupuesto, título y ubicación exacta de la obra en curso.
*   **CSS Limpio y UI/UX**: Uso intensivo de CSS moderno para componer un diseño en tarjeta, fondo neutro para evitar la fatiga visual, y una barra de navegación que otorga el estándar corporativo.

## 🚀 Guía de Ejecución Local (Evaluación del Profesor)

Sigue estos 3 sencillos pasos para probar la interfaz del prototipo en local:

1. **Instalación de módulos**: Sitúate dentro de esta carpeta (`frontend`) y descarga los paquetes de `package.json`:
   ```bash
   npm install
   ```
2. **Arrancar el Servidor**:
   ```bash
   npm run dev
   ```
3. **Visualización**: Abre la URL `http://localhost:5173/` (o la que indique la consola) en cualquier navegador moderno.

---
*Desarrollado de forma ágil para LicitMadrid.*
