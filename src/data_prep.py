import geopandas as gpd
import pandas as pd


def preparar_capa_demografica(ruta_shp, ruta_csv_iter, salida_path):
    print("Cargando polígonos de AGEBs...")
    agebs = gpd.read_file(ruta_shp)

    print("Cargando datos del Censo (ITER)...")
    # Nota: El INEGI suele usar claves geográficas como ENTIDAD + MUNICIPIO + LOCALIDAD + AGEB
    # Debes asegurar que ambas tablas tengan una columna 'CVEGEO' compatible.
    iter_data = pd.read_csv(ruta_csv_iter)

    # Limpieza básica: Filtramos solo el total por AGEB para no saturar la memoria
    # En el ITER, el nivel AGEB suele identificarse por columnas específicas.
    poblacion_ageb = iter_data[['CVEGEO', 'POBTOT']].copy()
    poblacion_ageb['POBTOT'] = pd.to_numeric(poblacion_ageb['POBTOT'], errors='coerce').fillna(0)

    print("Realizando el Join de datos...")
    # Unimos la geometría con la población usando la clave geoestadística
    agebs_enriquecidos = agebs.merge(poblacion_ageb, on='CVEGEO', how='left')

    print(f"Guardando capa procesada en {salida_path}...")
    # Guardamos en GeoPackage, que es mucho más rápido de leer que un SHP
    agebs_enriquecidos.to_file(salida_path, layer='poblacion_ageb', driver="GPKG")
    print("¡Listo!")

# Uso:
# preparar_capa_demografica('data/raw/agebs.shp', 'data/raw/iter_2020.csv', 'data/processed/mercado_potencial.gpkg')