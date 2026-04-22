/**
 * api.js — Capa de servicios para comunicarse con el Backend de Alex (FastAPI)
 * 
 * Centraliza todas las peticiones HTTP al backend.
 * Si el backend no está disponible, devuelve datos de fallback para desarrollo.
 */

const API_BASE_URL = '/api';

// Datos de fallback para cuando el backend no está disponible (desarrollo offline)
const FALLBACK_LICITACIONES = [
  {
    id: 'FALLBACK-001',
    titulo: 'Servicio de limpieza de los edificios municipales de Madrid',
    enlace: '#',
    fecha: 'Sin conexión al backend',
    descripcion: 'Dato de ejemplo (el backend no está disponible). Arranca el servidor FastAPI para ver datos reales.'
  },
  {
    id: 'FALLBACK-002',
    titulo: 'Suministro de material informático para el Ayuntamiento',
    enlace: '#',
    fecha: 'Sin conexión al backend',
    descripcion: 'Dato de ejemplo (el backend no está disponible).'
  },
  {
    id: 'FALLBACK-003',
    titulo: 'Obras de asfaltado en el Distrito Centro',
    enlace: '#',
    fecha: 'Sin conexión al backend',
    descripcion: 'Dato de ejemplo (el backend no está disponible).'
  }
];

/**
 * Obtiene las licitaciones del backend de Alex.
 * 
 * @returns {Promise<{licitaciones: Array, total: number, fuente: string, conectado: boolean}>}
 */
export async function fetchLicitaciones() {
  try {
    const response = await fetch(`${API_BASE_URL}/licitaciones`);

    if (!response.ok) {
      throw new Error(`Error HTTP: ${response.status}`);
    }

    const data = await response.json();

    return {
      licitaciones: data.licitaciones || [],
      total: data.total || 0,
      fuente: data.fuente || 'Desconocida',
      conectado: true
    };
  } catch (error) {
    console.warn('⚠️ No se pudo conectar al backend:', error.message);
    console.info('ℹ️ Usando datos de fallback. Arranca el backend con: python -m uvicorn main:app --reload');

    return {
      licitaciones: FALLBACK_LICITACIONES,
      total: FALLBACK_LICITACIONES.length,
      fuente: 'Datos locales (backend no disponible)',
      conectado: false
    };
  }
}

/**
 * Comprueba si el backend está online.
 * 
 * @returns {Promise<{online: boolean, mensaje: string}>}
 */
export async function checkBackendHealth() {
  try {
    const response = await fetch(`${API_BASE_URL.replace('/api', '')}/`);
    
    if (!response.ok) throw new Error('Backend no responde');
    
    const data = await response.json();
    return { online: true, mensaje: data.mensaje || 'Backend online' };
  } catch {
    return { online: false, mensaje: 'Backend no disponible' };
  }
}
