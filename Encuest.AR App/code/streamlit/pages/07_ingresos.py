import streamlit as st
import pandas as pd
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(BASE_DIR / "src"))

from ingresos import (
    calcular_pobreza,
    cargar_datos_canasta
)
from carga_df import cargar_dataframe 


archivo_hogares = BASE_DIR / "files" / "hogares_combinados.csv"
archivo_canasta = BASE_DIR / "files" / "valores-canasta-basica-alimentos-canasta-basica-total-mensual-2016.csv"

#hogares
columnas_a_convertir = {
    "ANO4": int,
    "TRIMESTRE": int,
    "IX_TOT": int,
    "PONDERA": int
}

DF_HOGARES = cargar_dataframe(archivo_hogares, columnas_a_convertir)
DF_CANASTA = cargar_datos_canasta(archivo_canasta)

if DF_HOGARES is None:
    st.error("No se pudo cargar el archivo de hogares.")
    st.stop()

if DF_CANASTA is None:
    st.error("No se pudo cargar el archivo de canasta básica.")
    st.stop()


st.subheader("Seleccioná los parámetros de análisis")
col1, col2 = st.columns(2)

with col1:
    anios_disponibles = sorted(DF_HOGARES['ANO4'].unique())
    anio = st.selectbox("Año", anios_disponibles)

with col2:
    trimestre = st.selectbox("Trimestre", [1, 2, 3, 4])


resultado = calcular_pobreza(DF_HOGARES, DF_CANASTA, anio, trimestre)

st.subheader(f"Resultados para {anio} - Trimestre {trimestre}")
if "error" in resultado:
    st.error(resultado["error"])
else:
    st.metric("Total hogares (4 integrantes)", int(resultado["Total hogares (4 integrantes)"]))
    st.metric("Bajo línea de pobreza", f'{resultado["Porcentaje pobreza"]}%')
    st.metric("Bajo línea de indigencia", f'{resultado["Porcentaje indigencia"]}%')
    st.info(f'Valor de la Canasta Básica Total (CBT): ${resultado["Valor CBT utilizado"]:.2f}')
