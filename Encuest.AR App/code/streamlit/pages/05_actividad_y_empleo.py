import pandas as pd
import streamlit as st
from pathlib import Path
import sys
import importlib 

BASE_DIR = Path(__file__).resolve().parent.parent.parent
src_path = BASE_DIR / "src"

if str(src_path) not in sys.path:
    sys.path.append(str(src_path))

path_individuos = BASE_DIR / "files" / "individuos_combinados.csv"
#Archivo coordenadas
path_coordenadas = BASE_DIR / "files" / "aglomerados_coordenadas.json"

from consultas import get_aglomerados
import empleo as empl
import carga_df as cdf
importlib.reload(empl)


#DF INDIVIDUOS
dic = {}
df = cdf.cargar_dataframe(path_individuos,dic)

#DF COORDENADAS
df_coordenadas = cdf.cargar_coordenadas(path_coordenadas)

#-----------------------------------------------------------------------------------------------------
#Titulo

st.title("Actividad y empleo")

#-----------------------------------------------------------------------------------------------------
#Tabs

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Desocupación",
    "Desempleo", 
    "Empleo",
    "Ocupación",
    "Representación gráfica"
])
#-------------------------------------------------------------------------------------------------------
#1.5.1

with tab1:
    st.subheader("Cantidad de personas desocupadas según nivel educativo")

    # Años disponibles
    anios_disp = sorted(df["ANO4"].unique())
    anio = st.selectbox("Seleccione el año:", anios_disp, index=0)

    # Trimestres disponibles para el año seleccionado
    trimestre_disp = sorted(df[df["ANO4"] == anio]["TRIMESTRE"].unique())

    trimestre_nombres = {
        1: "primer trimestre",
        2: "segundo trimestre",
        3: "tercer trimestre",
        4: "cuarto trimestre"
    }

    with st.form("1.5.1"):
        trimestre = st.radio(
            "Seleccione el trimestre:",
            trimestre_disp,
            horizontal=True
        )
        submitted = st.form_submit_button("Mostrar gráfico")

    if submitted:
        st.markdown(
            f"Cantidad de personas desocupadas del año {anio}, {trimestre_nombres[trimestre]}"
        )

        # Calculo de datos
        df_resultado = empl.cantidad_desocupadas_estudio(df, anio, trimestre)

        # Mostrar gráfico
        st.bar_chart(
            data=df_resultado,
            x='NIVEL_ED',
            y='CANTIDAD'
        )


#-------------------------------------------------------------------------------------------------------
#1.5.2

#diccionario de aglomerados 
opciones_aglomerado = {'All': 'todo el país'}
opciones_aglomerado.update(get_aglomerados())


# Diccionario de aglomerados
opciones_aglomerado = {'All': 'todo el país'}
opciones_aglomerado.update(get_aglomerados())

with tab2:
    # Formulario
    with st.form("1.5.2"):
        option = st.selectbox(
            "Seleccione Aglomerado",
            opciones_aglomerado.keys(),
            format_func=lambda x: opciones_aglomerado[str(x)],
            index=0,
            placeholder="Todo el país"
        )
        submitted = st.form_submit_button("OK")

    # Lógica unificada
    if option == 'All':
        # Filtro para todo el país
        df_filtrado = df
    else:
        # Filtrado por aglomerado
        df_filtrado = df[df['AGLOMERADO'] == int(option)]

    # Calculo de tasa de desempleo
    df_tasa = empl.tasa_de_desempleo(df_filtrado)

    # Muestra de grafico
    st.pyplot(empl.graficar_tasa_desempleo(df_tasa, opciones_aglomerado[option]))


#--------------------------------------------------------------------------------------------------------           
#1.5.3

with tab3:
    # Formulario
    with st.form("1.5.3"):
        option = st.selectbox(
            "Seleccione Aglomerado",
            opciones_aglomerado.keys(),
            format_func=lambda x: opciones_aglomerado[str(x)],
            index=0,
            placeholder="Todo el país"
        )
        submitted = st.form_submit_button("OK")

    if option == 'All':
        # Filtro para todo el país
        df_filtrado = df
    else:
        # Filtrado por aglomerado
        df_filtrado = df[df['AGLOMERADO'] == int(option)]

    # Calculo de tasa de empleo
    df_tasa = empl.tasa_de_empleo(df_filtrado)

    # Muestra de grafico
    st.pyplot(empl.graficar_tasa_empleo(df_tasa, opciones_aglomerado[option]))


