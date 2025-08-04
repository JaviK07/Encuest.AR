import matplotlib.pyplot as plt
import plotly.express as px
import pandas as pd
import streamlit as st
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
archivo_hogares = BASE_DIR / "files" / "hogares_combinados.csv"

from consultas import get_aglomerados
from carga_df import cargar_dataframe

@st.cache_data
def cargar_datos_hogares():
    """
    Carga el dataset de hogares con manejo de errores.

    Returns:
        pd.DataFrame or None: dataFrame con los datos de hogares si la carga es exitosa,
            None si ocurre algún error.
    """
    # Utilizo cargar_dataframe pasandole un diccionario vacpio
    df = cargar_dataframe(archivo_hogares, {})
    
    if df is None:
        st.error("No se pudieron cargar los datos de hogares")
        return None
    
    return df


def procesar_datos(df, año=None, convertir_aglomerados=True):
    """
    Función auxiliar que hace el procesamiento general filtrando por año y 
    realizando la conversión de códigos de aglomerado (opcional).
    
    Args:
        df (pd.DataFrame): dataFrame original de hogares
        año (int or None): año a filtrar. Si es None, no filtra por año
        convertir_aglomerados (bool): Si es True, convierte códigos a nombres de aglomerados
    
    Returns:
        pd.DataFrame: DataFrame procesado
    """
    # Se crea una copia para no modificar el original
    df_procesado = df.copy()
    
    # Se filtra por el año, si se especifica
    if año is not None:
        df_procesado = df_procesado[df_procesado["ANO4"] == año]
    
    # Se convierte los códigos de aglomerado si se solicita
    if convertir_aglomerados:
        df_procesado["AGLOMERADO"] = df_procesado["AGLOMERADO"].astype(str).replace(get_aglomerados())
    
    return df_procesado


# INCISO 1.4.1

def contar_viviendas(df_procesado):
    """
    Cuenta la cantidad de viviendas encuestadas en un año específico. Cuenta CODUSU únicos.

    Args:
        df_procesado (pd.DataFrame): dataFrame de hogares.

    Returns:
        int: Cantidad de viviendas únicas (por CODUSU).
    """
    # Se cuenta los valores únicos de CODUSU (vivienda) usando .nunique
    # No se usa NRO_HOGAR ya que identifica el hogar dentro de la vivienda.
    return df_procesado['CODUSU'].nunique()


# INCISO 1.4.2

def grafico_tipo_hogar(df_procesado,año=None):
    """
    Genera un gráfico de torta con la distribución de hogares según su tipo, 
    utilizando valores ponderados.

    Args:
        df_procesado (pd.DataFrame): dataFrame que contiene la información de hogares.
        año (int or None, optional): año específico para filtrar los datos. Si es None,
            se incluyen todos los años.

    Returns:
        matplotlib.figure: Figura de matplotlib.
    """
    
    # Se usa groupby para agrupar por TIPO_HOGAR
    # ['PONDERA'].sum() suma los valores de pondera
    hogares_por_tipo = df_procesado.groupby('TIPO_HOGAR')['PONDERA'].sum()
    
    # index extrae los nombres de los tipos de hogar que luego se muestran en el gráfico
    labels =hogares_por_tipo.index

    colores = ["#4C72B0", "#55A868", "#C44E52", "#8172B3"]
    
    fig, ax = plt.subplots(figsize=(10, 8))
    ax.pie(
        hogares_por_tipo.values, 
        labels=labels,
        colors=colores[:len(labels)],
        autopct='%1.1f%%',
        startangle=90
    )
    
    title= (
        f"Distribución de hogares por tipo en {año}"
        if año
        else "Distribución de hogares por tipo (todos los años)"
        )
    ax.set_title(title)
    
    return fig


# INCISO 1.4.3

