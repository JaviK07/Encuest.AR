import pandas as pd
from pathlib import Path
from consultas import get_aglomerados
from carga_df import cargar_dataframe
import streamlit as st

# imports para utilizar mapa
import json

BASE_DIR = Path(__file__).resolve().parent.parent
archivo_individuos = BASE_DIR / "files" / "individuos_combinados.csv"

columnas_a_convertir = {
    "ANO4": int,
    "TRIMESTRE": int,
    "CH06": int,
    "PONDERA": int,
    "AGLOMERADO": int
}

DF_INDIVIDUOS = cargar_dataframe(archivo_individuos, columnas_a_convertir)


def validar_anio_disponible(df, anio):
    """
    Verifica si el año ingresado se encuentra dentro de los disponibles en el dataset.

    Args:
        df (pd.DataFrame): Dataset con la columna 'ANO4'.
        anio (int): Año a validar.

    Returns:
        bool: True si el año está en el dataset, False si no.
    """
    anios_disponibles = df["ANO4"].unique()
    return anio in anios_disponibles

# --------------------------------------------------------- P3 - 1.3.1 ---------------------------------------------------------

def distribucion_poblacion_por_grupo_edad(anio, trimestre):
    """
    Calcula la distribución de la población por grupo etario (en intervalos de 10 años) y sexo
    para un año y trimestre determinados, utilizando ponderadores de la EPH.

    Args:
        anio (int): Año a filtrar en el conjunto de datos de individuos.
        trimestre (int): Trimestre a filtrar en el conjunto de datos de individuos.

    Returns:
        dict: Diccionario donde cada clave es una tupla con el formato (grupo_etario, sexo),
              y cada valor es un número flotante que representa la suma ponderada de la población
              en ese grupo etario y sexo. Devuelve un diccionario vacío en caso de error.
    """

    try:
        df = DF_INDIVIDUOS

        if df is None:
            raise ValueError("No se pudo cargar el dataset de individuos.")

        if not validar_anio_disponible(df, anio):
            raise ValueError(f"El año {anio} no se encuentra entre los disponibles en el dataset.")

        dict_poblacion = {}
        edades = [(0, 9), (10, 19), (20, 29), (30, 39), (40, 49),
                  (50, 59), (60, 69), (70, 79), (80, 89), (90, 99)]

        for row_index, f in df.iterrows(): #row index no se va a usar. es el indice de la fila (no interesa)
            if f['ANO4'] == anio and f['TRIMESTRE'] == trimestre:
                edad = f["CH06"]
                ponderador = f["PONDERA"]
                sexo = f.get("CH04_str", "desconocido")  # por si falta

                for e in edades:
                    if e[0] <= edad <= e[1]:
                        clave = (f"{e[0]}-{e[1]}", sexo)
                        dict_poblacion[clave] = dict_poblacion.get(clave, 0) + ponderador

        return dict_poblacion

    except ValueError as ve:
        print(f"Error de validación: {ve}")
        return {}
    except KeyError as ke:
        print(f"Falta una columna necesaria: {ke}")
        return {}
    except Exception as e:
        print(f"Error inesperado: {e}")
        return {}


# ------------------------------------------------------------------------------------------------------------------------------
# --------------------------------------------------------- P3 - 1.3.2 ---------------------------------------------------------

def validar_ultimo_trimestre_anio(df):
    """
    Devuelve el año y trimestre más recientes presentes en el DataFrame de individuos.

    Args:
        df (DataFrame): DataFrame de pandas con la información de individuos.

    Returns:
        tuple: Una tupla con el formato (año, trimestre) que representa el año y trimestre más actual.
               Si el DataFrame es None, retorna (None, None).
    """
    if df is None:
        return None, None

    anio_mas_nuevo = df["ANO4"].max()
    trimestre_mas_nuevo = df[df["ANO4"] == anio_mas_nuevo]["TRIMESTRE"].max()

    return anio_mas_nuevo, trimestre_mas_nuevo

