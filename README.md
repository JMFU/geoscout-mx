# 📍 GeoScout MX
### *Location Intelligence & Market Saturation Analysis for the Mexican Market*

**GeoScout MX** es una herramienta de **Geomarketing y Location Intelligence** diseñada para identificar vacíos de mercado y saturación competitiva en México. El proyecto integra datos oficiales del **INEGI (DENUE)**, análisis geoespacial avanzado y procesamiento de lenguaje natural mediante **IA Local (Ollama)**.

---

## 🚀 Propuesta de Valor
A diferencia de las búsquedas tradicionales en mapas, GeoScout MX utiliza un enfoque de **Econometría Espacial**:
1.  **Interpretación Semántica:** Un Agente de IA local traduce giros de negocio (ej. "Taller de bicis") a códigos técnicos **SCIAN**, identificando tanto competidores directos como sinergias (negocios aliados).
2.  **Geometría Computacional:** Implementa **Diagramas de Voronoi** para delimitar el área de influencia teórica de cada competidor.
3.  **Métrica de Penetración:** Calcula el índice de saturación de mercado mediante la fórmula:
    $$\text{Penetración} = \frac{\text{Número de Competidores}}{\text{Población Total del AGEB}} \times 1,000$$

## 🛠️ Stack Tecnológico
* **Lenguaje:** Python 3.10+
* **Análisis Geoespacial:** GeoPandas, Shapely, Scipy (Voronoi), Folium.
* **Inteligencia Artificial:** Ollama (Llama 3) para procesamiento local y privado.
* **Dashboard:** Streamlit.
* **Fuentes de Datos:** API DENUE (INEGI) y Marco Geoestadístico Nacional.

## 📂 Estructura del Proyecto
```text
geoscout-mx/
├── src/
│   ├── ai_engine.py        #    
│   ├── app.py              # Interfaz de usuario y mapas
│   ├── ai_engine.py        # Integración con Ollama (Llama 3)
│   ├── data_fetcher.py     # Conector con API INEGI
│   ├── data_prep.py 
│   └── geo_processor.py    # Lógica de Voronoi y Scoring
├── config/
│   └── Modelfile           # Configuración del modelo SCIAN-Expert
├── .env                    # Variables de entorno (Token INEGI)
├── main.py
└── requirements.txt        # Dependencias del proyecto