def refactorizar_material_piso(valor):
    """
    Convierte el código numérico de la columna IV3 a una categoría descriptiva.
    
    Args:
        valor (int): Código del material de piso (1, 2, 3).
        
    Returns:
        str: Nombre del material u "Otro" si el valor no es válido.
    """
    if valor == 1:
        return 'Mosaico/Baldosa/Madera/Cerámica/Alfombra'
    elif valor == 2:
        return 'Cemento/Ladrillo fijo'
    elif valor == 3:
        return 'Ladrillo suelto/Tierra'
    elif valor == 4:
        return 'Otro'
    else:
        return 'Sin especificación'


def grafico_material_pisos(df_procesado):
    """
    Calcula el material predominante en pisos por aglomerado. 
    
    
    Args:
        df (pd.DataFrame): dataframe de hogares.
 
    Returns:
        df (pd.DataFrame): dataFrame con material predominante por aglomerado.
    """
    
    # Refactorización de material de pisos usando la función auxiliar
    df_procesado["Material"] = df_procesado["IV3"].apply(refactorizar_material_piso)

    # AgruparSe agrupa por aglomerado y material de pisos, sumando la ponderación
    df_agrupado = df_procesado.groupby(["AGLOMERADO", "Material"])["PONDERA"].sum().reset_index()

    # Calculo del total ponderado de hogares por aglomerado
    total_hogares_por_aglomerado = df_procesado.groupby("AGLOMERADO")["PONDERA"].sum()

    # Se busca el material predominante en cada aglomerado
    maximo = df_agrupado.groupby("AGLOMERADO")["PONDERA"].idxmax()
    df_pisos_predominante = df_agrupado.loc[maximo].reset_index(drop=True)

    # Calculo del porcentaje sobre el total
    df_pisos_predominante["Porcentaje"] = (
        df_pisos_predominante["PONDERA"] / df_pisos_predominante["AGLOMERADO"].map(
            total_hogares_por_aglomerado) * 100
    ).round(2).astype(str) + "%"

    # Se retorna el df renombrando temporalmente los encabezados para una mejor visualización
    return df_pisos_predominante.rename(columns={"PONDERA": "Cantidad","AGLOMERADO": "Aglomerado"})


# INCISO 1.4.4
def parseo_ubicacion_banio(valor):
    """
    Convierte el código numérico de la columna IV9 a una categoría descriptiva.
    
    Args:
        valor (int): Código de ubicación del baño (1, 2, 3).
        
    Returns:
        str: Descripción de la ubicación del baño.
    """
    if valor == 1:
        return 'Dentro de la vivienda'
    elif valor == 2:
        return 'Fuera de la vivienda, pero dentro del terreno'
    elif valor == 3:
        return 'Fuera del terreno'
    else:
        return 'Sin especificación'
    

def calcular_proporcion_banio_hogar(df_procesado):
    """
    Calcula la proporción de viviendas con baño dentro del hogar por aglomerado.

    Args:
        df (pd.DataFrame): dataFrame de hogares.
   
    Returns:
        pd.DataFrame: dataFrame con la proporción de viviendas con baño dentro por aglomerado.
    """
        
    # Se filtra registros válidos, sin valores nulos en IV9
    df_limpio = df_procesado.dropna(subset=['IV9'])
    
    total = df_limpio.groupby("AGLOMERADO")["PONDERA"].sum()
    banio_dentro = df_limpio[df_limpio["IV9"] == 1].groupby("AGLOMERADO")["PONDERA"].sum()

    proporcion = (banio_dentro / total * 100)

    return pd.DataFrame({
        "Aglomerado": proporcion.index,
        "Total Hogares": total[proporcion.index].values,
        "Hogares con Baño Dentro": banio_dentro.reindex(proporcion.index, fill_value=0).values,
        "Porcentaje": proporcion.values.round(2).astype(str) + "%"
    })


