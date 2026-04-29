.PHONY: start stop test logs restart

## Arranca todo el proyecto (backend + frontend) en Docker
start:
	@echo "🚀 Arrancando LicitMadrid con Docker..."
	sudo docker-compose up --build -d
	@echo ""
	@echo "✅ LicitMadrid está en marcha:"
	@echo "   🔹 Frontend: http://localhost:5173"
	@echo "   🔹 Backend:  http://localhost:8000"
	@echo "   🔹 API Docs: http://localhost:8000/docs"

## Detiene y elimina los contenedores
stop:
	@echo "🛑 Deteniendo LicitMadrid..."
	sudo docker-compose down
	@echo "✅ Contenedores detenidos."

## Ejecuta los tests automatizados del backend
test:
	@echo "🧪 Ejecutando tests del backend..."
	sudo docker-compose up --build -d backend
	@sleep 8
	sudo docker-compose exec backend pytest tests/ -v --tb=short
	@echo "✅ Tests finalizados."

## Muestra los logs en tiempo real
logs:
	sudo docker-compose logs -f

## Reinicia todo
restart: stop start
