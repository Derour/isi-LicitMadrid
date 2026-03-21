import requests
from bs4 import BeautifulSoup

print("Iniciando el prototipo de Scraper para LicitMadrid...")
print("Intentando conectar con el BOE (Contratos del Sector Público)...\n")

# URL oficial de licitaciones y contratos del BOE
url = "https://www.boe.es/rss/canal.php?c=contratos"

# Headers para simular un navegador y evitar bloqueos
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

# Hacemos la petición a la web
respuesta = requests.get(url, headers=headers)

# Comprobamos si nos han dejado entrar
if respuesta.status_code == 200:
    print("¡Conexión exitosa al servidor del Estado! Código 200 recibido.")
    print("Extrayendo pliegos...\n")
    
    # Pasamos los datos a BeautifulSoup
    sopa = BeautifulSoup(respuesta.text, 'html.parser')
    
    # En este tipo de portales, cada licitación está dentro de una etiqueta <item>
    licitaciones = sopa.find_all('item')
    
    print("--- ÚLTIMAS LICITACIONES PÚBLICAS EXTRAÍDAS ---")
    
    # Imprimimos los 5 primeros títulos reales de licitaciones
    for i, licitacion in enumerate(licitaciones[:5], 1):
        titulo = licitacion.find('title').text.strip()
        print(f"{i}. {titulo}")
        
    print("\n¡Prototipo 100% realista del Sprint 2 superado con éxito!")

else:
    print(f"Error al conectar. El servidor devolvió el código: {respuesta.status_code}")