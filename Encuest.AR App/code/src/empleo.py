import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt


from consultas import get_aglomerados

#----------------------------------------------------------------------------------------------------
#1.5.1

def get_nivel_ed():
    """
    Retorna el diccionario de los distintos niveles educativos

    Returns:
        dict :Diccionario con las claves y el nombre de los distintos niveles educativos.
    """
    return {
        '1' : "Primario inc",
        '2' : "Primario comp",
        '3' : "Secundario inc",
        '4' : "Secundario comp",
        '5' : "Universitario inc",
        '6' : "Universitario comp",
        '7' : "Sin instrucción",
        '9' : "Ns/Nr"
    }


def cantidad_desocupadas_estudio(df,anio,trimestre):
    """
    Calcula la cantidad de personas desocupadas para cada nivel educativo alcanzado.

    Args:
        df (DataFrame): Data frame de individuos.
        anio (Int): Año elegido
        trimestre (Int): Trimestre elegido

    Returns:
        df (DataFrame): ['NIVEL_ED','CANTIDAD']: Nivel educativo; Cantidad de personas desocupadas; 
    """
    try:


        df_filtro = df[(df['ANO4'] == anio) & (df['TRIMESTRE'] == int(trimestre)) & (df['ESTADO'] == 2)]
        
        #Se calcula la cantidad para cada nivel educativo, se desagrupa y se hace una copia.
        df_cond = df_filtro.groupby('NIVEL_ED')['PONDERA'].sum().reset_index().copy()
        
        #Se renombra la columna
        df_resultado = df_cond.rename(columns={'PONDERA':'CANTIDAD'})

        #Se renombras los distintos niveles de educacion
        df_resultado['NIVEL_ED'] = df_resultado['NIVEL_ED'].astype(str).replace(get_nivel_ed())

        return df_resultado

    except Exception as e:
        print(f"Error: {e}")


#----------------------------------------------------------------------------------------------------
#1.5.2
def tasa_de_desempleo(df):
    """
    Calcula la tasa de desempleo -
      Se calcula dividiendo el número de personas desempleadas por la población económicamente activa (PEA) 
    y multiplicando por 100.
      El PEA es la suma de la población ocupada y la población desempleada.

    Args:
        df (DataFrame):Data frame de individuos.

    Returns:
        df (DataFrame): ['AÑO','TRIMESTRE','TASA_DE_DESEMPLEO']:
            -Año
            -Trimestre
            -Tasa de desempleo ( personas sin ocupacion / personas totales) * 100
    """
    try:
        #OCUPADOS
        df_ocupados = df[df['ESTADO'] == 1] 
        #DESOCUPADOS
        df_desocupados = df[df['ESTADO'] == 2]

        df_grup_ocupado = df_ocupados.groupby(['ANO4','TRIMESTRE'])['PONDERA'].sum()
        df_grup_desoc = df_desocupados.groupby(['ANO4','TRIMESTRE'])['PONDERA'].sum()
       
        #Poblacion economicamente activa (ocupados y desempleados)
        df_pea = df_grup_ocupado.add(df_grup_desoc)

        #Tasa de desempleo
        df_resultado = (df_grup_desoc.div(df_pea) * 100).reset_index().copy()

        df_resultado = df_resultado.rename(columns={'ANO4':'AÑO','PONDERA':'TASA_DE_DESEMPLEO'})

        df_resultado['TASA_DE_DESEMPLEO'] = df_resultado['TASA_DE_DESEMPLEO'].apply(lambda x: '{:,.2f}'.format(x))

        df_resultado['AÑO_TRIMESTRE'] = df_resultado['AÑO'].astype(str) + "-T" + df_resultado['TRIMESTRE'].astype(str)

        return df_resultado

    except Exception as e:
        print(f"Error: {e}")


def graficar_tasa_desempleo(df, seleccion):
    """
    Crea un gráfico de barras con la tasa de desempleo.

    Args:
        df (pd.DataFrame): DataFrame con año, trimestre y tasa de desempleo.
        seleccion (str): Nombre del aglomerado seleccionado.

    Returns:
        fig (matplotlib.figure.Figure): Figura de Matplotlib.
    """

    fig, ax = plt.subplots(figsize=(8, 5))

    # Gráfico de barras
    ax.bar(df['AÑO_TRIMESTRE'], df['TASA_DE_DESEMPLEO'].astype(float), width=0.6)

    # Título
    ax.set_title(f"Tasa de desempleo para {seleccion}", fontsize=14, fontweight="bold")

    # Eje X:
    ax.set_xticks(range(len(df)))  # cantidad de ticks
    ax.set_xticklabels(df['AÑO_TRIMESTRE'], rotation=45)


    ax.set_ylabel("Tasa de desempleo (%)", fontsize=12, fontweight="bold")

    # Etiquetas sobre las barras
    for i, valor in enumerate(df['TASA_DE_DESEMPLEO']):
        ax.text(
            i, 
            float(valor),
            f"{float(valor):.2f}%",
            ha='center',
            va='bottom',
            fontsize=8,
            fontweight="bold"
        )

    fig.tight_layout()  # Ajuste automático para evitar recortes
    return fig


