import { useState, useEffect, useCallback } from 'react';
import { MapContainer, TileLayer } from 'react-leaflet';
import { fetchLicitaciones } from './services/api';
import './App.css';

function App() {
  const [licitaciones, setLicitaciones] = useState([]);
  const [total, setTotal] = useState(0);
  const [fuente, setFuente] = useState('');
  const [conectado, setConectado] = useState(false);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState(null);
  const [ultimaActualizacion, setUltimaActualizacion] = useState(null);

  const posicionCentral = [40.4168, -3.7038];

  const cargarDatos = useCallback(async () => {
    setCargando(true);
    setError(null);
    try {
      const resultado = await fetchLicitaciones();
      setLicitaciones(resultado.licitaciones);
      setTotal(resultado.total);
      setFuente(resultado.fuente);
      setConectado(resultado.conectado);
      setUltimaActualizacion(new Date());
    } catch (err) {
      setError('Error inesperado al cargar los datos.');
      console.error(err);
    } finally {
      setCargando(false);
    }
  }, []);

  useEffect(() => {
    cargarDatos();
  }, [cargarDatos]);

  // Formatea la fecha del BOE a un formato legible
  const formatearFecha = (fechaStr) => {
    if (!fechaStr || fechaStr.includes('Sin conexión')) return fechaStr;
    try {
      const fecha = new Date(fechaStr);
      return fecha.toLocaleDateString('es-ES', {
        day: '2-digit',
        month: 'short',
        year: 'numeric',
      });
    } catch {
      return fechaStr;
    }
  };

  return (
    <div className="dashboard-layout">
      {/* Barra de navegación superior */}
      <nav className="top-navbar" id="main-navbar">
        <div className="navbar-brand">
          <svg className="logo-icon" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/>
          </svg>
          <h1>LicitMadrid</h1>
        </div>
        <div className="navbar-status-area">
          <div className={`status-badge ${conectado ? 'status-online' : 'status-offline'}`} id="connection-status">
            <span className="status-dot"></span>
            <span>{conectado ? 'Backend conectado' : 'Backend offline'}</span>
          </div>
          <button className="btn-reload" onClick={cargarDatos} disabled={cargando} id="btn-reload-data">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" className={cargando ? 'spin' : ''}>
              <path d="M21 2v6h-6M3 12a9 9 0 0 1 15-6.7L21 8M3 22v-6h6M21 12a9 9 0 0 1-15 6.7L3 16"/>
            </svg>
            Actualizar
          </button>
        </div>
      </nav>

      {/* Barra de resumen / KPIs */}
      <section className="summary-bar" id="summary-bar">
        <div className="kpi-card">
          <span className="kpi-icon">📄</span>
          <div className="kpi-info">
            <span className="kpi-value">{total}</span>
            <span className="kpi-label">Licitaciones</span>
          </div>
        </div>
        <div className="kpi-card">
          <span className="kpi-icon">📡</span>
          <div className="kpi-info">
            <span className="kpi-value kpi-value-sm">{fuente || '—'}</span>
            <span className="kpi-label">Fuente de datos</span>
          </div>
        </div>
        <div className="kpi-card">
          <span className="kpi-icon">🕐</span>
          <div className="kpi-info">
            <span className="kpi-value kpi-value-sm">
              {ultimaActualizacion
                ? ultimaActualizacion.toLocaleTimeString('es-ES', { hour: '2-digit', minute: '2-digit' })
                : '—'}
            </span>
            <span className="kpi-label">Última actualización</span>
          </div>
        </div>
      </section>

      {/* Contenido principal: Lista + Mapa */}
      <main className="main-content" id="main-content">
        {/* Panel izquierdo: Licitaciones */}
        <section className="panel-licitaciones" id="panel-licitaciones">
          <div className="panel-header">
            <h2>Licitaciones Públicas</h2>
            <span className="panel-subtitle">Contratos del Sector Público — Madrid</span>
          </div>

          <div className="licitaciones-list">
            {/* Estado de carga */}
            {cargando && (
              <div className="state-message" id="loading-state">
                <div className="spinner"></div>
                <p>Conectando con el backend...</p>
              </div>
            )}

            {/* Estado de error */}
            {error && !cargando && (
              <div className="state-message state-error" id="error-state">
                <span className="state-icon">⚠️</span>
                <p>{error}</p>
                <button className="btn-retry" onClick={cargarDatos}>Reintentar</button>
              </div>
            )}

            {/* Sin resultados */}
            {!cargando && !error && licitaciones.length === 0 && (
              <div className="state-message" id="empty-state">
                <span className="state-icon">📭</span>
                <p>No se encontraron licitaciones.</p>
              </div>
            )}

            {/* Lista de licitaciones */}
            {!cargando && !error && licitaciones.map((lic, index) => (
              <article
                className="licitacion-card"
                key={lic.id || index}
                id={`licitacion-${lic.id || index}`}
                style={{ animationDelay: `${index * 0.06}s` }}
              >
                <div className="licitacion-header">
                  <span className="licitacion-id">{lic.id}</span>
                  <span className="licitacion-fecha">{formatearFecha(lic.fecha)}</span>
                </div>
                <h3 className="licitacion-titulo">{lic.titulo}</h3>
                {lic.descripcion && (
                  <p className="licitacion-desc">{lic.descripcion}</p>
                )}
                {lic.enlace && lic.enlace !== '#' && (
                  <a
                    href={lic.enlace}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="licitacion-link"
                    id={`link-${lic.id || index}`}
                  >
                    Ver en BOE →
                  </a>
                )}
              </article>
            ))}
          </div>
        </section>

        {/* Panel derecho: Mapa de Madrid */}
        <section className="panel-mapa" id="panel-mapa">
          <div className="panel-header">
            <h2>Mapa de Madrid</h2>
            <span className="panel-subtitle">Vista general del ámbito de las licitaciones</span>
          </div>
          <div className="map-wrapper-card">
            <MapContainer center={posicionCentral} zoom={12} className="leaflet-map-element">
              <TileLayer
                attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                url="https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png"
              />
            </MapContainer>
          </div>
        </section>
      </main>
    </div>
  );
}

export default App;
