import pandas as pd
from pathlib import Path
from consultas import get_aglomerados
from carga_df import cargar_dataframe
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
archivo_individuos = BASE_DIR / "files" / "individuos_combinados.csv"
archivo_hogares = BASE_DIR / "files" / "hogares_combinados.csv"
archivo_canasta = BASE_DIR / "files" / "valores-canasta-basica-alimentos-canasta-basica-total-mensual-2016.csv"


columnas_a_convertir = {
    "ANO4": int,
    "TRIMESTRE": int,
    "IX_TOT": int,
    "PONDERA": int
}
DF_HOGARES = cargar_dataframe(archivo_hogares, columnas_a_convertir)

@st.cache_data
def cargar_datos_canasta(archivo):
    """
    Carga y procesa el archivo de valores de la canasta básica total.

    La función convierte la columna 'indice_tiempo' a formato datetime
    y calcula el trimestre correspondiente. Luego selecciona el último
    mes de cada trimestre como valor representativo.

    Args:
        archivo (Path or str): Ruta al archivo CSV.

    Returns:
        pd.DataFrame: DataFrame con columnas ['ANO4', 'TRIMESTRE', 'canasta_basica_total'].
    """
    try:
        df = pd.read_csv(archivo, delimiter=",", encoding="utf-8")
        df["indice_tiempo"] = pd.to_datetime(df["indice_tiempo"], errors="coerce")
        df["ANO4"] = df["indice_tiempo"].dt.year
        df["TRIMESTRE"] = ((df["indice_tiempo"].dt.month - 1) // 3) + 1
        df_acortado = df.sort_values("indice_tiempo").groupby(["ANO4", "TRIMESTRE"]).last().reset_index()  # utilizo reset_index() ya que al agrupar, ANO4 y TRIMESTRE, me lo convierte en índice y para acceder mejor a los campos es mejor que sigan siendo columnas (no se toma en cuenta eficiencia en este caso)
        df_resultado = df_acortado[["ANO4", "TRIMESTRE", "canasta_basica_total"]].copy() # solo me interesan estas 3 columnas del df original

        return df_resultado
    except Exception as e:
        print(f"Error al procesar el archivo de canasta: {e}")
        return None


def calcular_pobreza(hogares_df, canasta_df, anio, trimestre):
    """
    Calcula la cantidad y el porcentaje de hogares de 4 integrantes que se encuentran bajo la línea de pobreza
    e indigencia, para un año y trimestre determinados, utilizando la Canasta Básica Total (CBT) como umbral.

    Args:
        hogares_df (pd.DataFrame): Dataset de hogares con las columnas 'ANO4', 'TRIMESTRE', 'IX_TOT', 'ITF' y 'PONDERA'.
        canasta_df (pd.DataFrame): Dataset con los valores de la canasta básica total por año y trimestre.
        anio (int): Año de análisis.
        trimestre (int): Trimestre de análisis.

    Returns:
        dict: Diccionario con los siguientes resultados:
            - 'Año': Año de análisis.
            - 'Trimestre': Trimestre de análisis.
            - 'Total hogares (4 integrantes)': Total de hogares considerados con 4 integrantes.
            - 'Hogares bajo pobreza': Cantidad ponderada de hogares con ITF menor a la CBT.
            - 'Porcentaje pobreza': Porcentaje de hogares pobres sobre el total.
            - 'Hogares bajo indigencia': Cantidad ponderada de hogares con ITF menor a la mitad de la CBT.
            - 'Porcentaje indigencia': Porcentaje de hogares indigentes sobre el total.
            - 'Valor CBT utilizado': Valor monetario de la canasta básica total usada como umbral.

        En caso de no encontrarse el valor de CBT para el período, se retorna:
            {'error': 'mensaje descriptivo'}
    """
    hogares_filtrados = hogares_df[hogares_df["IX_TOT"] == 4].copy()
    hogares_en_anio_y_trim = hogares_filtrados[(hogares_filtrados["ANO4"] == anio) & (hogares_filtrados["TRIMESTRE"] == trimestre)].copy()

    # utilizo el valor de la canasta basica total para realizar los calculos
    cbt_valor = canasta_df[(canasta_df["ANO4"] == anio) & (canasta_df["TRIMESTRE"] == trimestre)]["canasta_basica_total"].values

    if len(cbt_valor) == 0:
        return {"error": f"No se encontró valor de CBT para {anio} T{trimestre}"}

    # .values retorna un array de numpy, por esto se accede al primer lugar del arreglo
    cbt_valor = cbt_valor[0]

    hogares_en_anio_y_trim["bajo_pobreza"] = hogares_en_anio_y_trim["ITF"] < cbt_valor
    hogares_en_anio_y_trim["bajo_indigencia"] = hogares_en_anio_y_trim["ITF"] < (cbt_valor / 2)

    total = hogares_en_anio_y_trim["PONDERA"].sum()

    pobres = hogares_en_anio_y_trim[hogares_en_anio_y_trim["bajo_pobreza"]]["PONDERA"].sum()
    indigentes = hogares_en_anio_y_trim[hogares_en_anio_y_trim["bajo_indigencia"]]["PONDERA"].sum()

    porcentaje_pobreza = round((pobres / total) * 100, 1) if total else 0
    porcentaje_indigencia = round((indigentes / total) * 100, 1) if total else 0

    return {
        "Año": anio,
        "Trimestre": trimestre,
        "Total hogares (4 integrantes)": total,
        "Hogares bajo pobreza": pobres,
        "Porcentaje pobreza": porcentaje_pobreza,
        "Hogares bajo indigencia": indigentes,
        "Porcentaje indigencia": porcentaje_indigencia,
        "Valor CBT utilizado": cbt_valor
    }






