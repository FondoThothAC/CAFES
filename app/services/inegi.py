import requests
import os

class InegiService:
    def __init__(self):
        self.api_token = os.getenv("INEGI_API_TOKEN")
        self.base_url = "https://www.inegi.org.mx/app/api/denue/v1/consulta"

    def get_competitors(self, keyword: str, lat: float, lon: float, radius: int = 2000):
        """
        Busca negocios en INEGI DENUE dado una palabra clave y coordenadas.
        Radio en metros.
        """
        # Nota: La API de INEGI DENUE tiene endpoints específicos.
        # Formato: /Buscar/{condicion}/{latitud},{longitud}/{metros}/{token}
        
        url = f"{self.base_url}/Buscar/{keyword}/{lat},{lon}/{radius}/{self.api_token}"
        
        try:
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()
            return data
        except Exception as e:
            print(f"Error fetching INEGI data: {e}")
            return []

    def analyze_competitors(self, keyword, location_query):
        # Para simplificar la demo, si no tenemos coordenadas, usaremos unas default de Hermosillo
        # O idealmente usaríamos una API de geocoding, pero para mantenerlo local/gratis
        # vamos a asumir coordenadas del centro de Hermosillo por defecto si falla.
        
        # Centro de Hermosillo
        lat = 29.072967
        lon = -110.955919
        
        input_keyword = keyword if keyword else "comercio"
        
        data = self.get_competitors(input_keyword, lat, lon)
        
        competitor_count = len(data)
        competitor_names = [item['Nombre'] for item in data[:5]] # Top 5 names
        
        return {
            "count": competitor_count,
            "names": ", ".join(competitor_names),
            "raw_data": data[:5]
        }
