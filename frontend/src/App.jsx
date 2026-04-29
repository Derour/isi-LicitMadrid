import { useState, useEffect, useCallback, useRef } from 'react';
import { MapContainer, TileLayer, Marker, Tooltip } from 'react-leaflet';
import L from 'leaflet';
import { fetchLicitaciones } from './services/api';

// Fix for default Leaflet marker icons not appearing in Vite
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});
import './App.css';

function App() {
  const [licitaciones, setLicitaciones] = useState([]);
  const [total, setTotal] = useState(0);
  const [fuente, setFuente] = useState('');
  const [conectado, setConectado] = useState(false);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState(null);
  const [ultimaActualizacion, setUltimaActualizacion] = useState(null);
  const [filtroTipo, setFiltroTipo] = useState('Todos');
  const [busqueda, setBusqueda] = useState('');
  const [fechaDesde, setFechaDesde] = useState('');
  const [fechaHasta, setFechaHasta] = useState('');
  const [licitacionSeleccionada, setLicitacionSeleccionada] = useState(null);
  const listRef = useRef(null);

  const posicionCentral = [40.4168, -3.7038];

  const [isDarkMode, setIsDarkMode] = useState(false);

  useEffect(() => {
    if (isDarkMode) {
      document.body.classList.add('dark-mode');
    } else {
      document.body.classList.remove('dark-mode');
    }
  }, [isDarkMode]);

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

  // Obtener los tipos únicos de licitaciones
  const tiposUnicos = ['Todos', ...new Set(licitaciones.map(l => l.tipo || 'Sin tipo').filter(Boolean))];

  // Función para quitar tildes y normalizar
  const normalizarTexto = (texto) => {
    return texto.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  };

  // Filtrar licitaciones según el tipo, la búsqueda y las fechas
  const licitacionesFiltradas = licitaciones.filter(lic => {
    // Filtro por tipo
    const coincideTipo = filtroTipo === 'Todos' || (lic.tipo || 'Sin tipo') === filtroTipo;
    
    // Filtro por búsqueda sin tildes
    const termino = normalizarTexto(busqueda.trim());
    const textoBusquedaRaw = ((lic.id || '') + ' ' + (lic.titulo || '') + ' ' + (lic.organo || ''));
    const textoBusqueda = normalizarTexto(textoBusquedaRaw);
    const coincideBusqueda = termino === '' || textoBusqueda.includes(termino);

    // Filtro por rango de fechas
    let coincideFecha = true;
    if (fechaDesde || fechaHasta) {
      const fechaPubStr = lic.fecha && lic.fecha.length >= 10 ? lic.fecha.substring(0, 10) : '';
      const fechaFinStr = lic.fecha_fin && lic.fecha_fin.length >= 10 ? lic.fecha_fin.substring(0, 10) : '';
      
      if (fechaDesde) {
        if (!fechaPubStr || fechaPubStr < fechaDesde) coincideFecha = false;
      }
      
      if (fechaHasta && coincideFecha) {
        if (!fechaFinStr || fechaFinStr > fechaHasta) coincideFecha = false;
      }
    }

    return coincideTipo && coincideBusqueda && coincideFecha;
  });

  // Mapeo EXACTO de Sedes Oficiales de Órganos de Contratación
  const sedesOficiales = {
    'D.CENTRO': [40.418, -3.703],
    'D.RETIRO': [40.411, -3.676],
    'D.SALAMANCA': [40.428, -3.680],
    'D.CHAMARTÍN': [40.458, -3.677],
    'D.CHAMARTN': [40.458, -3.677],
    'D.TETUÁN': [40.460, -3.698],
    'D.TETUN': [40.460, -3.698],
    'D.CHAMBERÍ': [40.434, -3.704],
    'D.CHAMBER': [40.434, -3.704],
    'D.FUENCARRAL-EL PARDO': [40.478, -3.709],
    'D.MONCLOA-ARAVACA': [40.435, -3.731],
    'D.LATINA': [40.388, -3.743],
    'D.CARABANCHEL': [40.380, -3.744],
    'D.USERA': [40.383, -3.702],
    'D.PUENTE VALLECAS': [40.383, -3.666],
    'D.MORATALAZ': [40.406, -3.645],
    'D.CIUDAD LINEAL': [40.445, -3.652],
    'D.HORTALEZA': [40.469, -3.642],
    'D.VILLAVERDE': [40.345, -3.709],
    'D.VILLA VALLECAS': [40.373, -3.625],
    'D.VICÁLVARO': [40.404, -3.608],
    'D.VICLVARO': [40.404, -3.608],
    'D.SAN BLAS-CANILLEJAS': [40.432, -3.613],
    'D.BARAJAS': [40.473, -3.577],
    'D.ARGANZUELA': [40.400, -3.696],
    'AG.OBRAS Y EQUIPAMIENTOS': [40.4184, -3.6961],
    'AG.URBANISMO, M.AMBIENTE Y MOVILIDAD': [40.4184, -3.6961],
    'AG.CULTURA, TURISMO Y DEPORTE': [40.4184, -3.6961],
    'AG.VICEALCALDA, PORTAVOZ, SEGURIDAD Y EMERGENCIAS': [40.4184, -3.6961],
    'AG.POLTICAS SOCIALES, FAMILIA E IGUALDAD': [40.4184, -3.6961],
    'AG.ECONOMA, INNOVACIN Y HACIENDA': [40.4184, -3.6961],
    'AG.POLTICAS DE VIVIENDA': [40.4184, -3.6961],
    'COORD.ALCALDA': [40.4184, -3.6961],
    'PRESID.PLENO': [40.4184, -3.6961],
    'EMT': [40.4035, -3.6766],
    'EMVS': [40.4011, -3.6951],
    'MADRID DESTINO': [40.4278, -3.7107],
    'MADRID SALUD': [40.4283, -3.6841],
    'MERCAMADRID': [40.3540, -3.6606],
    'CLUB CAMPO': [40.4447, -3.7486],
    'AGENCIA EMPLEO': [40.4087, -3.7118],
    'IAM': [40.4184, -3.6961],
    'CALLE 30': [40.3951, -3.6762],
    'SFM': [40.4018, -3.7171]
  };

  // Obtener la coordenada de la Sede Oficial del Órgano
  const obtenerCoordenadasSede = (lic) => {
    if (!lic.organo) return null;
    
    // Buscar la sede en nuestro diccionario estricto
    const coords = sedesOficiales[lic.organo];
    if (coords) {
      // Dispersión microscópica para que si un organismo tiene 50 licitaciones, no se sobrepongan creando un único punto visual
      const idStr = String(lic.id || Math.random());
      let hash = 0;
      for (let i = 0; i < idStr.length; i++) hash = idStr.charCodeAt(i) + ((hash << 5) - hash);
      const offsetLat = ((hash % 100) / 40000);
      const offsetLng = (((hash >> 2) % 100) / 40000);
      return [coords[0] + offsetLat, coords[1] + offsetLng];
    }

    return null;
  };

  const seleccionarLicitacion = (id) => {
    if (licitacionSeleccionada === id) {
      setLicitacionSeleccionada(null); // Toggle off if clicked again
    } else {
      setLicitacionSeleccionada(id);
      const element = document.getElementById(`licitacion-${id}`);
      if (element) {
        element.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
    }
  };

  return (
    <div className={`dashboard-layout ${isDarkMode ? 'dark' : ''}`}>
      {/* Barra de navegación superior */}
      <nav className="top-navbar" id="main-navbar">
        <div className="navbar-brand">
          <svg className="logo-icon" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/>
          </svg>
          <h1>LicitMadrid</h1>
        </div>
        <div className="navbar-status-area">
          <button 
            className="theme-toggle-btn" 
            onClick={() => setIsDarkMode(!isDarkMode)}
            title="Alternar Modo Oscuro"
          >
            {isDarkMode ? '☀️ Claro' : '🌙 Oscuro'}
          </button>
          <div className={`status-badge ${conectado ? 'status-online' : 'status-offline'}`} id="connection-status">
            <span className="status-dot"></span>
            <span>{conectado ? 'En Funcionamiento' : 'Backend offline'}</span>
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
              <span className="panel-subtitle">Contratos del Sector Público — Comunidad de Madrid</span>
            </div>

            {/* Controles de Filtrado y Búsqueda */}
            {!cargando && !error && licitaciones.length > 0 && (
              <div className="filter-container">
                <div className="search-box">
                  <input 
                    type="text" 
                    placeholder="Buscar por expediente, título u órgano..." 
                    value={busqueda}
                    onChange={(e) => setBusqueda(e.target.value)}
                    className="search-input"
                  />
                </div>
                <div className="date-filter-wrapper">
                  <span className="filter-label">Filtrar por fecha:</span>
                  <div className="date-inputs">
                    <div className="date-field">
                      <label htmlFor="fecha-desde">Desde</label>
                      <input
                        type="date"
                        id="fecha-desde"
                        value={fechaDesde}
                        onChange={(e) => setFechaDesde(e.target.value)}
                        className="date-input"
                      />
                    </div>
                    <div className="date-field">
                      <label htmlFor="fecha-hasta">Hasta</label>
                      <input
                        type="date"
                        id="fecha-hasta"
                        value={fechaHasta}
                        onChange={(e) => setFechaHasta(e.target.value)}
                        className="date-input"
                      />
                    </div>
                    {(fechaDesde || fechaHasta) && (
                      <button
                        className="date-clear-btn"
                        onClick={() => { setFechaDesde(''); setFechaHasta(''); }}
                        title="Limpiar fechas"
                      >
                        ✕
                      </button>
                    )}
                  </div>
                </div>
                <div className="filter-buttons-wrapper">
                  <span className="filter-label">Filtrar por tipo:</span>
                  <div className="filter-buttons">
                    {tiposUnicos.map(tipo => (
                      <button
                        key={tipo}
                        className={`filter-btn ${filtroTipo === tipo ? 'active' : ''}`}
                        onClick={() => setFiltroTipo(tipo)}
                      >
                        {tipo}
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            )}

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
            {!cargando && !error && licitacionesFiltradas.length === 0 && (
              <div className="state-message" id="empty-state">
                <span className="state-icon">📭</span>
                <p>No se encontraron licitaciones con este filtro.</p>
              </div>
            )}

            {/* Lista de licitaciones */}
            {!cargando && !error && licitacionesFiltradas.map((lic, index) => (
              <article
                className={`licitacion-card ${licitacionSeleccionada === lic.id ? 'highlighted' : ''}`}
                key={lic.id || index}
                id={`licitacion-${lic.id || index}`}
                style={{ animationDelay: `${index * 0.06}s` }}
                onClick={() => setLicitacionSeleccionada(lic.id)}
              >
                <div className="licitacion-header">
                  <span className="licitacion-id">{lic.id}</span>
                  <div className="licitacion-dates">
                    <span className="licitacion-fecha" title="Fecha de publicación">Pub: {formatearFecha(lic.fecha)}</span>
                    {lic.fecha_fin && (
                      <span className="licitacion-fecha-fin" title="Fecha límite de ofertas">Fin: {formatearFecha(lic.fecha_fin)}</span>
                    )}
                  </div>
                </div>
                <h3 className="licitacion-titulo">{lic.titulo}</h3>
                {lic.tipo && (
                  <span className="licitacion-tipo-badge">{lic.tipo}</span>
                )}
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
                    Ver en Portal de Contratación →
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
              {licitacionesFiltradas
                .filter(lic => !licitacionSeleccionada || lic.id === licitacionSeleccionada)
                .map((lic) => {
                const coords = obtenerCoordenadasSede(lic);
                if (!coords) return null; // No mostrar si no tiene ubicación de sede
                return (
                  <Marker 
                    key={lic.id} 
                    position={coords}
                    eventHandlers={{
                      click: () => seleccionarLicitacion(lic.id),
                    }}
                  >
                    <Tooltip direction="top" offset={[0, -20]} opacity={1} permanent={licitacionSeleccionada === lic.id}>
                      <div className="map-tooltip-content">
                        <strong>{lic.id}</strong>
                        <p>{lic.titulo.length > 60 ? lic.titulo.substring(0, 60) + '...' : lic.titulo}</p>
                        <span className="tooltip-badge">{lic.tipo || 'Sin tipo'}</span>
                        {lic.organo && <div style={{marginTop: '5px', fontSize: '0.85em', color: '#555'}}>📍 Sede: {lic.organo}</div>}
                        {licitacionSeleccionada === lic.id && <div style={{marginTop: '5px', fontSize: '0.85em', color: '#0070f3', fontWeight: 'bold'}}>✨ Seleccionada (Click para deseleccionar)</div>}
                      </div>
                    </Tooltip>
                  </Marker>
                );
              })}
            </MapContainer>
          </div>
        </section>
      </main>
    </div>
  );
}

export default App;