# INCISO 1.4.5
def refactorizar_regimen_tenencia(valor):
    """
    Convierte el código numérico de la columna II7 a una categoría descriptiva.
    
    Args:
        valor (int): Código del régimen de tenencia (de 1 a 8).
        
    Returns:
        str: descripción del régimen de tenencia.
    """
    if valor == 1:
        return 'Propietario de la vivienda y el terreno'
    elif valor == 2:
        return 'Propietario de la vivienda solamente'
    elif valor == 3:
        return 'Inquilino/arrendatario de la vivienda'
    elif valor == 4:
        return 'Ocupante por pago de impuestos/expensas'
    elif valor == 5:
        return 'Ocupante en relación de dependencia'
    elif valor == 6:
        return 'Ocupante gratuito (con permiso)'
    elif valor == 7:
        return 'Ocupante de hecho (sin permiso)'
    elif valor == 8:
        return 'Está en sucesión'
    else:
        return 'Sin especificación'
    
       
def calcular_evolucion_tenencia(df_procesado, aglomerado_codigo, tipos_tenencia):
    """
    Calcula la evolución del régimen de tenencia de viviendas en un aglomerado 
    específico.
    
    Retorna un DataFrame en formato largo con los porcentajes trimestrales 
    para los tipos de tenencia seleccionados.

    Args:
        df_procesado (pd.DataFrame): DataFrame de hogares.
        aglomerado_codigo (int): Código del aglomerado a filtrar.
        tipos_tenencia (list of str): Lista de descripciones de tenencia.
        
    Returns:
        pd.DataFrame: DataFrame con tipos de tenencia por periodo.
    """
    df_filtrado = df_procesado[df_procesado["AGLOMERADO"] == aglomerado_codigo]

    # Se eliminan filas que tienen valores nulos en la columna 'II7'
    df_filtrado = df_filtrado.dropna(subset=["II7"])
    
    # Se aplica la función que convierte el código numérico 'II7' en su descripción
    df_filtrado["Regimen_Tenencia"] = df_filtrado["II7"].apply(refactorizar_regimen_tenencia)
    
    # Se crea una nueva columna 'Periodo' combinando año y trimestre en formato "YYYY-TN"
    df_filtrado["Periodo"] = df_filtrado["ANO4"].astype(str) + "-T" + df_filtrado["TRIMESTRE"].astype(str)

    # Se calcula la suma total de ponderaciones por cada período
    total_por_periodo = df_filtrado.groupby("Periodo")["PONDERA"].sum().reset_index()
    
    # Se renombra la columna de la suma total para no confundirla al hacer merge
    total_por_periodo.columns = ["Periodo", "Total"]

    # Se filtra el df para conservar solo las filas con los tipos de tenencia
    df_filtrado = df_filtrado[df_filtrado["Regimen_Tenencia"].isin(tipos_tenencia)]
    
    # Se agrupa por período y tipo de tenencia, sumando las ponderaciones
    df_agrupado = df_filtrado.groupby(["Periodo", "Regimen_Tenencia"])["PONDERA"].sum().reset_index()

    # Combinación del df agrupado con el total general por período
    df_agrupado = df_agrupado.merge(total_por_periodo, on="Periodo")
    
    # Calculo del porcentaje respecto al total ponderado del período
    df_agrupado["Porcentaje"] = (df_agrupado["PONDERA"] / df_agrupado["Total"]) * 100

    return df_agrupado



def graficar_tenencia(df_agrupado):
    """
    Genera un gráfico de líneas que muestra la evolución del 
    régimen de tenencia de las viviendas, por tipo, a lo largo de 
    distintos trimestres.
    Args:
        df_agrupado (pd.DataFrame): dataFrame con columnas 'Periodo', 'Regimen_Tenencia',
            'Porcentaje' y 'PONDERA'.

    Returns:
        plotly.graph_objs._figure: Objeto de figura de Plotly.
    """
    fig = px.line(
        df_agrupado,
        x="Periodo",
        y="Porcentaje",
        color="Regimen_Tenencia",
        markers=True,
        labels={
            "Periodo": "Trimestre",
            "Porcentaje": "Porcentaje (%)",
            "Regimen_Tenencia": "Tipo de Tenencia"
        },
        title="Evolución del Régimen de Tenencia de Vivienda"
    )
    fig.update_layout(
        xaxis=dict(tickangle=-45),
        legend_title_text='Tipo de Tenencia',
        hovermode="x unified",
        template="simple_white"
    )
    return fig


