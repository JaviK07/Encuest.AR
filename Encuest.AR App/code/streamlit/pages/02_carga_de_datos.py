import streamlit as st
import csv
import sys
import pandas as pd
from pathlib import Path

# Título
st.title("Información disponible del relevamiento")

# Definición de paths
BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(BASE_DIR / "src"))

import lectura as lect
from creacion_columnas_hogares import procesar_hogares
from creacion_columnas_individuos import procesar_individuos


# Rutas a carpetas y archivos
ruta_de_individuos = BASE_DIR / "files" / "individuos"
ruta_de_hogares = BASE_DIR / "files" / "hogares"
archivo_individuos = BASE_DIR / "files" / "individuos_combinados.csv"
archivo_hogares = BASE_DIR / "files" / "hogares_combinados.csv"


def obtener_anio_trimestre(archivo_csv):
    """
    Lee un archivo CSV combinado y determina el primer y último período (año y trimestre) disponibles.

    La funcion procesa el archivo CSV, extrae las columnas 'ANO4' y 'TRIMESTRE', y
    devuelve el período más antiguo y el más reciente encontrado, ambos como tuplas (año, trimestre).

    Args:
        archivo_csv (Path): Ruta al archivo CSV con datos combinados de hogares o individuos.

    Returns:
        tuple: Una tupla con dos elementos:
            - primer_periodo (tuple[int, int]): Año y trimestre del período más antiguo.
            - ultimo_periodo (tuple[int, int]): Año y trimestre del período más reciente.
        Si el archivo no existe o está vacío, retorna (None, None).
    """
    try:
        with archivo_csv.open(mode='r', encoding='utf-8') as dataset:
            leerDic = csv.DictReader(dataset, delimiter=';')
            datos = list(leerDic)
        if not datos:
            return None, None

        anio_trimestre = [
            (int(fila['ANO4']), int(fila['TRIMESTRE'])) for fila in datos
        ]
        anio_trimestre.sort()
        return anio_trimestre[0], anio_trimestre[-1]
    except FileNotFoundError:
        return None, None


def verificar_archivos(ruta_hogares, ruta_individuos):
    """
    Verifica que para cada par (año, trimestre) presente en hogares exista también en individuos, y viceversa.

    La función lee los archivos .txt de hogares e individuos desde las carpetas,
    los convierte en DataFrames, y compara los períodos disponibles. Si encuentra diferencias 
    entre los conjuntos de datos, informa en pantalla mediante mensajes de error específicos
    utilizando Streamlit. En caso de no hallar inconsistencias, muestra un mensaje de éxito.

    Args:
        ruta_hogares (Path): Ruta a la carpeta que contiene los archivos .txt de hogares.
        ruta_individuos (Path): Ruta a la carpeta que contiene los archivos .txt de individuos.

    Returns:
        None. Los resultados se informan directamente en pantalla con st.success() o st.error().
    """
    try:
        datos_hogares = lect.leer_archivos(ruta_hogares)
        datos_individuos = lect.leer_archivos(ruta_individuos)

        df_hogares = pd.DataFrame(datos_hogares)
        df_individuos = pd.DataFrame(datos_individuos)

        if "ANO4" not in df_hogares or "TRIMESTRE" not in df_hogares:
            st.error("Faltan columnas 'ANO4' o 'TRIMESTRE' en archivo hogares.")
            return
        if "ANO4" not in df_individuos or "TRIMESTRE" not in df_individuos:
            st.error("Faltan columnas 'ANO4' o 'TRIMESTRE' en archivo individuos.")
            return

        pares_hogares = set(zip(df_hogares["ANO4"], df_hogares["TRIMESTRE"]))
        pares_individuos = set(zip(df_individuos["ANO4"], df_individuos["TRIMESTRE"]))

        faltan_en_individuos = pares_hogares - pares_individuos
        faltan_en_hogares = pares_individuos - pares_hogares

        if faltan_en_individuos or faltan_en_hogares:
            mensaje = "Se detectó inconsistencia:\n"
            for año, trim in sorted(faltan_en_individuos):
                mensaje = mensaje + f"- Falta archivo de INDIVIDUOS para {trim}/{año}\n"

            for año, trim in sorted(faltan_en_hogares):
                mensaje = mensaje + f"- Falta archivo de HOGARES para {trim}/{año}\n"

            st.error(mensaje)
        else:
            st.success("Chequeo exitoso: no se encontraron inconsistencias entre hogares e individuos.")

    except FileNotFoundError:
        st.error("Una de las carpetas no fue encontrada.")
    except Exception as e:
        st.error(f"Error: {e}")


verificar_archivos(ruta_de_hogares, ruta_de_individuos)


if st.button("Actualizar relevamiento"):
    try:
        # Cargar y guardar hogares e individuos
        hogares = lect.leer_archivos(ruta_de_hogares)
        lect.guardar_dataset(hogares, archivo_hogares)

        individuos = lect.leer_archivos(ruta_de_individuos)
        lect.guardar_dataset(individuos, archivo_individuos)

        # Se procesa hogares e individuos para agregar columnas necesarias
        procesar_hogares()
        procesar_individuos()

        # Verificar consistencia después de la actualización
        verificar_archivos(ruta_de_hogares, ruta_de_individuos)

        st.success("Los archivos combinados fueron actualizados y procesados correctamente.")
        st.rerun()

    except Exception as e:
        st.error(f"Ocurrió un error al actualizar y procesar los archivos: {e}")


primer_trimestre_individuos, ultimo_trimestre_individuos = obtener_anio_trimestre(archivo_individuos)
primer_trimestre_hogares, ultimo_trimestre_hogares = obtener_anio_trimestre(archivo_hogares)

if primer_trimestre_individuos and ultimo_trimestre_individuos and primer_trimestre_hogares and ultimo_trimestre_hogares:
    primer_periodo = min(primer_trimestre_individuos, primer_trimestre_hogares)
    ultimo_periodo = max(ultimo_trimestre_individuos, ultimo_trimestre_hogares)

    st.info(
        f"El sistema contiene información desde el {primer_periodo[1]}/{primer_periodo[0]} hasta el {ultimo_periodo[1]}/{ultimo_periodo[0]}."
    )
else:
    st.info("No se encontró información combinada o los archivos están vacíos.")