#--------------------------------------------------------------------------------------------------------           
#1.5.4

with tab4:

    #DF con el porcentaje de personas con empleo estatal, privado y de otro tipo.
    df_ocupacion = empl.porcentajes_ocupacion(df)

    #Cambia el codigo del aglomerado por el nombre.
    df_ocupacion = empl.cambiar_datos_aglomerados(df_ocupacion)

    st.subheader("Ocupacón",divider="gray")
    
    st.dataframe(
        df_ocupacion,
        hide_index=True,
        column_config={
            'AGLOMERADO': 'Aglomerado',
            'OCUPACION': 'Total de personas con ocupación',
            'ESTATAL': st.column_config.NumberColumn(format='%.2f%%'),
            'PRIVADO': st.column_config.NumberColumn(format='%.2f%%'),
            'OTROS': st.column_config.NumberColumn(format='%.2f%%'),
        }
    )


#--------------------------------------------------------------------------------------------------------
#1.5.5

with tab5:

    #DF de aglomerados con sus respectivas tasas de empleo y desempleo
    df_tasa_empleo_desempleo = empl.tasa_empleo_desempleo(df)

    #Se le agregan columnas de longiud y latitud
    df_tasa_empleo_desempleo = empl.coordenadas_aglomerado(df_tasa_empleo_desempleo,df_coordenadas)

    #Se compara las tasas y se agrega columna de color para empleo y desempleo
    df_tasa_empleo_desempleo = empl.comparar_tasas(df_tasa_empleo_desempleo)

    opcion = ["Tasa de empleo","Tasa de desempleo"]
    selection = st.pills("-", opcion, selection_mode="single",label_visibility="hidden")

    #Columnas para separar la descripción y el mapa
    descripcion,mapa= st.columns([0.5,0.5])

    if(selection == None):
        #Tasa de empleo
        df_tasa_empleo = df_tasa_empleo_desempleo[['AGLOMERADO','LON','LAT','COLOR_EMPLEO']].copy()

        with descripcion:
                with st.container():
                    col1,col2 = st.columns([0.8,0.2])
                    col1.subheader("Aumento en la tasa de empleo", divider="green")
                    col2.color_picker("Aumento en la tasa de empleo", "#00f900",label_visibility="collapsed")
                with st.container():
                    col3,col4 = st.columns([0.8,0.2])
                    col3.subheader("Disminución en la tasa de empleo", divider="red")
                    col4.color_picker("Disminución en la tasa de empleo", "#e50000",label_visibility="collapsed")

        mapa.map(df_tasa_empleo, color='COLOR_EMPLEO')
    else: 
        #Selección de tasa de empleo
        if (selection == "Tasa de empleo"):
            df_tasa_empleo = df_tasa_empleo_desempleo[['AGLOMERADO','LON','LAT','COLOR_EMPLEO']].copy()

            with descripcion:
                with st.container():
                    col1,col2 = st.columns([0.8,0.2])
                    col1.subheader("Aumento en la tasa de empleo", divider="green")
                    col2.color_picker("Aumento en la tasa de empleo", "#00f900",label_visibility="collapsed")
                with st.container():
                    col3,col4 = st.columns([0.8,0.2])
                    col3.subheader("Disminución en la tasa de empleo", divider="red")
                    col4.color_picker("Disminución en la tasa de empleo", "#e50000",label_visibility="collapsed")

            mapa.map(df_tasa_empleo, color='COLOR_EMPLEO')

        else:
            #Selección de tasa de desempleo
            df_tasa_desempleo = df_tasa_empleo_desempleo[['AGLOMERADO','LON','LAT','COLOR_DESEMPLEO']].copy() 
            
            with descripcion:
                with st.container():
                    col1,col2 = st.columns([0.8,0.2])
                    col1.subheader("Disminución en la tasa de desempleo", divider="green")
                    col2.color_picker("Disminución en la tasa de desempleo", "#00f900",label_visibility="collapsed")
                with st.container():
                    col3,col4 = st.columns([0.8,0.2])
                    col3.subheader("Aumento en la tasa de desempleo", divider="red")
                    col4.color_picker("Aumento en la tasa de desempleo", "#e50000",label_visibility="collapsed")

            mapa.map(df_tasa_desempleo, color='COLOR_DESEMPLEO')
