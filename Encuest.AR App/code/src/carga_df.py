from pathlib import Path
import csv
import pandas as pd
import streamlit as st


@st.cache_data
def cargar_dataframe(archivo, columnas_a_convertir):
    """
    Carga un archivo CSV y convierte columnas específicas a tipo numérico.

    Args:
        archivo (Path or str): Ruta del archivo CSV.
        columnas_a_convertir (dict): Diccionario con columnas y sus tipos, e.g., {"ANO4": int, "PONDERA": int}.

    Returns:
        pd.DataFrame o None: DataFrame procesado o None en caso de error.
    """
    try:
        df = pd.read_csv(archivo, delimiter=';', encoding='utf-8', low_memory=False)
        for columna, tipo in columnas_a_convertir.items():
            if columna in df.columns:
                df[columna] = df[columna].astype(tipo)
        return df
    except FileNotFoundError:
        print(f"Error: no se encontró el archivo {archivo}.")
        return None
    except Exception as e:
        print(f"Error al leer el archivo {archivo}: {e}")
        return None


#ARCHIVO DE COORDENADAS
@st.cache_data
def cargar_coordenadas(file):
    """
    Carga el archivo CSV de individuos.
    Args:
        file (str) : Ruta de la ubicaciom del archivo.
    Returns:
        df_coordenadas (DataFrame): DataFrame de las coordenadas para cada aglomerado.
    """
    try:
        df_coordenadas = pd.read_json(file)
        return df_coordenadas
    
    except FileNotFoundError:
        print(f"Error: no se encontró el archivo {file}.")
        return None
    except Exception as e:
        print(f"Error al leer el archivo {file}: {e}")
        return None