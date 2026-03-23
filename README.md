# 📦 Proyecto - Sprint 2

## 🧩 Arquitectura

En este sprint, la aplicación está dividida en dos partes independientes:

- 🔹 **Frontend**
- 🔹 **Backend**

Debido a esta separación, el testing se ha realizado de forma aislada en cada componente.

---

## 🎨 Frontend

El frontend ejecuta un prototipo funcional que incluye:

- 🌍 Integración con la API de OpenStreetView
- 🖥️ Una primera versión preliminar de la interfaz de la aplicación

Esto permite visualizar una aproximación inicial del comportamiento y la experiencia de usuario. 
Presentando comportamiento correcto al ejecutar manualmente.

## 🚀 Guía de Ejecución Local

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

## ⚙️ Backend

El backend, por su parte, se encuentra en una fase funcional básica:

- 📡 Muestra en terminal el estado de cada módulo durante la ejecución
- 📁 Tiene acceso a directorios locales para la visualización de datos
---

## 💻 Instrucciones para ejecutar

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

## 🚧 Estado actual

- ❌ La API aún no está operativa para la recogida de datos en tiempo real
- 📊 Actualmente se trabaja con 5 ejemplos almacenados en local

---

## 🧪 Testing

- ✔️ Testing realizado de forma independiente en frontend y backend
- 🔍 Validación centrada en el comportamiento básico de cada módulo y ejecución.

---

## 🚀 Próximos pasos

- 🔗 Integración completa entre frontend y backend
- 🌐 Activación de la API para consumo de datos reales

---

✨ *Este sprint sienta las bases para la integración futura del sistema completo.*
