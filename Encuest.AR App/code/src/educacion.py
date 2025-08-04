import csv
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
archivo_individuos = BASE_DIR / "files" / "individuos_combinados.csv"
archivo_hogares = BASE_DIR / "files" / "hogares_combinados.csv"

from consultas import calcular_ranking_hogares, cargar_datos

def calcular_nivel_educativo(df,año):
    """
    Calcula la cantidad de personas por nivel educativo durante un año.
    Se considera solo la última aparición de cada persona dentro del año seleccionado, utilizando la
    combinación: CODUSU, NRO_HOGAR y COMPONENTE.
    
    Args: 
        df: dataset con los datos de individuos de la EPH.
        año (int): año para filtrar los datos.
        
    Returns:
        df: dataframe con la cantidad de personas por nivel educativo.
    
    """
    
    # Se filtra los datos para el año seleccionado
    df_año = df[df["ANO4"] == año]
    if df_año.empty:
        return st.warning('Se produjo un error')
    
    # Se ordena el df para dejar la última aparición primero
    df_año.sort_values(by=["CODUSU", "NRO_HOGAR", "COMPONENTE", "TRIMESTRE"], inplace=True)
    
    # Se eliminan duplicados, conservando solo la última aparición de cada persona en el año
    df_filtrado = df_año.drop_duplicates(subset=["CODUSU", "NRO_HOGAR", "COMPONENTE"], keep="last")
    
    # Se cuenta la cantidad de personas por nivel educativo
    resultado = df_filtrado.groupby("NIVEL_ED_str")["PONDERA"].sum().reset_index()
    
    # Se renombran las columnas
    resultado.columns = ["Nivel educativo", "Cantidad"]
    
    # Ordenar de mayor a menor
    resultado = resultado.sort_values(by="Cantidad", ascending=False)
    
    return resultado

# INCISO 1.6.1
def graficar_nivel_educativo(df):
    """
    Crea un gráfico de barras con la cantidad de personas por cada nivel educativo.

    Args:
        df: dataFrame con "Nivel educativo" y "Cantidad".

    Returns:
        fig: figura de Matplotlib.
    """
    # Se muestran sólo los niveles educativos para los cuales se presenta información.
    df = df[df["Nivel educativo"].str.lower() != "sin informacion"]
    
    fig, ax = plt.subplots(figsize=(8, 5))  

    # Se definen los colores
    colores = ["#4682B4","#40E0D0","#F08080","#FFB6C1","#FFE4B5","#9e9e9e"]
    
    # Se genera el gráfico de barras
    ax.bar(df["Nivel educativo"], df["Cantidad"], color=colores)

    # Se agrega el título del gráfico
    ax.set_title("Distribución de la Población según Nivel Educativo", fontsize=14, fontweight="bold")

    # Se agregan los nombres de los ejes
    ax.set_xlabel("Nivel educativo", fontsize=12, fontweight="bold")
    ax.set_ylabel("Cantidad de personas", fontsize=12, fontweight="bold")

    # Se giran 45° las etiquetas de nivel educativo para una mejor visualización
    ax.set_xticklabels(df["Nivel educativo"], rotation=45)

    # Se da formato al eje Y para mostrar intervalos de a 10mil, separación de miles
    ax.set_yticklabels([f"{int(x):,}".replace(",", ".") for x in ax.get_yticks()])

    # Se agregan las cantidades sobre las barras y se da formato a los números con separación de miles
    for i, valor in enumerate(df["Cantidad"]):
        ax.text(i, valor + 500, f"{valor:,}".replace(",", "."), ha='center', fontsize=10, fontweight="bold")

    return fig


# INCISO 1.6.2
def asignar_rango_etario(edad):
    """
    Asigna un rango etario según la edad.
        
    Args:
        edad (int): Edad de la persona.
        
    Returns:
        str: Rango etario correspondiente.
    """
    
    if pd.isna(edad):
        return None
    elif 20 <= edad < 30:
        return "20-30 años"
    elif 30 <= edad < 40:
        return "30-40 años"
    elif 40 <= edad < 50:
        return "40-50 años"
    elif 50 <= edad < 60:
        return "50-60 años"
    elif edad >= 60:
        return "Más de 60 años"
    else:
        return None