# INCISO 1.4.6
def calcular_viviendas_en_villas_emergencia(df_procesado):
    """"
        Calcula la cantidad y porcentaje de viviendas que se encuentran en villas de emergencia, 
        para cada aglomerado.

        Args:
            df_procesado (pd.DataFrame): dataFrame de hogares.
        
        Returns:
            pd.DataFrame: dataFrame con la cantidad y porcentaje de viviendas en villas de emergencia.
        
    """
    
    # Se filtra solo  las filas con valores válidos en IV12_3
    df_valido = df_procesado[df_procesado["IV12_3"].isin([1, 2])]

    # Se calcula el total de viviendas por aglomerado
    total_viviendas = df_valido.groupby("AGLOMERADO")["PONDERA"].sum()

    # Se calcula la cantidad de viviendas en villas de emergencia
    cant_villa = df_valido[df_valido["IV12_3"] == 1].groupby("AGLOMERADO")["PONDERA"].sum()

    # Se unifica los dos resultados anteriores en un solo DataFrame
    df_resultado = pd.DataFrame({
        "Cantidad": cant_villa,
        "Total": total_viviendas
    }).fillna(0)

    # Se calcula el porcentaje. Se usa .astype para poder darle formato a str y concatenar "%"
    df_resultado["Porcentaje"] = (
        df_resultado["Cantidad"] / df_resultado["Total"] * 100).round(2).astype(str) + "%"
    
    # Se ordena en forma decreciente por cantidad
    df_resultado = df_resultado.sort_values(by="Cantidad", ascending=False).reset_index()
    
    # Se le da formato a la cantidad
    df_resultado["Cantidad"] = df_resultado["Cantidad"].apply(lambda x: f"{int(x):,}".replace(",", "."))

    # Se elimina la columna total para no mostrarla en la tabla
    df_resultado = df_resultado[["AGLOMERADO", "Cantidad", "Porcentaje"]]

    return df_resultado.rename(columns={"AGLOMERADO": "Aglomerado"})


# INCISO 1.4.7
def calcular_porcentaje_habitabilidad(df_procesado):
    """
    Calcula el porcentaje y cantidad de viviendas según la condición de habitabilidad,
    mostrando una sola fila por aglomerado.

    Args:
        df_procesado (pd.DataFrame): DataFrame de hogares.
        
    Returns:
        pd.DataFrame: DataFrame con una fila por aglomerado y columnas de porcentaje y cantidad por condición.
    """
    
    # Agrupar por aglomerado y condición, sumando ponderador
    df_agrupado = df_procesado.groupby(["AGLOMERADO", "CONDICION_DE_HABITABILIDAD"])["PONDERA"].sum().reset_index(name="Cantidad")

    # Calcular totales por aglomerado
    total_por_aglomerado = df_procesado.groupby("AGLOMERADO")["PONDERA"].sum().reset_index(name="Total")

    # Merge para calcular porcentaje
    df_agrupado = df_agrupado.merge(total_por_aglomerado, on="AGLOMERADO")
    df_agrupado["Porcentaje"] = (df_agrupado["Cantidad"] / df_agrupado["Total"] * 100).round(2)

    # Pivotear para obtener una fila por aglomerado
    df_pivot = df_agrupado.pivot_table(
        index="AGLOMERADO",
        columns="CONDICION_DE_HABITABILIDAD",
        values=["Porcentaje", "Cantidad"],
        fill_value=0
    )

    # Renombrar columnas para claridad
    df_pivot.columns = [f"{col[1]} ({col[0]})" for col in df_pivot.columns]
    df_pivot = df_pivot.reset_index()

    # Ordenar columnas: AGLOMERADO primero
    cols = ["AGLOMERADO"] + sorted([c for c in df_pivot.columns if c != "AGLOMERADO"])
    return df_pivot[cols]