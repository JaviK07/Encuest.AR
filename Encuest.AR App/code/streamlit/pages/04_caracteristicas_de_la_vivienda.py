import streamlit as st
import sys
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent.parent

sys.path.append(str(BASE_DIR /"src"))

import viviendas as viv
import consultas as con

st.title("Características de la vivienda")

st.markdown("---")

df_hogares = viv.cargar_datos_hogares()

if df_hogares is not None:
    años = ['Todos'] + sorted(df_hogares['ANO4'].dropna().unique().astype(str).tolist())

    st.subheader("Selección de período a visualizar")
    año_seleccionado = st.selectbox("Seleccione un año:", años)

    año = None if año_seleccionado == 'Todos' else int(año_seleccionado)
    
    # Se hace un sólo procesamiento para todas las funciones
    df_procesado = viv.procesar_datos(df_hogares, año, convertir_aglomerados=True)
    
    # Procesamiento para función de tenencia que usa código de aglomerado
    df_procesado_sin_conversion = viv.procesar_datos(df_hogares, año, convertir_aglomerados=False)
    
    st.markdown("---")
  
else:
    st.error("No se pudieron cargar los datos")
    st.stop()

# Cargo al inicio para mejorar tiempos de ejecución
total_viviendas = viv.contar_viviendas(df_procesado)
material_pisos = viv.grafico_material_pisos(df_procesado)
proporcion_banio = viv.calcular_proporcion_banio_hogar(df_procesado)
habitabilidad = viv.calcular_porcentaje_habitabilidad(df_procesado)

tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "Total viviendas",
    "Tipos", 
    "Material",
    "Sanitarios",
    "Tenencia",
    "Ubicación",
    "Habitabilidad"
])


with tab1:
    subtitulo = (
        f"Viviendas encuestadas en el año {año}" 
        if año
        else "Viviendas encuestadas (Todos los años)"
    )
    st.subheader(subtitulo)

    st.metric (
        label="Cantidad de viviendas",
        value=f"{total_viviendas:,}".replace(",", ".")
    )

with tab2:
    grafico_hogar = viv.grafico_tipo_hogar(df_procesado, año)
    st.pyplot(grafico_hogar) 
    
with tab3:
    subtitulo = (
        f"Material de pisos predominante en el año {año}:"
        if año 
        else "Material de pisos predominante (todos los años)"
    )
    st.subheader(subtitulo)
    st.dataframe(material_pisos)
    
with tab4:
    subtitulo = (
        f"Proporción de viviendas que disponen de baño dentro del hogar en el año {año}" 
        if año 
        else "Proporción de viviendas que disponen de baño dentro del hogar para todos los años"
    )
    st.subheader(subtitulo)
    st.dataframe(proporcion_banio)
    
with tab5:
    st.subheader(
        f"Evolución del régimen de tenencia en el año {año}"
        if año else "Evolución del régimen de tenencia (todos los años)"
    )

    # Agrupo el filtrado dentro de un container
    with st.container():
        aglomerados_dic = con.get_aglomerados()
        nombre_aglomerado = st.selectbox("Seleccione un aglomerado", list(aglomerados_dic.values()))
        codigo_aglomerado = int([k for k, v in aglomerados_dic.items() if v == nombre_aglomerado][0])
        
        opciones_tenencia = [
            'Propietario de la vivienda y el terreno',
            'Propietario de la vivienda solamente',
            'Inquilino/arrendatario de la vivienda',
            'Ocupante por pago de impuestos/expensas',
            'Ocupante en relación de dependencia',
            'Ocupante gratuito (con permiso)',
            'Ocupante de hecho (sin permiso)',
            'Está en sucesión'
        ]

        st.text("Para seleccionar uno o varios tipos de tenencia, deshabilite el checkbox 'Seleccionar todos'")
        todos = st.checkbox("Seleccionar todos", value=True)

        tipos_tenencia = (
            opciones_tenencia if todos else st.multiselect(
                "Seleccione uno o más tipos de tenencia", 
                opciones_tenencia, 
                default=opciones_tenencia
            )
        )

    if tipos_tenencia:
        df_agrupado = viv.calcular_evolucion_tenencia(df_procesado_sin_conversion, codigo_aglomerado, tipos_tenencia)
        fig = viv.graficar_tenencia(df_agrupado)
        st.plotly_chart(fig, use_container_width=True)
        
    else:
        st.warning("Por favor seleccione al menos un tipo de tenencia")

    
with tab6:
    st.subheader(
        f"Cantidad y porcentaje de viviendas en villas de emergencia por aglomerado en el año {año}:"
        if año 
        else "Cantidad y porcentaje de viviendas en villas de emergencia por aglomerado para todos los años"
    )
    st.table(viv.calcular_viviendas_en_villas_emergencia(df_procesado))
    
with tab7:
    st.subheader(
        f"Porcentaje y cantidad de viviendas según condición de habitabilidad en el año {año}:"
        if año
        else "Porcentaje y cantidad de viviendas según condición de habitabilidad para todos los años"
    )

    # Mostrar DataFrame en formato compacto (una fila por aglomerado)
    st.dataframe(habitabilidad, use_container_width=True)

    # Preparar CSV de descarga
    csv = habitabilidad.to_csv(index=False, encoding="utf-8-sig")

    nombre_archivo = (
        f"habitabilidad_aglomerado_{año}.csv"
        if año
        else "habitabilidad_aglomerado_todos_los_anios.csv"
    )

    st.download_button(
        label="Descargar CSV",
        data=csv,
        file_name=nombre_archivo,
        mime="text/csv"
    )