def calcular_nivel_educativo_por_rango(df):
    """
    Calcula el nivel educativo más común por rango etario ponderando.

    Args:
        df: Dataframe de individuos.

    Returns:
        df: DataFrame con el nivel educativo más común por grupo etario.
    """
    
    # Se crea una copia
    df_copia = df.copy()

    # Se eliminan posibles registros duplicados de individuo
    df_copia = df_copia.drop_duplicates(subset=["CODUSU", "NRO_HOGAR", "COMPONENTE"])

    # Se calcula la edad y se asigna al rango etario correspondiente
    # Se usa coerce para resolver errores que surgen por formato de fecha o valores nulos.
    df_copia["CH05"] = pd.to_datetime(df_copia["CH05"], errors="coerce")
    df_copia["Edad"] = pd.Timestamp.today().year - df_copia["CH05"].dt.year
    df_copia["Rango etario"] = df_copia["Edad"].apply(asignar_rango_etario)
    
    # Se filtra rangos válidos con subset para eliminar las filas que tengan valores nulos en rango y/o nivel_ed
    df_copia = df_copia.dropna(subset=["Rango etario", "NIVEL_ED_str"])
    
    # Se agrupa por rango etario y nivel educativo y se suma la ponderación
    df_ponderado = df_copia.groupby(["Rango etario", "NIVEL_ED_str"])["PONDERA"].sum().reset_index()
    
    # Se busca el nivel educativo con mayor ponderación en cada rango usando idxmax (porque mode() sólo mostraria frecuencia no ponderada) 
    nivel_mas_comun = df_ponderado.loc[df_ponderado.groupby("Rango etario")["PONDERA"].idxmax()]
    
    # Se usa drop=tru para eliminar el índice original
    nivel_mas_comun = nivel_mas_comun.reset_index(drop=True)
    
    return nivel_mas_comun


def visualizar_nivel_educativo_por_edad(df):
    """
    Genera un gráfico para visualizar el nivel educativo más común por grupo etario.
        
    Args:
        df: dataFrame con "Nivel educativo" y "Cantidad".

    Returns:
        fig: figura de Matplotlib.
    """
    
    if df.empty:
        st.warning("No hay datos para mostrar.")
        return
    
    df = df.copy()
    df["PONDERA_millones"] = df["PONDERA"] / 1_000_000
    
    fig, ax = plt.subplots(figsize=(8, 5))
    colores = ["#4682B4", "#40E0D0", "#F08080", "#FFB6C1", "#FFE4B5", "#9e9e9e"]
    ax.barh(df["Rango etario"], df["PONDERA_millones"], color=colores)
    ax.set_title("Nivel Educativo Más Común por Grupo Etario", fontsize=14, fontweight='bold')
    ax.set_xlabel("Frecuencia Ponderada (en millones)", fontsize=12)
    ax.set_ylabel("Rango Etario", fontsize=12)

    # Formato del eje X en millones
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{x:.1f}M"))

    # Se agregan etiquetas sobre las barras
    for i, valor in enumerate(df["PONDERA_millones"]):
            ax.text(valor + 0.1, i, f"{valor:.2f}M", va='center', fontsize=10, fontweight="bold")

    # Se agregan los niveles educativos al lado del eje
    for i, nivel in enumerate(df["NIVEL_ED_str"]):
        ax.text(0, i, nivel, va='center', ha='left', fontsize=10, fontstyle='italic', color="#555555")

    fig.tight_layout()
    return fig

# INCISO 1.6.3
@st.cache_data
def obtener_datos():
    """
    Carga los datos de individuos y hogares solo una vez y los almacena en session_state.

    Returns:
        tuple: (pd.DataFrame, pd.DataFrame) - DataFrames de individuos y hogares.
    """
    if "df_individuos_2" not in st.session_state:
        st.session_state["df_individuos_2"] = pd.DataFrame(cargar_datos(archivo_individuos))
    
    if "df_hogares" not in st.session_state:
        st.session_state["df_hogares"] = pd.DataFrame(cargar_datos(archivo_hogares))
    
    return st.session_state["df_individuos_2"], st.session_state["df_hogares"]


@st.cache_data
def obtener_ranking_csv(df_individuos, df_hogares):
    """
    Genera el ranking de hogares utilizando los DataFrames de individuos y hogares ya cargados,
    y devuelve el archivo CSV del ranking junto con la lista de resultados.

    Args:
        df_individuos (pd.DataFrame): DataFrame de pandas con los datos de individuos ya cargados.
        df_hogares (pd.DataFrame): DataFrame de pandas con los datos de hogares ya cargados.

    Returns:
        Una tupla con dos elementos:
            - archivo_csv (BytesIO o similar): Archivo CSV generado con el ranking.
            - ranking (list): Lista con el ranking de hogares calculado.
            Si ocurre un error al cargar los datos, devuelve (None, []).
    """
    if df_individuos is None or df_hogares is None:
        st.error("Error: No se pudieron cargar los datos para generar el ranking.")
        return None, []
    
    ranking = calcular_ranking_hogares(df_hogares.to_dict(orient='records'), 
                                       df_individuos.to_dict(orient='records'))
    
    archivo_csv = exportar_ranking_csv(ranking)
    
    return archivo_csv, ranking


def exportar_ranking_csv(ranking, nombre_archivo="ranking_aglomerados.csv"):
    """
    Exporta el ranking de aglomerados a un archivo CSV.

    Args:
        ranking (list[dict]): Lista de diccionarios con el ranking de aglomerados y sus porcentajes.
        nombre_archivo (str): Nombre del archivo CSV de salida. Por defecto 'ranking_aglomerados.csv'.

    Returns:
        str: Ruta del archivo CSV generado.
    """
    ruta_archivo = BASE_DIR / nombre_archivo
    with open(ruta_archivo, mode='w', encoding='utf-8-sig', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=['Ranking', 'Aglomerado', 'Porcentaje'])
        writer.writeheader()
        writer.writerows(ranking)

    return str(ruta_archivo)


