import geopandas as gpd
from scipy.spatial import Voronoi
from shapely.geometry import Polygon, Point
import numpy as np


def generar_voronoi_competencia(lat, lon, df_comp, radio_m=2000):
    """
    Calcula los polígonos de Voronoi para los competidores dentro de un radio.
    """
    if df_comp.empty or len(df_comp) < 3:
        return gpd.GeoDataFrame()

    # 1. Proyectar puntos a metros (UTM 14N)
    gdf_comp = gpd.GeoDataFrame(
        df_comp,
        geometry=gpd.points_from_xy(df_comp.Longitud, df_comp.Latitud),
        crs="EPSG:4326"
    ).to_crs(epsg=6372)

    # 2. Obtener coordenadas y calcular Voronoi
    coords = np.array([[p.x, p.y] for p in gdf_comp.geometry])
    vor = Voronoi(coords)

    # 3. Crear polígonos a partir de las regiones de Voronoi
    lines = []
    for region in vor.regions:
        if not -1 in region and len(region) > 0:
            polygon_coords = [vor.vertices[i] for i in region]
            lines.append(Polygon(polygon_coords))

    # 4. Limitar los polígonos al radio de búsqueda (Buffer)
    punto_centro = Point(gdf_comp.iloc[0].geometry.x, gdf_comp.iloc[0].geometry.y)
    limite_estudio = punto_centro.buffer(radio_m)

    gdf_voronoi = gpd.GeoDataFrame(geometry=lines, crs="EPSG:6372")
    gdf_voronoi = gdf_voronoi.clip(limite_estudio)  # Recortar al radio

    return gdf_voronoi.to_crs(epsg=4326)

def process_scoring(lat, lon, df_comp, df_ali, poblacion):
    """Calcula el score final y la penetración de mercado."""
    if df_comp.empty and df_ali.empty:
        return 0, 0

    # Crear punto de evaluación y proyectar a metros (UTM 14N México)
    punto_eval = Point(lon, lat)
    gdf_eval = gpd.GeoSeries([punto_eval], crs="EPSG:4326").to_crs(epsg=6372)

    # Función auxiliar para puntuar por distancia
    def get_points(df, is_competitor=True):
        if df.empty: return 0
        gdf = gpd.GeoDataFrame(df, geometry=gpd.points_from_xy(df.Longitud, df.Latitud), crs="EPSG:4326").to_crs(
            epsg=6372)
        distancias = gdf.distance(gdf_eval.iloc[0])

        pts = 0
        for d in distancias:
            val = 10 if d < 300 else (5 if d < 600 else 2)
            pts += (val * -1.5) if is_competitor else val
        return pts

    score_base = get_points(df_comp, True) + get_points(df_ali, False)

    # Métrica de Penetración (tu fórmula)
    # Evitamos división por cero con un pequeño offset
    penetracion = (len(df_comp) / (poblacion + 1)) * 1000

    # Score final ajustado por mercado potencial
    score_final = score_base * np.log1p(poblacion)

    return round(score_final, 2), round(penetracion, 2)