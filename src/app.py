from data_fetcher import InegiFetcher

import streamlit as st
import folium
from streamlit_folium import st_folium
from folium.plugins import HeatMap

# Importaciones absolutas (funcionan porque src es Sources Root)
from data_fetcher import InegiFetcher
from ai_engine import get_market_strategy
from geo_processor import process_scoring, generar_voronoi_competencia


st.set_page_config(page_title="GeoScout MX", layout="wide")
st.title("📍 GeoScout MX: Intelligence Commercial")

with st.sidebar:
    st.header("Configuración")
    giro = st.text_input("Giro del Negocio", placeholder="Ej. Cafetería de especialidad")
    radio = st.slider("Radio de búsqueda (m)", 500, 2000, 1000)
    btn_analizar = st.button("Analizar Ubicación")

if btn_analizar and giro:
    fetcher = InegiFetcher()

    with st.spinner("IA analizando estrategia..."):
        estrategia = get_market_strategy(giro)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Estrategia de Mercado")
        st.write(f"**Giro Detectado:** {estrategia.get('giro_detectado', giro)}")
        st.info(f"💡 {estrategia.get('razon_sinergia', '')}")

    # Aquí iría el flujo de: Fetch data -> Process -> Mostrar Mapa
    st.success("Análisis completado (Simulación: Datos listos para procesar)")

def generar_mapa_avanzado(lat, lon, df_comp, df_ali, gdf_voronoi):
    m = folium.Map(location=[lat, lon], zoom_start=15, tiles="CartoDB positron")

    # 1. Capa de Calor (Demanda/Aliados)
    if not df_ali.empty:
        heat_data = [[row['Latitud'], row['Longitud']] for _, row in df_ali.iterrows()]
        HeatMap(heat_data, radius=20, blur=15, gradient={0.4: 'blue', 0.65: 'lime', 1: 'yellow'}).add_to(m)

    # 2. Capa de Voronoi (Territorios de Competencia)
    if not gdf_voronoi.empty:
        folium.GeoJson(
            gdf_voronoi,
            style_function=lambda x: {
                'fillColor': 'transparent',
                'color': '#E74C3C',
                'weight': 1,
                'dashArray': '5, 5'
            },
            name="Territorios de Competencia (Voronoi)"
        ).add_to(m)

    # 3. Marcadores de Competencia
    for _, row in df_comp.iterrows():
        folium.CircleMarker(
            location=[row['Latitud'], row['Longitud']],
            radius=3, color="red", fill=True
        ).add_to(m)

    folium.LayerControl().add_to(m)
    return m
