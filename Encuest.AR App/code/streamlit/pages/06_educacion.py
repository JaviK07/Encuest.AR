import streamlit as st
import sys
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(BASE_DIR /"src"))

import educacion as ed
from carga_df import cargar_dataframe, cargar_coordenadas

archivo_individuos = BASE_DIR / "files" / "individuos_combinados.csv"
archivo_hogares = BASE_DIR / "files" / "hogares_combinados.csv"
archivo_coordenadas = BASE_DIR / "files" / "aglomerados_coordenadas.json"

columnas = {
    "ANO4": int,
    "PONDERA": int,
    "CH05": str,  
    "CH06": int,    
    "CH09": str,         
}


df_individuos = cargar_dataframe(archivo_individuos,columnas)
df_hogares = cargar_dataframe(archivo_hogares,{})
df_coordenadas = cargar_coordenadas(archivo_coordenadas)

st.title("Educación")
st.markdown("---")

# Cargo al inicio para mejorar tiempos de ejecución
df_por_rango = ed.calcular_nivel_educativo_por_rango(df_individuos)
df_alfabetizacion = ed.calcular_alfabetizacion(df_individuos)


tab1, tab2, tab3, tab4 = st.tabs([
    "Máximo nivel educativo",
    "Educación por rango etario", 
    "Universitario o superior",
    "Menores capaces e incapaces de leer",
])

with tab1:
    
    años = sorted(df_individuos['ANO4'].unique())
    
    st.subheader("Selección de período a visualizar")
    
    año_seleccionado = st.selectbox("Seleccione un año:", años)
    
    año = int(año_seleccionado)
    
    st.markdown("---")
    
    df_nivel_ed = ed.calcular_nivel_educativo(df_individuos, año)
    
    fig = ed.graficar_nivel_educativo(df_nivel_ed)
    if fig is not None:
        st.pyplot(fig)
    
    # Se filtra y se muestra aparte las cantidades correspondientes a los casos "Sin información"
    df_oculto = df_nivel_ed[df_nivel_ed["Nivel educativo"].str.lower() == "sin informacion"]
    if not df_oculto.empty:
        cantidad_oculta = int(df_oculto["Cantidad"].sum())
        st.info(f"Cantidad de personas para las cuales no se cuenta con información: {cantidad_oculta:,}")

    
with tab2:
    st.title("Nivel educativo por rango etario")
    
    rangos = ["20-30 años", "30-40 años", "40-50 años", "50-60 años", "Más de 60 años"]
    todos = st.checkbox("Seleccionar todos", value=True)

    if todos:
        seleccionados = rangos
    else:
        seleccionados = st.multiselect(
            "Seleccione los rangos etarios a visualizar:",
            rangos, 
            default=rangos
        )

    if seleccionados:
        df_filtrado = df_por_rango[df_por_rango["Rango etario"].isin(seleccionados)]
        fig = ed.visualizar_nivel_educativo_por_edad(df_filtrado)
        if fig is not None:
            st.pyplot(fig)
    else:
        st.warning("Seleccione al menos un rango etario")
    
    st.write("")
    # Se muestra un texto resumen del nivel educativo más común por grupo
    st.text("Nivel educativo más común (mayor frecuencia ponderada) por rango etario:")
    for _, fila in df_filtrado.iterrows():
        st.markdown(f"**{fila['Rango etario']}** : {fila['NIVEL_ED_str']}")


with tab3:
    st.title("Ranking de aglomerados por estudios universitarios o superiores")

    st.text("A continuación puede descargar el Ranking de los 5 aglomerados "
            "con mayor porcentaje de hogares con dos o más ocupantes con estudios universitarios o "
            "superiores finalizados, para el último trimestre disponible de cada año.")

    try:
        with st.spinner("Generando ranking..."):
            archivo_csv, ranking = ed.obtener_ranking_csv(df_individuos, df_hogares)

        if archivo_csv and ranking:
            st.download_button(
                label="Descargar CSV",
                data=open(archivo_csv, "rb").read(),
                file_name="ranking_aglomerados.csv",
                mime="text/csv"
            )

            df_top5 = ed.generar_mapa_aglomerados(ranking, df_coordenadas)

            if not df_top5.empty:
                st.markdown("### Ubicación de los 5 aglomerados con mayor porcentaje")
                st.map(df_top5)

                st.markdown("#### Detalle del top 5")
                df_tabla = df_top5[["Aglomerado", "Porcentaje"]].sort_values("Porcentaje", ascending=False).reset_index(drop=True)
                st.dataframe(df_tabla)

            else:
                st.warning("No se pudo mostrar el mapa: datos vacíos")

        else:
            st.error("No se pudo generar el ranking o el archivo CSV")

    except Exception as e:
        st.error(f"Error al procesar los datos: {str(e)}")



with tab4:
    st.title("Alfabetización")
    st.text(
        "A continuación se informa, año tras año, el porcentaje de personas mayores a 6 años "
        "capaces e incapaces de leer y escribir, "
    )

    
    fig = ed.graficar_alfabetizacion(df_alfabetizacion)
    if fig is not None:
        st.pyplot(fig)
    
        st.table(df_alfabetizacion)