import requests
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv(encoding='utf-8')


class InegiFetcher:
    def __init__(self):
        self.token = os.getenv("INEGI_TOKEN")
        # Quitamos "buscar" de la base_url para que sea flexible
        self.base_url = "https://www3.inegi.org.mx/investigacion/domino/pronosticos/a_api/denue/v1/base"

    def fetch_establishments(self, lat, lon, meters, scian_filter_list):
        """
        Obligamos a la API a usar 'Todos' para evitar el Error 500,
        y filtramos los resultados de Ollama localmente.
        """
        # 1. Limpieza de coordenadas (máximo 5 decimales)
        lat_f = f"{float(lat):.5f}"
        lon_f = f"{float(lon):.5f}"

        # 2. LA URL CORRECTA (Siempre con 'Todos')
        url = f"https://www3.inegi.org.mx/investigacion/domino/pronosticos/a_api/denue/v1/base/Todos/{lat_f}/{lon_f}/{meters}/{self.token}"

        try:
            # Añadimos un User-Agent para evitar bloqueos por seguridad
            headers = {"User-Agent": "GeoScoutMX_Bot/1.0"}
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()

            data = response.json()
            if not data:
                return pd.DataFrame()

            df_total = pd.DataFrame(data)

            # 3. FILTRADO LOCAL (Aquí es donde usas los códigos de Ollama)
            # El DENUE usa la columna 'Codigo' para el SCIAN
            df_filtrado = df_total[df_total['Codigo'].isin(scian_filter_list)]

            return df_filtrado

        except Exception as e:
            print(f"Error en API INEGI: {e}")
            return pd.DataFrame()