#----------------------------------------------------------------------------------------------------
#1.5.3
def tasa_de_empleo(df):
    """
    Calcula la tasa de empleo de forma consistente con la tasa de desempleo:
      Se calcula dividiendo el número de personas empleadas por la población económicamente activa (PEA)
      y multiplicando por 100.

    Args:
        df (DataFrame): Data frame de individuos.

    Returns:
        df (DataFrame): ['AÑO','TRIMESTRE','TASA_DE_EMPLEO','AÑO_TRIMESTRE']:
            - Año
            - Trimestre
            - Tasa de empleo (personas con ocupación / PEA) * 100
            - Columna de año-trimestre para graficar
    """
    try:
        # OCUPADOS
        df_ocupados = df[df['ESTADO'] == 1]
        # DESOCUPADOS
        df_desocupados = df[df['ESTADO'] == 2]

        df_grup_ocupado = df_ocupados.groupby(['ANO4', 'TRIMESTRE'])['PONDERA'].sum()
        df_grup_desoc = df_desocupados.groupby(['ANO4', 'TRIMESTRE'])['PONDERA'].sum()

        # Población económicamente activa (ocupados + desocupados)
        df_pea = df_grup_ocupado.add(df_grup_desoc)

        # Tasa de empleo
        df_resultado = (df_grup_ocupado.div(df_pea) * 100).reset_index().copy()

        df_resultado = df_resultado.rename(columns={'ANO4': 'AÑO', 'PONDERA': 'TASA_DE_EMPLEO'})

        # Formateo a dos decimales
        df_resultado['TASA_DE_EMPLEO'] = df_resultado['TASA_DE_EMPLEO'].apply(lambda x: '{:,.2f}'.format(x))
        # Columna de año-trimestre para facilitar gráficos
        df_resultado['AÑO_TRIMESTRE'] = df_resultado['AÑO'].astype(str) + "-T" + df_resultado['TRIMESTRE'].astype(str)

        return df_resultado.reset_index(drop=True)

    except Exception as e:
        print(f"Error: {e}")




def graficar_tasa_empleo(df, seleccion):
    """
    Crea un gráfico de barras con la tasa de empleo.

    Args:
        df (pd.DataFrame): DataFrame con año, trimestre y tasa de empleo.
        seleccion (str): Nombre del aglomerado seleccionado.

    Returns:
        fig (matplotlib.figure.Figure): Figura de Matplotlib.
    """

    fig, ax = plt.subplots(figsize=(8, 5))

    # Gráfico de barras
    ax.bar(df['AÑO_TRIMESTRE'], df['TASA_DE_EMPLEO'].astype(float), width=0.6)

    # Título
    ax.set_title(f"Tasa de empleo para {seleccion}", fontsize=14, fontweight="bold")

    # Eje X:
    ax.set_xticks(range(len(df)))  # cantidad de ticks
    ax.set_xticklabels(df['AÑO_TRIMESTRE'], rotation=45)


    ax.set_ylabel("Tasa de empleo (%)", fontsize=12, fontweight="bold")

    # Etiquetas sobre las barras
    for i, valor in enumerate(df['TASA_DE_EMPLEO']):
        ax.text(
            i,
            float(valor),
            f"{float(valor):.2f}%",
            ha='center',
            va='bottom',
            fontsize=7,
            fontweight="bold"
        )

    fig.tight_layout()  # Ajuste automático para evitar recortes
    return fig