def generar_mapa_aglomerados(ranking, df_coordenadas):
    """
    Devuelve un DataFrame con columnas 'latitude' y 'longitude', apto para st.map().

    Args:
        ranking (list): lista con los 5 aglomerados y sus porcentajes.
        df_coordenadas (DataFrame): coordenadas de todos los aglomerados.

    Returns:
        DataFrame: columnas 'latitude', 'longitude', 'Aglomerado', 'Porcentaje'
    """
    if df_coordenadas is None or df_coordenadas.empty:
        return pd.DataFrame(columns=["latitude", "longitude", "Aglomerado", "Porcentaje"])

    # Se convierte JSON a DataFrame
    df_coordenadas = pd.DataFrame.from_dict(df_coordenadas.to_dict(), orient="index")
    df_coordenadas.rename(columns={"nombre": "Aglomerado", "coordenadas": "Coordenadas"}, inplace=True)

    # Se renombran coordenadas
    df_coordenadas["latitude"] = df_coordenadas["Coordenadas"].apply(lambda x: x[0])
    df_coordenadas["longitude"] = df_coordenadas["Coordenadas"].apply(lambda x: x[1])
    df_coordenadas.drop(columns=["Coordenadas"], inplace=True)

    # Filtra top 5
    aglomerados_top5 = [item["Aglomerado"] for item in ranking]
    df_top5 = df_coordenadas[df_coordenadas["Aglomerado"].isin(aglomerados_top5)].copy()

    # Agrega porcentaje
    porcentaje_dict = {item["Aglomerado"]: item["Porcentaje"] for item in ranking}
    df_top5["Porcentaje"] = df_top5["Aglomerado"].map(porcentaje_dict)
    
    return df_top5



# INCISO 1.6.4
@st.cache_data
def calcular_alfabetizacion(df):
    """
    Calcula el porcentaje de alfabetización (capaces e incapaces de leer) por año, para personas mayores a 6 años.

    Args:
        df (pd.DataFrame): dataFrame de individuos.

    Returns:
        pd.DataFrame: df con columnas 'Año', 'Capaces (%)' e 'Incapaces (%)'.
    """
    df_sin_duplicados = df.drop_duplicates(
        subset=['ANO4', 'CODUSU', 'NRO_HOGAR', 'COMPONENTE'], 
        keep='first'
    ).copy()    
    
    # Se filra las personas mayores a 6 años    
    df_filtrado = df_sin_duplicados[df_sin_duplicados['CH06'] > 6].copy()
    
    resultados = []
    
    for año in sorted(df_filtrado['ANO4'].unique()):
        datos_año = df_filtrado[df_filtrado['ANO4'] == año]
        
        # Total ponderado por año
        total_pondera = datos_año['PONDERA'].sum()
        
        if total_pondera > 0:
            # Se suma la ponderación de capaces
            capaces_pondera = datos_año[datos_año['CH09'] == '1']['PONDERA'].sum()
            
            # Se suma la ponderación de incapaces
            incapaces_pondera = datos_año[datos_año['CH09'] == '2']['PONDERA'].sum()
            
            # Se calculan los porcentajes
            pct_capaces = (capaces_pondera / total_pondera) * 100
            pct_incapaces = (incapaces_pondera / total_pondera) * 100
            
            resultados.append({
                "Año": año,
                "Capaces (%)": pct_capaces,
                "Incapaces (%)": pct_incapaces
            })
    
    # Se convierte a DataFrame
    df_resultado = pd.DataFrame(resultados)
    df_resultado = df_resultado.sort_values('Año').reset_index(drop=True)
    
    return df_resultado


def graficar_alfabetizacion(df):
    """
    Genera un gráfico de líneas con la evolución de la alfabetización año tras año.

    Args:
        df (pd.DataFrame or None): DataFrame con columnas 'Año', 'Capaces (%)' e 'Incapaces (%)'.

    Returns:
        fig: Figura de Matplotlib lista para mostrar en Streamlit.
    """
    if df is None or df.empty:
        st.warning("No hay datos de alfabetización para mostrar.")
        return None

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(df["Año"], df["Capaces (%)"], marker="o", label="Capaces")
    ax.plot(df["Año"], df["Incapaces (%)"], marker="o", label="Incapaces", linestyle="dashed")

    ax.set_title("Evolución de la alfabetización", fontsize=14, fontweight="bold")
    ax.set_xlabel("Año")
    ax.set_ylabel("Porcentaje (%)")
    
    # Configurar el eje X para mostrar solo años enteros
    ax.set_xticks(df["Año"])
    ax.set_xticklabels(df["Año"].astype(int))
    
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    return fig