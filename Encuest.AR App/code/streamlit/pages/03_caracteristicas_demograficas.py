import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import sys
from pathlib import Path

# imports para usar mapa
import folium
from streamlit_folium import st_folium
import json

BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(BASE_DIR / "src"))

from demografia import (
    validar_anio_disponible,
    distribucion_poblacion_por_grupo_edad,
    validar_ultimo_trimestre_anio,
    edad_promedio_ultimo_dataset,
    evolucion_dependencia_demografica,
    anio_trimestre_media_y_mediana,
    obtener_coordenada_aglomerado
)
from consultas import get_aglomerados
from carga_df import cargar_dataframe

archivo = BASE_DIR / "files" / "individuos_combinados.csv"

# Se va a estar utilizando a lo largo de todo el script
columnas_a_convertir = {
    "ANO4": int,
    "TRIMESTRE": int,
    "CH06": int,
    "PONDERA": int,
    "AGLOMERADO": int
}
DF_INDIVIDUOS = cargar_dataframe(archivo, columnas_a_convertir)

COORDENADAS_JSON = BASE_DIR / "files" / "aglomerados_coordenadas.json"

st.title("Indicadores demográficos")

if DF_INDIVIDUOS is None:
    st.error("No se pudo cargar el archivo de individuos.")
    st.stop()

tab1, tab2, tab3, tab4 = st.tabs([
    "Grupo de edad y sexo (1.3.1)",
    "Edad promedio por aglomerado (1.3.2)",
    "Dependencia demográfica (1.3.3)",
    "Media y mediana de edad (1.3.4)"
])

# ----------------------------------------------------------------------------------------------
with tab1:
    st.subheader("Distribución poblacional por grupo de edad y sexo")  # P3 - 1.3.1

    anios_disponibles = sorted(DF_INDIVIDUOS["ANO4"].unique())
    anio = st.selectbox("Ingresá el año:", anios_disponibles)
    trimestre = st.selectbox("Seleccioná un trimestre:", [1, 2, 3, 4])

    if st.button("Mostrar gráfico", key="btn_tab1"):
        resultado = distribucion_poblacion_por_grupo_edad(anio, trimestre)

        if resultado:
            registros = []
            for clave, valor in resultado.items():
                grupo_etario, sexo = clave
                registros.append({
                    "Grupo Etario": grupo_etario,
                    "Sexo": sexo,
                    "Cantidad": valor
                })

            df_resultado = pd.DataFrame(registros)

            fig, ax = plt.subplots(figsize=(10, 5))
            pivot = df_resultado.pivot(index="Grupo Etario", columns="Sexo", values="Cantidad").fillna(0)
            pivot.plot(kind="bar", ax=ax)
            maximo = pivot.sum(axis=1).max()
            ax.set_ylim(0, maximo * 1.1)
            ax.set_title(f"Población por grupo de edad - {anio} T{trimestre}")
            ax.set_ylabel("Cantidad ponderada")
            ax.set_xlabel("Grupo etario")
            ax.legend(title="Sexo")
            st.pyplot(fig)
        else:
            st.warning("No se encontraron datos para el año y trimestre seleccionados.")

# ----------------------------------------------------------------------------------------------
with tab2:
    st.subheader("Edad promedio por aglomerado (último relevamiento)")  # P3 - 1.3.2

    resultado = edad_promedio_ultimo_dataset()

    if resultado:
        df_resultado = pd.DataFrame(resultado.items(), columns=["Aglomerado", "Edad Promedio"])
        df_resultado = df_resultado.sort_values("Edad Promedio", ascending=False)
        df_resultado["Aglomerado"] = df_resultado["Aglomerado"].astype(str).replace(get_aglomerados())
        st.dataframe(df_resultado,hide_index=True)
    else:
        st.warning("No se encontraron datos para mostrar.")

# ----------------------------------------------------------------------------------------------
with tab3:
    st.subheader("Evolución de la dependencia demográfica por aglomerado")  # P3 - 1.3.3

    dic_aglomerados = get_aglomerados()
    aglomerados_disponibles = DF_INDIVIDUOS["AGLOMERADO"].astype(str).unique()

    opciones_validas = []
    for codigo, nombre in dic_aglomerados.items():
        if codigo in aglomerados_disponibles:
            opciones_validas.append(nombre)

    opciones = ["Seleccionar..."] + opciones_validas

    nombre_seleccionado = st.selectbox("Seleccioná un aglomerado:", opciones, key="aglo_tab3")

    if nombre_seleccionado == "Seleccionar...":
        st.info("Por favor seleccioná un aglomerado.")
    else:
        codigo_aglomerado = None
        for codigo, nombre in dic_aglomerados.items():
            if nombre == nombre_seleccionado:
                codigo_aglomerado = codigo
                break

        df_dependencia = evolucion_dependencia_demografica(DF_INDIVIDUOS, codigo_aglomerado)

        if not df_dependencia.empty:
            st.line_chart(data=df_dependencia, x="Periodo", y="Dependencia")

            with st.expander("Ver tabla de valores"):
                st.dataframe(df_dependencia)

            st.subheader("Ubicación geográfica del aglomerado seleccionado")

            coord = obtener_coordenada_aglomerado(codigo_aglomerado, COORDENADAS_JSON)

            if coord:
                mapa = folium.Map(location=coord, zoom_start=10)
                folium.Marker(
                    location=coord,
                    popup=nombre_seleccionado,
                    tooltip=f"{nombre_seleccionado} ({codigo_aglomerado})"
                ).add_to(mapa)

                st_folium(mapa, width=700, height=450)
            else:
                st.warning("No se encontró la ubicación geográfica del aglomerado seleccionado.")
        else:
            st.error("No se encontraron registros para ese aglomerado.")

# ----------------------------------------------------------------------------------------------
with tab4:
    st.subheader("Media y mediana de edad por año y trimestre")  # P3 - 1.3.4

    df_resumen = anio_trimestre_media_y_mediana(DF_INDIVIDUOS)

    if not df_resumen.empty:
        st.dataframe(df_resumen)
    else:
        st.warning("No se encontraron datos para calcular el resumen.")