#----------------------------------------------------------------------------------------------------
#1.5.4
def porcentajes_ocupacion(df):
    """
    Para cada aglomerado:
    Calcula el porcentaje de personas con empleo estatal, privado y de otro tipo.
    Informa la cantidad total de personas ocupadas.

    Args:
        df (pd.DataFrame): Data frame de individuos.

    Returns:
        pd.DataFrame: ['AGLOMERADO', 'OCUPACION', 'ESTATAL', 'PRIVADO', 'OTROS']:
            - AGLOMERADO: Código de aglomerado.
            - OCUPACION: Total de personas ocupadas.
            - ESTATAL: Porcentaje de empleo estatal.
            - PRIVADO: Porcentaje de empleo privado.
            - OTROS: Porcentaje de otro tipo.
    """
    try:
        # Filtrado: ocupados con valores válidos de PP04A
        df_filtrado = df[(df['ESTADO'] == 1) & (df['PP04A'] != 9)]

        # Total de ocupados por aglomerado
        df_total_aglomerado = df_filtrado.groupby(['AGLOMERADO'])['PONDERA'].sum()

        # Total de cada tipo de ocupación
        df_grup_ocupacion = df_filtrado.groupby(['AGLOMERADO', 'PP04A'])['PONDERA'].sum()
        df_grup_ocupacion = (df_grup_ocupacion.div(df_total_aglomerado) * 100).reset_index()

        # Preparación del DataFrame final
        df_modificado = df_total_aglomerado.reset_index().copy()

        df_grup_ocupacion_estatal = df_grup_ocupacion[df_grup_ocupacion['PP04A'] == 1].reset_index()
        df_modificado['ESTATAL'] = df_grup_ocupacion_estatal['PONDERA']

        df_grup_ocupacion_privada = df_grup_ocupacion[df_grup_ocupacion['PP04A'] == 2].reset_index()
        df_modificado['PRIVADO'] = df_grup_ocupacion_privada['PONDERA']

        df_grup_ocupacion_otros = df_grup_ocupacion[df_grup_ocupacion['PP04A'] == 3].reset_index()
        df_modificado['OTROS'] = df_grup_ocupacion_otros['PONDERA']

        df_modificado = df_modificado.rename(columns={'PONDERA': 'OCUPACION'})

        return df_modificado.reset_index(drop=True)

    except Exception as e:
        print(f"Error: {e}")


def cambiar_datos_aglomerados(df):
    """
    Remplaza el codigo de aglomerado por el nombre correspondiente.

    Args:
        df (DataFrame): Data frame con columna 'AGLOMERADO'.

    Returns:
        df (DataFrame): Data frame modificado.
    """
    try:

        df['AGLOMERADO'] = df['AGLOMERADO'].astype(str).replace(get_aglomerados())

        return df
    
    except Exception as e:
        print(f"Error: {e}")


#----------------------------------------------------------------------------------------------------
#1.5.5
def tasa_empleo_desempleo(df):
    """
    Calcula la tasa de empleo y desempleo para el periodo más antiguo y el periodo más reciente.

    Args:
        df (DataFrame): Data frame ed individuos.

    Returns:
        df (DataFrame): ['AGLOMERADO','TASA_EMPLEO_P','TASA_EMPLEO_U','TASA_DESEMPLEO_P',
        'TASA_DESEMPLEO_U']
            Cod de aglomerado
            Tasa de empleo más antigua (primera)
            Tasa de empleo más reciente (ultima)
            Tasa de desempleo más antigua (primera)
            Tasa de desempleo más reciente (ultima)
    """
    try:
        #Se calcula la tasa de empleo y desempleo para todos los aglomerados 
        df_ocupados = df[df['ESTADO'] == 1]
        df_desocupados = df[df['ESTADO'] == 2]
        df_incativos = df[df['ESTADO'] == 3]

        df_grup_ocupado = df_ocupados.groupby(['ANO4','TRIMESTRE','AGLOMERADO'])['PONDERA'].sum()
        df_grup_desoc = df_desocupados.groupby(['ANO4','TRIMESTRE','AGLOMERADO'])['PONDERA'].sum()
        df_grup_inactivo = df_incativos.groupby(['ANO4','TRIMESTRE','AGLOMERADO'])['PONDERA'].sum()

        #Poblacion economicamente activa (ocupados y desempleados)
        df_pea = df_grup_ocupado.add(df_grup_desoc)

        #Poblacion total (ocupados, desempleados e inactivos)
        df_total = df_pea.add(df_grup_inactivo)

        #Tasa de empleo 
        df_tasa_empleo = (df_grup_ocupado.div(df_total) * 100).reset_index()
        #Tasa de desempleo
        df_tasa_desempleo = (df_grup_desoc.div(df_pea) * 100).reset_index()


        # Se copia la columna aglomerado del DF, se ordena, se reinicia los indices(drop=True no mantiene el indice anterior) y combierte la serie en un df.
        df_tasa = df['AGLOMERADO'].copy().drop_duplicates().sort_values().reset_index(drop=True).to_frame()
        
        #listas
        tasa_empleo_ultimo_trim =[]
        tasa_empleo_primer_trim = []
        tasa_desempleo_ultimo_trim = []
        tasa_desempleo_primer_trim = []

        # Se cargan las listas con las tasas de empleo y desempleo más reciente y más antigua para cada aglomerado.
        for aglom in df_tasa['AGLOMERADO']:

            df_filt_empl = df_tasa_empleo[df_tasa_empleo['AGLOMERADO'] == aglom].sort_values(by=['AGLOMERADO','ANO4','TRIMESTRE'])
            df_filt_des = df_tasa_desempleo[df_tasa_empleo['AGLOMERADO'] == aglom].sort_values(by=['AGLOMERADO','ANO4','TRIMESTRE'])

            tasa_empleo_ultimo_trim.append(df_filt_empl.loc[df_filt_empl.index[-1],'PONDERA'])
            tasa_empleo_primer_trim.append(df_filt_empl.loc[df_filt_empl.index[0],'PONDERA'])
            tasa_desempleo_ultimo_trim.append(df_filt_des.loc[df_filt_empl.index[-1],'PONDERA'])
            tasa_desempleo_primer_trim.append(df_filt_des.loc[df_filt_empl.index[0],'PONDERA'])
            
        #Cargo las columnas correspondientes para la tasa de empleo del primer y último trimestre para cada aglomerado. 
        df_tasa['TASA_EMPLEO_P'] = tasa_empleo_primer_trim 
        df_tasa['TASA_EMPLEO_U'] = tasa_empleo_ultimo_trim  
        #Cargo las columnas correspondientes para la tasa de desempleo del primer y último trimestre para cada aglomerado. 
        df_tasa['TASA_DESEMPLEO_P'] = tasa_desempleo_primer_trim 
        df_tasa['TASA_DESEMPLEO_U'] = tasa_desempleo_ultimo_trim    

        return df_tasa
    
    except Exception as e:
        print(f"Error: {e}")


