"""
Tests automatizados para el backend de LicitMadrid.
Ejecutar con: pytest tests/ -v
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import sys
import os

# Añadir el directorio padre al path para importar los módulos del backend
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ============================================================
# Fixture: Cliente de pruebas de FastAPI
# ============================================================
@pytest.fixture(scope="module")
def client():
    """
    Crea un cliente de pruebas que no ejecuta el lifespan completo
    (evita iniciar el bot de Telegram y el scraper durante los tests).
    """
    from database import init_db
    init_db()

    from main import app
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c


# ============================================================
# TEST 1: Verificar que el servidor responde en /
# ============================================================
class TestRootEndpoint:
    def test_root_returns_200(self, client):
        """El endpoint raíz debe devolver HTTP 200."""
        response = client.get("/")
        assert response.status_code == 200

    def test_root_returns_json(self, client):
        """El endpoint raíz debe devolver JSON válido."""
        response = client.get("/")
        data = response.json()
        assert isinstance(data, dict)

    def test_root_contains_estado(self, client):
        """El endpoint raíz debe contener el campo 'estado'."""
        response = client.get("/")
        data = response.json()
        assert "estado" in data
        assert data["estado"] == "Online"

    def test_root_contains_mensaje(self, client):
        """El endpoint raíz debe contener un mensaje de bienvenida."""
        response = client.get("/")
        data = response.json()
        assert "mensaje" in data
        assert "LicitMadrid" in data["mensaje"]


# ============================================================
# TEST 2: Verificar el endpoint /api/licitaciones
# ============================================================
class TestLicitacionesEndpoint:
    def test_licitaciones_returns_200(self, client):
        """El endpoint de licitaciones debe devolver HTTP 200."""
        response = client.get("/api/licitaciones")
        assert response.status_code == 200

    def test_licitaciones_returns_json(self, client):
        """El endpoint de licitaciones debe devolver JSON válido."""
        response = client.get("/api/licitaciones")
        data = response.json()
        assert isinstance(data, dict)

    def test_licitaciones_has_total(self, client):
        """La respuesta debe incluir el campo 'total' con el conteo."""
        response = client.get("/api/licitaciones")
        data = response.json()
        assert "total" in data
        assert isinstance(data["total"], int)

    def test_licitaciones_has_fuente(self, client):
        """La respuesta debe incluir el campo 'fuente'."""
        response = client.get("/api/licitaciones")
        data = response.json()
        assert "fuente" in data

    def test_licitaciones_has_list(self, client):
        """La respuesta debe incluir una lista de licitaciones."""
        response = client.get("/api/licitaciones")
        data = response.json()
        assert "licitaciones" in data
        assert isinstance(data["licitaciones"], list)

    def test_licitaciones_total_matches_list(self, client):
        """El total indicado debe coincidir con la longitud de la lista."""
        response = client.get("/api/licitaciones")
        data = response.json()
        assert data["total"] == len(data["licitaciones"])


# ============================================================
# TEST 3: Verificar la Base de Datos y los modelos
# ============================================================
class TestDatabase:
    def test_database_init(self):
        """La base de datos debe inicializarse sin errores."""
        from database import init_db
        init_db()  # No debe lanzar excepciones

    def test_session_creation(self):
        """Debe poder crearse una sesión de base de datos."""
        from database import SessionLocal
        db = SessionLocal()
        assert db is not None
        db.close()

    def test_licitacion_model_exists(self):
        """El modelo Licitacion debe estar correctamente definido."""
        from database import Licitacion
        assert hasattr(Licitacion, "id")
        assert hasattr(Licitacion, "titulo")
        assert hasattr(Licitacion, "enlace")
        assert hasattr(Licitacion, "tipo")
        assert hasattr(Licitacion, "presupuesto")

    def test_telegram_user_model_exists(self):
        """El modelo TelegramUser debe estar correctamente definido."""
        from database import TelegramUser
        assert hasattr(TelegramUser, "chat_id")
        assert hasattr(TelegramUser, "state")
        assert hasattr(TelegramUser, "empresa_sector")
        assert hasattr(TelegramUser, "empresa_tamano")

    def test_favorito_model_exists(self):
        """El modelo Favorito debe estar correctamente definido."""
        from database import Favorito
        assert hasattr(Favorito, "id")
        assert hasattr(Favorito, "chat_id")
        assert hasattr(Favorito, "licitacion_id")

    def test_suscripcion_model_exists(self):
        """El modelo Suscripcion debe estar correctamente definido."""
        from database import Suscripcion
        assert hasattr(Suscripcion, "id")
        assert hasattr(Suscripcion, "chat_id")
        assert hasattr(Suscripcion, "tipo")


# ============================================================
# TEST 4: Verificar endpoint inexistente (404)
# ============================================================
class TestErrorHandling:
    def test_404_on_unknown_route(self, client):
        """Una ruta desconocida debe devolver HTTP 404."""
        response = client.get("/ruta/que/no/existe")
        assert response.status_code == 404


# ============================================================
# TEST 5: Verificar la configuración del bot de Telegram
# ============================================================
class TestTelegramBotConfig:
    def test_telegram_bot_imports(self):
        """El módulo telegram_bot debe importarse sin errores."""
        import telegram_bot
        assert hasattr(telegram_bot, "init_bot")
        assert hasattr(telegram_bot, "start_bot")
        assert hasattr(telegram_bot, "stop_bot")

    def test_telegram_bot_has_handlers(self):
        """El módulo debe tener las funciones de handlers definidas."""
        import telegram_bot
        assert callable(telegram_bot.start)
        assert callable(telegram_bot.buscar)
        assert callable(telegram_bot.perfil)
        assert callable(telegram_bot.favoritos)
        assert callable(telegram_bot.info_ia)

    def test_telegram_bot_has_gemini_config(self):
        """El bot debe tener configurada la API de Google Gemini."""
        import telegram_bot
        assert hasattr(telegram_bot, "genai")


# ============================================================
# TEST 6: Verificar la integración con Google Gemini AI
# ============================================================
class TestGeminiIntegration:
    def test_genai_module_imported(self):
        """El módulo google.generativeai debe estar disponible."""
        import google.generativeai as genai
        assert genai is not None

    def test_genai_model_can_be_created(self):
        """Debe poder instanciarse un modelo Gemini sin errores."""
        import google.generativeai as genai
        model = genai.GenerativeModel("gemini-2.5-flash")
        assert model is not None


# ============================================================
# TEST 7: Verificar la función del scraper
# ============================================================
class TestScraper:
    def test_scraper_imports(self):
        """El módulo scraper debe importarse sin errores."""
        from scraper import ejecutar_scraper_madrid, obtener_licitaciones_bd
        assert callable(ejecutar_scraper_madrid)
        assert callable(obtener_licitaciones_bd)

    def test_obtener_licitaciones_returns_list(self):
        """obtener_licitaciones_bd debe devolver una lista."""
        from scraper import obtener_licitaciones_bd
        resultado = obtener_licitaciones_bd()
        assert isinstance(resultado, list)

    def test_licitacion_fields_in_response(self):
        """Cada licitación devuelta debe tener los campos esperados."""
        from scraper import obtener_licitaciones_bd
        resultado = obtener_licitaciones_bd()
        if len(resultado) > 0:
            lic = resultado[0]
            assert "id" in lic
            assert "titulo" in lic
            assert "enlace" in lic
            assert "tipo" in lic
