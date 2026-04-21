import os
import sys
from dotenv import load_dotenv

# Añadimos el directorio 'src' al path para evitar errores de importación en PyCharm
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Importaciones directas desde los archivos
from data_fetcher import InegiFetcher
from ai_engine import get_market_strategy
from geo_processor import process_scoring


def ejecutar_analisis_consola(giro_negocio, latitud, longitud, radio=1000):
    """
    Ejecuta el flujo completo de GeoScout MX desde la terminal.
    """
    print(f"\n--- Iniciando GeoScout MX para: '{giro_negocio}' ---")

    # 1. Obtener códigos SCIAN mediante la IA Local (Ollama)
    print("[1/3] Consultando estrategia con Ollama...")
    estrategia = get_market_strategy(giro_negocio)

    rivales = estrategia.get('codigos_competencia', [])
    aliados = estrategia.get('codigos_sinergia', [])

    print(f"    - Competencia detectada (SCIAN): {rivales}")
    print(f"    - Sinergias detectadas (SCIAN): {aliados}")

    # 2. Consultar datos reales del INEGI (DENUE)
    print("[2/3] Extrayendo datos del DENUE (INEGI)...")
    fetcher = InegiFetcher()

    # Tomamos el primer código de cada lista para el MVP
    df_comp = fetcher.fetch_establishments(latitud, longitud, radio, rivales[0] if rivales else "todos")
    df_ali = fetcher.fetch_establishments(latitud, longitud, radio, aliados[0] if aliados else "todos")

    print(f"    - Establecimientos competidores encontrados: {len(df_comp)}")
    print(f"    - Establecimientos aliados encontrados: {len(df_ali)}")

    # 3. Procesar Scoring y Penetración
    print("[3/3] Calculando métricas económicas...")
    # Población base (en el futuro vendrá de tu .gpkg de AGEBs)
    poblacion_estimada = 5000

    score, penetracion = process_scoring(latitud, longitud, df_comp, df_ali, poblacion_estimada)

    print("\n" + "=" * 40)
    print(f"RESULTADOS PARA: {giro_negocio.upper()}")
    print("=" * 40)
    print(f"MARKET SCORE:      {score} pts")
    print(f"PENETRACIÓN:       {penetracion} (Negocios por cada 1,000 hab.)")
    print(f"ANÁLISIS IA:       {estrategia.get('razon_sinergia', 'N/A')}")
    print("=" * 40 + "\n")


if __name__ == "__main__":
    # Verificación de Token
    load_dotenv()
    if not os.getenv("INEGI_TOKEN"):
        print("❌ Error: No se encontró el INEGI_TOKEN en el archivo .env")
    else:
        # Coordenadas de prueba (Centro de CDMX por defecto)
        ejecutar_analisis_consola(
            giro_negocio="Tienda de abarrotes",
            latitud=20.383333,
            longitud=-99.983333
        )