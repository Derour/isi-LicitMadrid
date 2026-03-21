import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import './App.css';

const mockLicitaciones = [
  {
    id_expediente: 'EXP-2026-001',
    titulo: 'Renovación de pavimento en Puerta del Sol',
    presupuesto_base: 350000,
    geolocalizacion: {
      latitud: 40.4168,
      longitud: -3.7038,
      distrito: 'Centro',
    },
  },
  {
    id_expediente: 'EXP-2026-002',
    titulo: 'Adecuación de riberas en Madrid Río',
    presupuesto_base: 220000,
    geolocalizacion: {
      latitud: 40.3986,
      longitud: -3.7018,
      distrito: 'Arganzuela',
    },
  },
  {
    id_expediente: 'EXP-2026-003',
    titulo: 'Mejora del alumbrado en el Parque del Buen Retiro',
    presupuesto_base: 180000,
    geolocalizacion: {
      latitud: 40.4153,
      longitud: -3.6845,
      distrito: 'Retiro',
    },
  },
];

function App() {
  const posicionCentral = [40.4168, -3.7038];

  return (
    <div className="dashboard-layout">
      {/* Barra de navegación superior */}
      <nav className="top-navbar">
        <div className="navbar-brand">
          <svg className="logo-icon" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/>
          </svg>
          <h1>LicitMadrid - Monitor de Licitaciones</h1>
        </div>
        <div className="navbar-menu">
          <div className="avatar-placeholder">U</div>
          <span>Usuario</span>
        </div>
      </nav>

      {/* Contenido principal */}
      <main className="main-content">
        <div className="map-wrapper-card">
          <MapContainer center={posicionCentral} zoom={13} className="leaflet-map-element">
            <TileLayer
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
              url="https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png"
            />
            
            {mockLicitaciones.map((licitacion) => (
              <Marker 
                key={licitacion.id_expediente} 
                position={[licitacion.geolocalizacion.latitud, licitacion.geolocalizacion.longitud]}
              >
                <Popup className="custom-popup">
                  <div className="popup-content">
                    <strong>{licitacion.titulo}</strong>
                    <div className="popup-detail">
                      <span>📍 Distrito:</span>
                      <span className="detail-value">{licitacion.geolocalizacion.distrito}</span>
                    </div>
                    <div className="popup-detail">
                      <span>💰 Presupuesto:</span>
                      <span className="detail-value font-semibold">{licitacion.presupuesto_base.toLocaleString('es-ES')} €</span>
                    </div>
                  </div>
                </Popup>
              </Marker>
            ))}
          </MapContainer>
        </div>
      </main>
    </div>
  );
}

export default App;