@st.cache_data
def edad_promedio_ultimo_dataset():
    """
    Calcula la edad promedio ponderada por aglomerado para el año y trimestre más recientes.

    Filtra el dataset según el último relevamiento disponible y calcula la media ponderada de edad
    usando la variable 'PONDERA'.

    Returns:
        dict: Diccionario {aglomerado: edad_promedio}, redondeada a un decimal.
    """
    df_individuos = DF_INDIVIDUOS

    if df_individuos is None:
        return {}

    tupla_anio_trimestre = validar_ultimo_trimestre_anio(df_individuos)
    if tupla_anio_trimestre == (None, None):
        return {}

    anio, trimestre = tupla_anio_trimestre
    aglomerados = df_individuos["AGLOMERADO"].unique()
    
    promedio_por_aglomerado = {}

    for a in aglomerados:
        filtro = (
            (df_individuos["AGLOMERADO"] == a) & (df_individuos["ANO4"] == anio) & (df_individuos["TRIMESTRE"] == trimestre)
            )

        df_filtrado = df_individuos[filtro]

        if len(df_filtrado) > 0:
            edades = df_filtrado["CH06"]
            ponderador = df_filtrado["PONDERA"]
            suma_ponderada = (edades * ponderador).sum()
            suma_ponderador = ponderador.sum()

            if suma_ponderador > 0:
                promedio = suma_ponderada / suma_ponderador
                promedio_por_aglomerado[a] = round(promedio, 1)

    return promedio_por_aglomerado

# ------------------------------------------------------------------------------------------------------------------------------
# --------------------------------------------------------- P3 - 1.3.3 ---------------------------------------------------------
@st.cache_data
def evolucion_dependencia_demografica(df, aglomerado):
    """
    Calcula la evolución de la dependencia demográfica para un aglomerado a lo largo del tiempo.

    Dependencia demográfica = ((población de 0 a 14 años + 65 o más) / población entre 15 y 64 años) * 100

    Args:
        df (pd.DataFrame): Dataset completo de individuos.
        aglomerado (str): Código del aglomerado seleccionado (como string).

    Returns:
        pd.DataFrame: Tabla con columnas [AÑO, TRIMESTRE, Periodo, Dependencia] ordenada por tiempo.
    """
    try:
        # Convertir columna y valor de filtro a string para evitar problemas de tipo
        df_aglo = df[df["AGLOMERADO"].astype(str) == str(aglomerado)]

        registros = []
        agrupado = df_aglo.groupby(["ANO4", "TRIMESTRE"])

        for clave, grupo in agrupado:
            anio, trimestre = clave
            menores = grupo[grupo["CH06"] <= 14]["PONDERA"].sum()
            mayores = grupo[grupo["CH06"] >= 65]["PONDERA"].sum()
            activos = grupo[(grupo["CH06"] >= 15) & (grupo["CH06"] <= 64)]["PONDERA"].sum()

            if activos > 0:
                dependencia = ((menores + mayores) / activos) * 100
                registros.append({
                    "AÑO": anio,
                    "TRIMESTRE": trimestre,
                    "Periodo": f"{anio}-T{trimestre}",
                    "Dependencia": round(dependencia, 2)
                })

        return pd.DataFrame(registros).sort_values(by=["AÑO", "TRIMESTRE"])

    except Exception as e:
        print(f"Error en el cálculo de dependencia: {e}")
        return pd.DataFrame()


def obtener_coordenada_aglomerado(codigo, path_json):
    """
    Devuelve la coordenada [lat, lon] del aglomerado a partir de su código.

    Args:
        codigo (str or int): Código del aglomerado.
        path_json (Path): Ruta al archivo JSON con coordenadas.

    Returns:
        list or None: Lista [lat, lon] si se encuentra, o None.
    """
    try:
        codigo_str = str(codigo).zfill(2)  # asegura formato '02', '03', etc.
        with open(path_json, encoding="utf-8") as f:
            coords = json.load(f)
        return coords.get(codigo_str, {}).get("coordenadas", None)
    except Exception as e:
        print(f"Error al leer coordenadas: {e}")
        return None


# ------------------------------------------------------------------------------------------------------------------------------
# --------------------------------------------------------- P3 - 1.3.4 ---------------------------------------------------------
@st.cache_data
def anio_trimestre_media_y_mediana(df):
    """
    Calcula la media y la mediana de edad de la población para cada combinación de año y trimestre.

    Args:
        df (pd.DataFrame): Dataset completo de individuos.

    Returns:
        pd.DataFrame: Tabla con columnas [AÑO, TRIMESTRE, Edad Media, Edad Mediana], ordenada cronológicamente.
    """
    try:
        # Agrupar por año y trimestre
        agrupado = df.groupby(["ANO4", "TRIMESTRE"])

        registros = []

        for clave, grupo in agrupado:
            anio, trimestre = clave
            media = grupo["CH06"].mean()
            mediana = grupo["CH06"].median()

            registros.append({
                "AÑO": anio,
                "TRIMESTRE": trimestre,
                "Edad Media": round(media, 1),
                "Edad Mediana": round(mediana, 1)
            })

        return pd.DataFrame(registros).sort_values(by=["AÑO", "TRIMESTRE"])

    except Exception as e:
        print(f"Error al calcular resumen de edad: {e}")
        return pd.DataFrame()



















