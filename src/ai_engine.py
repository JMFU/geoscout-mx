import streamlit as st
import folium
from streamlit_folium import st_folium
from folium.plugins import HeatMap
import ollama
import json

# Configuración de página
st.set_page_config(page_title="GeoScout MX", layout="wide")


def get_market_strategy(giro_usuario):
    """Usa Ollama para definir códigos SCIAN de competencia y sinergia."""
    prompt = f"Analiza el giro comercial: '{giro_usuario}'. Identifica códigos SCIAN de competencia y sinergia para México."

    try:
        response = ollama.generate(
            model='scian-expert',
            prompt=prompt,
            format='json',
            stream=False
        )
        return json.loads(response['response'])
    except Exception as e:
        print(f"Error en Ollama: {e}")
        return {
            "codigos_competencia": [],
            "codigos_sinergia": [],
            "razon_sinergia": "Error al conectar con la IA local."
        }

def generar_mapa(lat, lon, df_comp, df_ali):
    """Crea un mapa interactivo con capas de competencia y sinergia."""
    m = folium.Map(location=[lat, lon], zoom_start=15, tiles="CartoDB positron")

    # 1. Punto de interés (Ubicación propuesta)
    folium.Marker(
        [lat, lon],
        popup="Ubicación Propuesta",
        icon=folium.Icon(color="green", icon="star")
    ).add_to(m)

    # 2. Capa de Competencia (Rojo)
    for _, row in df_comp.iterrows():
        folium.CircleMarker(
            location=[row['Latitud'], row['Longitud']],
            radius=5,
            color="#E74C3C",
            fill=True,
            fill_color="#E74C3C",
            popup=f"Competencia: {row['Nombre']}"
        ).add_to(m)

    # 3. Capa de Aliados/Sinergia (Azul)
    for _, row in df_ali.iterrows():
        folium.CircleMarker(
            location=[row['Latitud'], row['Longitud']],
            radius=5,
            color="#3498DB",
            fill=True,
            fill_color="#3498DB",
            popup=f"Aliado: {row['Nombre']}"
        ).add_to(m)

    # 4. Mapa de calor (Densidad de oportunidades)
    if not df_ali.empty:
        heat_data = [[row['Latitud'], row['Longitud']] for _, row in df_ali.iterrows()]
        HeatMap(heat_data, radius=15, blur=10, min_opacity=0.3).add_to(m)

    return m


# --- Interfaz de Usuario ---
st.title("📍 GeoScout MX: Inteligencia de Ubicación")

with st.sidebar:
    st.header("Parámetros")
    giro = st.text_input("Giro del negocio", "Cafetería")
    lat = st.number_input("Latitud", value=19.4326, format="%.6f")
    lon = st.number_input("Longitud", value=-99.1332, format="%.6f")
    radio = st.slider("Radio de búsqueda (m)", 500, 2000, 1000)
    btn = st.button("Ejecutar Análisis")

if btn:
    fetcher = InegiFetcher()

    with st.spinner("1. Consultando IA Local (Ollama)..."):
        est = get_market_strategy(giro)

    with st.spinner("2. Extrayendo datos del DENUE..."):
        # Consultamos competencia
        cond_comp = est['codigos_competencia'][0] if est['codigos_competencia'] else "todos"
        df_comp = fetcher.fetch_establishments(lat, lon, radio, cond_comp)

        # Consultamos sinergia
        cond_ali = est['codigos_sinerga'][0] if est['codigos_sinergia'] else "todos"
        df_ali = fetcher.fetch_establishments(lat, lon, radio, cond_ali)

    with st.spinner("3. Calculando Scoring y Penetración..."):
        # Aquí usamos una población base (puedes integrarla de tu .gpkg después)
        pob_estimada = 5000
        score, penetracion = process_scoring(lat, lon, df_comp, df_ali, pob_estimada)

    # Mostrar Resultados
    c1, c2, c3 = st.columns(3)
    c1.metric("Market Score", f"{score} pts")
    c2.metric("Penetración", f"{penetracion}", help="Competidores por cada 1,000 hab.")
    c3.metric("Competidores Directos", len(df_comp))

    st.subheader("Mapa de Oportunidades")
    st_folium(generar_mapa(lat, lon, df_comp, df_ali), width=1200, height=500)