def coordenadas_aglomerado(df,df_coordenadas):
    """
    Agrega las coordenadas correspondientes para cada aglomerado.

    Args:
        df (DataFrame): Data frame de tasa de empleo y desempleo.
    Returns:
        df (DataFrame): ['AGLOMERADO','TASA_EMPLEO_P','TASA_EMPLEO_U','TASA_DESEMPLEO_P',
        'TASA_DESEMPLEO_U','LAT','LON']
            Cod de aglomerado
            Tasa de empleo más antigua (primera)
            Tasa de empleo más reciente (ultima)
            Tasa de desempleo más antigua (primera)
            Tasa de desempleo más reciente (ultima)
            Latitud 
            Longitud
    """
    try:
        #listas
        latitude = []
        longitude = []

        #Se cargan las listas con las latitudes y longitudes
        for aglom in df['AGLOMERADO']:
            latitude.append(df_coordenadas.loc['coordenadas',aglom][0])
            longitude.append(df_coordenadas.loc['coordenadas',aglom][1])

        #Se crean las columnas    
        df['LAT'] = latitude
        df['LON'] = longitude

        return df
        
    except Exception as e:
        print(f"Error: {e}")


def comparar_tasas(df):
    """
    Agrega columnas con los colores correspondientes dependiendo si aumento la tasa de empleo y desempleo.

    Args:
        df (DataFrame): Data frame de tasa de empleo y desempleo.
    Returns:
        df (DataFrame): ['AGLOMERADO','TASA_EMPLEO_P','TASA_EMPLEO_U','TASA_DESEMPLEO_P',
        'TASA_DESEMPLEO_U','LAT','LON','COLOR_EMPLEO','COLOR_DESEMPLEO']
            Cod de aglomerado
            Tasa de empleo más antigua (primera)
            Tasa de empleo más reciente (ultima)
            Tasa de desempleo más antigua (primera)
            Tasa de desempleo más reciente (ultima)
            Latitud 
            Longitud
            Color (tasa de empleo)
            Color (tasa de desempleo)
    """
    try:
        
        verde = '#00f900'
        rojo = '#e50000'

        color = []
        #compara la tasa de empleo del primer trimestre registrado con el ultimo trimestre registrado.
        comparar_empleo = df['TASA_EMPLEO_P'] < df['TASA_EMPLEO_U']
        
        for elem in comparar_empleo:
            if elem:
                color.append(verde) 
            else:
                color.append(rojo)

        df['COLOR_EMPLEO'] = color

        color.clear()
        #compara la tasa de desempleo del primer trimestre registrado con el ultimo trimestre registrado.
        comparar_desempleo = df['TASA_DESEMPLEO_P'] < df['TASA_DESEMPLEO_U']

        for elem in comparar_desempleo:
            if elem:
                color.append(rojo)
            else:
                color.append(verde)

        df['COLOR_DESEMPLEO'] = color
        return df
    
    except Exception as e:
        print(f"Error: {e}")