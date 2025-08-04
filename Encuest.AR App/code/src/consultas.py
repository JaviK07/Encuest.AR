import csv
from pathlib import Path
from collections import Counter

# FUNCIONES AUXILIARES PARA VALIDAR AÑO Y TRIMESTRE

def validar_anio():
    """
    Solicita al usuario un año válido. 
    Continúa solicitando la entrada hasta que el usuario ingrese un número de 4 dígitos válido 
    y dentro del rango permitido.
    
    Returns: 
        int: año válido.
    """
    
    while True:
        entrada = input("Ingrese el año a consultar (formato AAAA): ")
        if entrada.isdigit() and len(entrada) == 4:
            anio = int(entrada)
            if 2022 <= anio <= 2024:
                return anio
            else:
                print(f"¡ No hay datos disponibles para el año {anio} !")
        else:
            print("Ingrese un número válido de 4 dígitos.")
            

def validar_trimestre():
    """
    Solicita al usuario un número de trimestre válido (1, 2, 3 o 4).

    Continúa solicitando la entrada hasta que el usuario ingrese un número válido
    dentro del conjunto permitido.

    Returns:
        int: Trimestre validado.
    """
    
    while True:
        entrada = input("Ingrese el trimestre (1, 2, 3 o 4): ")
        if entrada.isdigit() and int(entrada) in [1, 2, 3, 4]:
            return int(entrada)
        else:
            print("Ingrese un número válido para el trimestre (1, 2, 3 o 4).")


# FUNCION DE CARGA DE DATOS

def cargar_datos(archivo):
    """
    Carga los datos desde un CSV y los convierte en una lista de diccionarios.


    :Args:
        archivo (str): Ruta del archivo CSV que contiene los datos.
   
    :Returns:
        list[dict]: Lista de diccionarios que representa los datos del archivo CSV.
    """
   
    with open(archivo, 'r', encoding='utf-8') as file:
        reader = csv.DictReader(file, delimiter=';')  # Leer usando ';' como delimitador
        return list(reader)


# FUNCIONES AUXILIARES PARA SELECCIONAR AGLOMERADOS

def get_aglomerados():
    """
    Retorna el diccionario de aglomerados disponibles.

    :Returns:
        dict: Diccionario con los códigos y nombres de los aglomerados.
    """
    return {
        "2": "Gran La Plata", 
        "3": "Bahía Blanca - Cerri", 
        "4": "Gran Rosario",
        "5": "Gran Santa Fé", 
        "6": "Gran Paraná", 
        "7": "Posadas",
        "8": "Gran Resistencia", 
        "9": "Comodoro Rivadavia - Rada Tilly", 
        "10": "Gran Mendoza",
        "12": "Corrientes", 
        "13": "Gran Córdoba", 
        "14": "Concordia", 
        "15": "Formosa",
        "17": "Neuquén - Plottier", 
        "18": "Santiago del Estero - La Banda", 
        "19": "Jujuy - Palpalá",
        "20": "Río Gallegos", 
        "22": "Gran Catamarca", 
        "23": "Gran Salta",
        "25": "La Rioja", 
        "26": "Gran San Luis", 
        "27": "Gran San Juan",
        "29": "Gran Tucumán - Tafí Viejo", 
        "30": "Santa Rosa - Toay", 
        "31": "Ushuaia - Río Grande",
        "32": "Ciudad Autónoma de Buenos Aires", 
        "33": "Partidos del GBA", 
        "34": "Mar del Plata",
        "36": "Río Cuarto", 
        "38": "San Nicolás - Villa Constitución", 
        "91": "Rawson - Trelew",
        "93": "Viedma - Carmen de Patagones"
    }

def get_regiones():
    """
    Retorna el diccionario de regiones disponibles.

    :Returns:
        dict: Diccionario con los códigos y nombres de las regiones.
    """
    return{
        '1': "Gran Buenos Aires",
        '40': "Noroeste",
        '41': "Noreste",
        '42': "Cuyo",
        '43': "Pampeana",
        '44': "Patagonia"
    }



def seleccionar_aglomerado():
    """
    Permite al usuario seleccionar un aglomerado desde la consola.

    :Returns:
        str: Código del aglomerado seleccionado.
    """
    aglomerados = get_aglomerados()

    print("\nAglomerados disponibles:")
    for codigo, nombre in aglomerados.items():
        print(f"{codigo}: {nombre}")

    while True:
        seleccion = input("Ingrese el código del aglomerado: ").strip()
        if seleccion in aglomerados:
            return seleccion
        else:
            print("Código inválido. Intente nuevamente.")


# FUNCIONES PARA LAS DIFERENTES CONSULTAS

# CONSULTA 1
def calcular_alfabetizacion(datos):
    """
    Calcula el porcentaje de alfabetización (capaces e incapaces) por año, para
    personas mayores a 6 años, en el último trimestre de cada año.


    :Args:
        datos (list[dict]): Lista de diccionarios que representan los datos cargados.
   
    :Returns:
        list[dict]: Lista de resultados con el año, porcentaje de capaces e incapaces.
    """
   
    años = set([fila["ANO4"] for fila in datos])
    resultados = []
   
    for año in años:
        ultimo_trimestre = filter(lambda fila: fila["ANO4"] == año and fila["TRIMESTRE"] == '4', datos)
        mayores_6 = list(filter(lambda fila: int(fila["CH06"]) > 6, ultimo_trimestre))
       
        total_pondera = sum(map(lambda fila: int(fila["PONDERA"]), mayores_6))
       
        if total_pondera > 0:
            capaces = sum(map(lambda fila: int(fila["PONDERA"]), filter(lambda fila: fila["CH09"] == '1', mayores_6)))
            incapaces = sum(map(lambda fila: int(fila["PONDERA"]), filter(lambda fila: fila["CH09"] == '2', mayores_6)))
           
            resultados.append({
                "Año": año,
                "Capaces (%)": (capaces / total_pondera) * 100,
                "Incapaces (%)": (incapaces / total_pondera) * 100
            })
    return resultados


# CONSULTA 2
def calcular_nivel_educativo(datos, año, trimestre):
    """
    Calcula el porcentaje de personas no nacidas en Argentina con nivel universitario
    o superior.


    :Args:
        datos (list[dict]): Lista de diccionarios que representan los datos cargados.
        año (int): Año para filtrar los datos.
        trimestre (int): Trimestre para filtrar los datos.
   
    :Returns:
        float: Porcentaje de personas con nivel universitario o superior.
    """
    try:
        # Filtrar los datos por año y trimestre seleccionados
        periodo = [fila for fila in datos if fila["ANO4"] == str(año) and fila["TRIMESTRE"] == str(trimestre)]

        if not periodo:
            print("No se encontraron datos para el año y trimestre ingresados.")
            return None

        # Filtrar personas no nacidas en Argentina según CH015 (incluyendo 4, 5, y 9)
        no_nacidos_argentina = [fila for fila in periodo if fila['CH15'] in ['4', '5', '9']]
        
        # Filtrar personas con nivel universitario o superior
        universitario = [fila for fila in no_nacidos_argentina if fila['UNIVERSITARIO'] == 'Si']
        
        # Calcular porcentaje con la columna PONDERA
        porcentaje = (
            sum(int(fila["PONDERA"]) for fila in universitario) /
            sum(int(fila["PONDERA"]) for fila in no_nacidos_argentina)
        ) * 100 if len(no_nacidos_argentina) > 0 else 0

        return porcentaje
    
    except ValueError:
        return None

    except:
        return None


# CONSULTA 3
def calcular_menor_desocupacion(datos):
    """
    Identifica el año y trimestre con la menor tasa de desocupación.

    :Args:
        datos (list[dict]): Lista de diccionarios que representan los datos cargados.
   
    :Returns:
        dict: Diccionario con el año, trimestre y la tasa de desocupación del período con menor desocupación.
    """
     
    tasa_desocupacion = {}
    for fila in datos:
        clave = (fila['ANO4'], fila['TRIMESTRE'])
        if clave not in tasa_desocupacion:
            tasa_desocupacion[clave] = {'total_PEA': 0, 'desocupados': 0}
        if fila ['CONDICION_LABORAL'].lower() in ['desocupado', 'ocupado autónomo', 'ocupado dependiente']:
            tasa_desocupacion[clave]['total_PEA'] += int(fila['PONDERA'])
        if fila['CONDICION_LABORAL'].lower() == 'desocupado':
            tasa_desocupacion[clave]['desocupados'] += int(fila['PONDERA'])


    menor_tasa = min(
            tasa_desocupacion,
            key=lambda k: tasa_desocupacion[k]['desocupados'] / tasa_desocupacion[k]['total_PEA']
            if tasa_desocupacion[k]['total_PEA'] > 0 else float('inf')
    )
   
    resultado = {
        "Año": menor_tasa[0],
        "Trimestre": menor_tasa[1],
        "Tasa de Desocupación": (tasa_desocupacion[menor_tasa]['desocupados'] / tasa_desocupacion[menor_tasa]['total_PEA']) * 100
        if tasa_desocupacion[menor_tasa]['total_PEA'] > 0 else 0
    }

    return resultado


# CONSULTA 4
def calcular_ranking_hogares(hogares, individuos):
    """
    Calcula el ranking de los 5 aglomerados con mayor porcentaje de hogares con 
    al menos dos ocupantes universitarios.

    :Args:
        hogares (list[dict]): Lista de diccionarios del archivo hogares.
        individuos (list[dict]): Lista de diccionarios del archivo individuos.

    :Returns:
        list[dict]: Lista de diccionarios con el ranking de aglomerados y sus porcentajes.
    """
    # Se determina el último año y trimestre disponibles
    ultimo_anio = max(individuo['ANO4'] for individuo in individuos if 'ANO4' in individuo)
    ultimo_trimestre = max(
    individuo['TRIMESTRE'] for individuo in individuos if 'ANO4' in individuo and individuo['ANO4'] == ultimo_anio
    )

    # Se filtra individuos y hogares para el año y trimestre más recientes
    individuos_filtrados = [i for i in individuos if i['ANO4'] == ultimo_anio and i['TRIMESTRE'] == ultimo_trimestre]
    hogares_filtrados = [h for h in hogares if h['ANO4'] == ultimo_anio and h['TRIMESTRE'] == ultimo_trimestre]
        
        
    # traigo los nombres de los aglomerados
    aglomerados = get_aglomerados()
    
    # Filtro de individuos con nivel universitario (columna 'UNIVERSITARIO' == "Si")
    universitarios = filter(lambda x: x['UNIVERSITARIO'] == "Si", individuos_filtrados)

    # Conteo de individuos universitarios por hogar creando clave compuesta por CODUSU y NRO_HOGAR
    hogares_dict = {}
    for persona in universitarios:
        key = (persona['CODUSU'], persona['NRO_HOGAR'])
        pondera = int(persona['PONDERA'])
        hogares_dict[key] = hogares_dict.get(key, 0) + pondera

    # Filtro de hogares con al menos 2 ocupantes universitarios
    hogares_dos_o_mas = {key: count for key, count in hogares_dict.items() if count >= 2}

    # Conteo de hogares por aglomerado que cumplen la condición
    aglomerados_dict = {}
    for hogar in hogares_filtrados:
        key = (hogar['CODUSU'], hogar['NRO_HOGAR'])
        codigo_aglomerado = str(hogar['AGLOMERADO'])
        nombre_aglomerado = aglomerados.get(codigo_aglomerado, f"Desconocido {codigo_aglomerado}")

        if nombre_aglomerado not in aglomerados_dict:
            aglomerados_dict[nombre_aglomerado] = {'cumplen_condicion': 0, 'total_hogares': 0}

        # Conteo de todos los hogares. Suma si el hogar cumple con la condición de 2 o más ocupantes universitarios
        aglomerados_dict[nombre_aglomerado]['total_hogares'] += 1
        if key in hogares_dos_o_mas:
            aglomerados_dict[nombre_aglomerado]['cumplen_condicion'] += 1


    # Calculo del porcentaje por aglomerado sobre los hogares que cumplen la condición
    porcentajes = {
        aglo: (val['cumplen_condicion'] / val['total_hogares']) * 100
        for aglo, val in aglomerados_dict.items()
        if val['total_hogares'] > 0 and val['cumplen_condicion'] > 0
    }

    # Generación del ranking de los 5 principales aglomerados
    ranking = Counter(porcentajes).most_common(5)

    resultado = [
        {'Ranking': i+1, 'Aglomerado': aglo, 'Porcentaje': round(porc, 2)}
        for i, (aglo, porc) in enumerate(ranking)
    ]
    
    return resultado


# CONSULTA 5
def calcular_porcentaje_viviendas_ocupadas_propietarios(datos):
    """
    Calcula para cada aglomerado el porcentaje de viviendas ocupadas por sus propietarios 

    :Args:
        datos (list[dict]): Lista de diccionarios que representan los datos cargados.
        
    :Return:
        list[dict]: Lista de resultados con el año, código de aglomerado y el porsentaje que son popietarios
    """
    nombres_aglomerado = get_aglomerados()
    años = set([fila['ANO4'] for fila in datos])
    resultado = []

    for año in años:

        # Filtro por año
        datos_año = [fila for fila in datos if fila['ANO4'] == año]

        aglomerados = set([fila['AGLOMERADO'] for fila in datos_año])  

        for cod_aglomerado in aglomerados:  
            
            # Filtro por aglomerado
            datos_aglomerado = [fila for fila in datos_año if fila['AGLOMERADO'] == cod_aglomerado]
            # Se calcula la cantidad total de aglomerados
            total_aglomerado = sum(int(fila['PONDERA']) for fila in datos_aglomerado)
            
            # Se filtra por propietario
            propietarios = [fila for fila in datos_aglomerado if fila['II7'] in ['1','2']]
            # Se calcula la cantidad de propietarios para el aglomerado
            cant_propietarios = sum(int(fila['PONDERA']) for fila in propietarios)

            resultado.append({
                'Año': año,
                'Aglomerado': cod_aglomerado,
                'Nombre Aglomerado': nombres_aglomerado[cod_aglomerado],
                'Propietarios (%)': (cant_propietarios * 100)/total_aglomerado
            })
    return resultado


# CONSULTA 6
def calcular_aglomerado_con_mayor_ocupantes_sin_baño(datos):
    """
    Informa el aglomerado con mayor cantidad de viviendas con más de dos ocupantes 
    y sin baño. Informa también la cantidad de ellas.

    :Args:
        datos (list[dict]): Lista de diccionarios que representan los datos cargados.
    :Return:
        list[dict]: Lista de resultados con el año, código de aglomerado y la cantidad de viviendas con mas de 2 ocupantes y sin baño.
    """
    nombres_aglomerado = get_aglomerados()

    años = set([fila['ANO4'] for fila in datos])
    
    resultado = []
   
    for año in años:

        aglomerado_mayor = ''
        cantidad_viviendas_guardadas = 0

        # Filtro por año de los datos
        datos_año = [fila for fila in datos if fila['ANO4'] == año]

        aglomerados = set([fila['AGLOMERADO'] for fila in datos_año])  

        for cod_aglomerado in aglomerados:
            # Se calcula la cantidad de viviendas que cumplen la condición
            cant_viviendas = sum(int(fila['PONDERA']) for fila in datos_año if fila['AGLOMERADO'] == cod_aglomerado and fila['IV8'] == '2' and int(fila['IX_TOT']) > 2 )
            
            # Se remplaza el aglomerado guardado si es mayor 
            if(cantidad_viviendas_guardadas < cant_viviendas):
                aglomerado_mayor = cod_aglomerado
                cantidad_viviendas_guardadas = cant_viviendas
        
        resultado.append({
                'Año': año,
                'Aglomerado': aglomerado_mayor,
                'Nombre Aglomerado': nombres_aglomerado[aglomerado_mayor],
                'Cantidad viviendas': cantidad_viviendas_guardadas
        })
    return resultado


# CONSULTA 7
def calcular_aglomerado_personas_nivel_universitario_o_superior(datos):
    """
    Informa para cada aglomerado el porcentaje de personas que hayan cursado al
    menos en nivel universitario o superior.
    
    :Args:
        datos (list[dict]): Lista de diccionarios que representan los datos cargados.
    :Return:
        list[dict]: Lista de resultados con el año, código de aglomerado y el porcentaje de personas con nivel de educación universitario o superior.
    """
    nombres_aglomerado = get_aglomerados()
    años = set([fila['ANO4'] for fila in datos])
    resultado = []

    for año in años:
        
        # Se filtra por año
        datos_año = [fila for fila in datos if fila['ANO4'] == año]
        aglomerados = set([fila['AGLOMERADO'] for fila in datos_año])  

        for cod_aglomerado in aglomerados:  
            # Se filtra por aglomerado
            datos_aglomerado = [fila for fila in datos_año if fila['AGLOMERADO']==cod_aglomerado]
            # Se calcula la cantidad de aglomerados
            total_aglomerado = sum(int(fila['PONDERA']) for fila in datos_aglomerado)

            # Se filtra por nivel de educación
            personas_estudios_superiores = [fila for fila in datos_aglomerado if fila['NIVEL_ED'] in ['5','6']]
            # Se calcula la cantidad de personas con nivel de estudio universitario o superior
            cant_personas_estudios_superiores = sum(int(fila['PONDERA']) for fila in personas_estudios_superiores)

            resultado.append({
                'Año': año,
                'Aglomerado': cod_aglomerado,
                'Nombre Aglomerado': nombres_aglomerado[cod_aglomerado],
                'Persona educacion (%)': (cant_personas_estudios_superiores * 100)/total_aglomerado
            })
    return resultado


# CONSULTA 8
def calcular_porcentaje_inquilino_region(datos):
    """
    Informa las regiones en orden descendente según el porcentaje de inquilinos de
    cada una.

    :Args:
        datos (list[dict]): Lista de diccionarios que representan los datos cargados.
    :Return:
        list[dict]: Lista de resultados con el año, código de region y el porcentaje de inquilinos de la region.
    """

    nombre_region = get_regiones()
    años = set([fila['ANO4'] for fila in datos])
    resultado = []

    for año in años:

        # Filtro por año
        datos_año = [fila for fila in datos if fila['ANO4'] == año]
        inquilinos_totales = 0

        for fila in datos_año:
            # Se calcula los inquilinos totales
            inquilinos_totales += int(fila['PONDERA']) * int(fila['IX_TOT'])

        regiones = set([fila['REGION'] for fila in datos_año])  

        for region in regiones:  
            # Filtro por region
            datos_region = [fila for fila in datos_año if fila['REGION'] == region]
            inquilinos_region = 0

            for fila in datos_region:
                # Se calcula los inquilinos totales por region
                inquilinos_region += int(fila['PONDERA']) * int(fila['IX_TOT'])


            resultado.append({
                'Año': año,
                'Region': region,
                'Nombre Region': nombre_region[region],
                'Inquilinos (%)': (inquilinos_region * 100)/inquilinos_totales
            })
    # Se ordena el resultado por año y porcentaje de inquilinos
    resultado = sorted(resultado, key=lambda k: (k['Año'],k['Inquilinos (%)']),reverse=True)
    return resultado


# CONSULTA 9
def informacion_nivel_de_estudios_por_aglomerado(datos, cod_aglomerado):
    """
    Retorna la cantidad de personas mayores de edad según su
    nivel de estudios alcanzados.

    :Args: 
        datos (list[dict]): Lista de diccionarios con los datos.
        cod_aglomerado (str): código de aglomerado.
    :Returns:
        datos (list[dict]): Lista de diccionarios con la cantidad de personas mayores para cada categoria de estudios alcanzados.
    """

    resultados = []

    # Filtro con el aglomerado ingresado por el usuario y mayor de edad.
    aglomerado_mayor_edad = [fila for fila in datos if fila['AGLOMERADO'] == cod_aglomerado and int(fila['CH06']) >= 18]
    
    # Crear una lista de tuplas con años y trimestres sin repetir ordenado
    año_trimestre = sorted(set((fila['ANO4'], fila['TRIMESTRE']) for fila in aglomerado_mayor_edad))


    for año,trimestre in año_trimestre:

        # Filtro de los datos con el año y trimestre
        datos_periodo = [fila for fila in aglomerado_mayor_edad if fila['ANO4'] == año and fila['TRIMESTRE'] == trimestre]
        
        # Calculo de la cantidad de personas para las distintas categorías de nivel de educación 
        prim_inc = sum(int(f['PONDERA']) for f in datos_periodo if f['NIVEL_ED'] == "1" )
        prim_com = sum(int(f['PONDERA']) for f in datos_periodo if f['NIVEL_ED'] == "2")
        sec_inc = sum(int(f['PONDERA']) for f in datos_periodo if f['NIVEL_ED'] == "3")
        sec_com = sum(int(f['PONDERA']) for f in datos_periodo if f['NIVEL_ED'] == "4")
        superior = sum(int(f['PONDERA']) for f in datos_periodo if f['NIVEL_ED'] in ["5","6"])


        resultados.append({
            'Año' : año,
            'Trimestre' : trimestre,
            'Prim_inc' : prim_inc,
            'Prim_com' : prim_com,
            'Sec_inc' : sec_inc,
            'Sec_com' : sec_com,
            'Superior' : superior
            })
    return resultados


def imprimir_tabla_de_nivel_de_estudios_por_aglomerado(datos):
    """
    Solicita al usuario un aglomerado y muestra en consola una tabla con la cantidad de personas mayores de edad
    según el nivel de estudios alcanzado, a partir de los datos provistos.

    Args:
        datos (list[dict]): Lista de diccionarios con los datos de individuos, donde cada diccionario representa una persona
                            con claves relevantes como 'Año', 'Trimestre', 'Nivel de estudios', etc.

    Returns:
        None
    """
    # Diccionario de los distintos aglomerados
    aglomerados = get_aglomerados()

    # Muestra los distintos aglomerados
    print("Seleccione el primer aglomerado:")

    # Ingreso del codigo del aglomerado seleccionado
    cod_aglomerado = seleccionar_aglomerado()

    # Cantidad de personas mayores en cada nivel de estudio
    datos_nivel_estudio = informacion_nivel_de_estudios_por_aglomerado(datos, cod_aglomerado)
    
    # Código del aglomerado --> String del aglomerado
    aglomerado_str = aglomerados[cod_aglomerado]

    # Se imprime la tabla
    print("-" * 130)
    print(f"Tabla de nivel de estudios alcanzados por personas mayores de {aglomerado_str}")
    print("-" * 130)
    print(f"{"Año":<6}|{"Trimestre":<10}|{"Primario Incompleto":<20}|{"Primario Completo":<20}|{"Secundario Incompleto":<22}|{"Secundario Completo":<20}|{"Superior o Universitario":<25}")
    for datos in datos_nivel_estudio:
        print (f"{datos['Año']:<6}|{datos['Trimestre']:<10}|{datos['Prim_inc']:<20}|{datos['Prim_com']:<20}|{datos['Sec_inc']:<22}|{datos['Sec_com']:<20}|{datos['Superior']:<25}")


# CONSULTA 10
def mayores_con_secundario_incompleto(datos, aglo_1, aglo_2):
    """
    Devuelve una tabla con porcentaje de personas mayores de edad con secundario incompleto
    para cada trimestre de cada año, para los dos aglomerados recibidos.

    :Args:
        datos (list[dict]): Lista de diccionarios con los datos.
        aglo_1 (str): código del primer aglomerado.
        aglo_2 (str): código del segundo aglomerado.

    :Returns:
        list[dict]: Lista con los porcentajes por trimestre y año para cada aglomerado.
    """
    aglomerados = get_aglomerados()
    resultado = []

    # Crear una lista de tuplas año-trimestre ordenada
    año_trimestre = sorted(set((fila['ANO4'], fila['TRIMESTRE']) for fila in datos))

    for año, trimestre in año_trimestre:
        datos_periodo = [fila for fila in datos if fila['ANO4'] == año and fila['TRIMESTRE'] == trimestre]

        fila_resultado = {
            'Año': año,
            'Trimestre': trimestre,
            f'Agl. {aglo_1} ({aglomerados[aglo_1]})': None,
            f'Agl. {aglo_2} ({aglomerados[aglo_2]})': None
        }

        for aglo in [aglo_1, aglo_2]:
            datos_aglo = [f for f in datos_periodo if f['AGLOMERADO'] == aglo and int(f['CH06']) >= 18]

            total_ponderado = sum(int(f['PONDERA']) for f in datos_aglo)
            secundario_incompleto_ponderado = sum(
                int(f['PONDERA']) for f in datos_aglo if f['NIVEL_ED_str'].strip().lower() == 'secundario incompleto'
            )

            porcentaje = (secundario_incompleto_ponderado * 100 / total_ponderado) if total_ponderado > 0 else 0
            fila_resultado[f'Agl. {aglo} ({aglomerados[aglo]})'] = round(porcentaje, 2)

        resultado.append(fila_resultado)

    return resultado


# CONSULTA 10 - FUNCIÓN PARA LLAMAR LA IMPRESIÓN DE LA TABLA CON MANEJO DE EXCEPCIONES
def imprimir_tabla_secundario_incompleto(datos_individuos):
    """
    Solicita al usuario dos aglomerados y muestra en consola una tabla con el porcentaje de personas mayores de edad
    con secundario incompleto en ambos aglomerados, discriminado por año y trimestre.

    Maneja errores por códigos de aglomerado inválidos, valores incorrectos en los datos y otros errores inesperados,
    mostrando mensajes de error claros en cada caso.

    Args:
        datos_individuos (list[dict]): Lista de diccionarios con los datos de individuos, donde cada diccionario
                                       representa una persona con claves como 'Año', 'Trimestre', 'Nivel de estudios', etc.

    Returns:
        None
    """
    try:      
        # Obtención de los aglomerados
        aglomerados = get_aglomerados()

        print("Seleccione el primer aglomerado:")
        aglo_1 = seleccionar_aglomerado()

        print("Seleccione el segundo aglomerado:")
        aglo_2 = seleccionar_aglomerado()

        # Obtenención de los datos de la tabla invocando a la función
        tabla = mayores_con_secundario_incompleto(datos_individuos, aglo_1, aglo_2)
        
        # Generación de claves para los aglomerados
        clave_aglo_1 = f"Agl. {aglo_1} ({aglomerados[aglo_1]})"
        clave_aglo_2 = f"Agl. {aglo_2} ({aglomerados[aglo_2]})"

        print("Tabla con porcentaje de personas mayores de edad con secundario incompleto")
        print("-" * 80)
        print(f"{'Año':<6} {'Trim':<6} {clave_aglo_1:<30} {clave_aglo_2:<35}")
        print("-" * 80)

        for fila in tabla:
            aglo_1_valor = f"{fila[clave_aglo_1]:.2f}%"
            aglo_2_valor = f"{fila[clave_aglo_2]:.2f}%"
            print(f"{fila['Año']:<6} {fila['Trimestre']:<6} {aglo_1_valor:<30} {aglo_2_valor:<35}")

    except KeyError as e:
        print(f"Error: El código de aglomerado ingresado no es válido. {e}")
    except ValueError as e:
        print(f"Error: Se produjo un error de valor en los datos. {e}")
    except Exception as e:
        print(f"Error inesperado: {e}")


# CONSULTA 11
def calcular_aglomerados_material_precario(datos, año):
    """
    Devuelve el aglomerado con mayor y menor porcentaje de viviendas 
    de “Material precario” en el último trimestre disponible del año ingresado.

    :Args:    
    año = str(año)
    datos_año = [fila for fila in datos if fila["ANO4"] == año]

    if not datos_año:
        return None
        datos (list[dict]): Lista de diccionarios con los datos.
        año (int): Año seleccionado por el usuario.

    :Returns:
        dict: Diccionario con el trimestre, aglomerado con mayor y menor porcentaje y sus valores.
              Si no hay datos, retorna None.
    """
    try:
        año = str(año)
        datos_año = [fila for fila in datos if fila["ANO4"] == año]

        if not datos_año:
            return None

        trimestres = {int(fila['TRIMESTRE']) for fila in datos_año}
        if not trimestres:
            return None

        ultimo_trim = max(trimestres)
        datos_trim = [fila for fila in datos_año if int(fila['TRIMESTRE']) == ultimo_trim]

        total_hogares = {}
        hogares_precarios = {}

        nombres_aglomerado = get_aglomerados()
        
        for fila in datos_trim:
            aglomerado = fila['AGLOMERADO']
            pondera = int(fila.get('PONDERA', 0))

            total_hogares[aglomerado] = total_hogares.get(aglomerado, 0) + pondera

            if fila.get('MATERIAL_TECHUMBRE') == "Material Precario":
                hogares_precarios[aglomerado] = hogares_precarios.get(aglomerado, 0) + pondera

        porcentajes = {}
        for aglomerado in total_hogares:
            total = total_hogares[aglomerado]
            precarios = hogares_precarios.get(aglomerado, 0)
            if total > 0:
                porcentaje = (precarios / total) * 100
                porcentajes[aglomerado] = porcentaje

        if not porcentajes:
            return None

        aglo_max_codigo = max(porcentajes, key=porcentajes.get)
        aglo_min_codigo = min(porcentajes, key=porcentajes.get)

        # Usamos el diccionario para obtener el nombre del aglomerado
        aglo_max = nombres_aglomerado.get(str(aglo_max_codigo), "Desconocido")
        aglo_min = nombres_aglomerado.get(str(aglo_min_codigo), "Desconocido")

        return {
            "Año": año,
            "Trimestre": ultimo_trim,
            "Aglomerado_max": aglo_max,
            "Porcentaje_max": round(porcentajes[aglo_max_codigo], 2),
            "Aglomerado_min": aglo_min,
            "Porcentaje_min": round(porcentajes[aglo_min_codigo], 2)
        }
    except Exception as e:
        print("Se produjo un error:", e)
        return None



# CONSULTA 12
def calcular_porcentaje_jubilados_habitabilidad_insuficiente(datos_hogar,datos_individuos):
    """
    Retorna para cada aglomerado el porcentaje de jubilados que vivan en una vivienda
    con condición de habitabilidad insuficiente.

    :Args: 
        list[dict]: Lista de diccionarios del archivo hogares.
        list[dict]: Lista de diccionarios del archivo individuos.   
    :Returns: 
        list[dict]: Lista de diccionarios con año, cod de aglomerado y 
        porcentaje de jubilados que vivan con condición de habitalidad insuficiente.
    """
    nombres_aglomerado = get_aglomerados()
    años = set([fila['ANO4'] for fila in datos_individuos])
    resultado = []
   
    for año in años:
        #Filtro los datos de individuo por año, trimestre y Categoria de inactividad ( jubilado).
        datos_individuos_filtrado = [fila for fila in datos_individuos if fila['ANO4'] == año and fila['TRIMESTRE'] == "4" and fila['CAT_INAC'] == "1"]
    
        #Filtro los datos de hogar por por año, triemestre y condicion de habitalidad.
        datos_hogar_filtrado = [fila for fila in datos_hogar if fila['ANO4'] == año and fila['TRIMESTRE'] == "4" and fila['CONDICION_DE_HABITABILIDAD'] == "Insuficiente" ] 
        
        #Se guarda las clave compuesta y el codigo del aglomerado sin repetir con condicion de habitabilidad insuficiente.
        clav_compuesta_datos_hogar = set((fila['CODUSU'],fila['NRO_HOGAR'],fila['AGLOMERADO']) for fila in datos_hogar_filtrado)
        
        aglomerados = set([fila['AGLOMERADO']for fila in datos_individuos_filtrado])

        for aglomerado in aglomerados:
            
            #se filtra por tipo de aglomerado
            datos_filtro_aglomerado = [fila for fila in datos_individuos_filtrado if fila['AGLOMERADO'] == aglomerado]
            #se calcula el total de jubilados para el tipo de aglomerado
            total_jubilados = sum(int(fila['PONDERA']) for fila in datos_filtro_aglomerado) 

            #se calcula el total de jubilados para el tipo de aglomerado con condicion habitabilidad insuficiente, comparando la calve compuesta y el codigo de aglomerado con las guardadas de los datos hogar filtrados.
            total_jubilados_habitabilidad_insuficiente = sum(int(fila['PONDERA']) for fila in datos_filtro_aglomerado if (fila['CODUSU'],fila['NRO_HOGAR'],fila['AGLOMERADO']) in clav_compuesta_datos_hogar )

            resultado.append({
                'Año': año,
                'Aglomerado': aglomerado,
                'Nombre Aglomerado': nombres_aglomerado[aglomerado],
                'Jubilados habitabilidad insuficiente (%)': (total_jubilados_habitabilidad_insuficiente * 100)/total_jubilados if total_jubilados > 0 else 0
            })
    return resultado


# CONSULTA 13
def contar_personas_universitarias_en_habitabilidad_insuficiente(anio):
    """
    Ingresa un anio como parametro y a partir de la informacion del ultimo trimestre de dicho anio,
    informa la cantidad total de personas que hayan cursado nivel universitario o superior y vivan en 
    una vivienda con CONDICION_DE_HABITABILIDAD insuficiente en el trimestre más grande encontrado.
    La cantidad de personas se calcula usando la columna 'PONDERA' para contabilizar a todas las personas 
    que se encuentran encasilladas.
    
    :Args:
        anio (int): Anio de referencia.
    :Returns:
        dict: Diccionario con el anio, trimestre y cantidad total de personas que cumplen 
        ambas condiciones.
    """

    # Se define la carpeta base
    BASE_DIR = Path(__file__).resolve().parent.parent

    # Se define las rutas de los archivos base
    archivo_individuos = BASE_DIR / "files" / "individuos_combinados.csv"
    archivo_hogares = BASE_DIR / "files" / "hogares_combinados.csv"

    # Se inicializan las listas para almacenar los datos leidos
    lista_individuos = []
    lista_hogares = []

    # Se lee y se cargan los datos en la lista previa a los individuos
    with archivo_individuos.open(mode='r', encoding='utf-8') as archivo:
        lector_individuos = csv.DictReader(archivo, delimiter=';')
        for fila in lector_individuos:
            lista_individuos.append(fila)

    # Se lee y se cargan los datos en la lista previa de hogares
    with archivo_hogares.open(mode='r', encoding='utf-8') as archivo:
        lector_hogares = csv.DictReader(archivo, delimiter=';')
        for fila in lector_hogares:
            lista_hogares.append(fila)

    # Se almacenan todos los trimestres de un anio en un SET siempre y cuando se encuentre en el anio establecido por teclado → output:(1,2,..)
    trimestres_en_archivo_segun_anio = set()
    for individuo in lista_individuos:
        if int(individuo['ANO4']) == anio:
            trimestre = int(individuo['TRIMESTRE'])
            trimestres_en_archivo_segun_anio.add(trimestre)

    # Se verifica que exista algún trimestre para ese anio, si no, devuelve un diccionario con variables seteadas por defecto
    if not trimestres_en_archivo_segun_anio:
        print(f"No se encontró información disponible para el año {anio}.")
        return {
            'anio': anio,
            'trimestre': None,
            'cantidad_personas': 0
        }

    # Se determina del set creado, el trimestre más alto (numero)
    trimestre_mas_alto = max(trimestres_en_archivo_segun_anio)

    # Se crea un diccionario de clave compuesta (codusu y nro_hogar) y valor (condicion_de_habitabilidad) → ARCHIVO HOGARES
    diccionario_condicion_hogar = {}
    for hogar in lista_hogares:
        clave_hogar = (hogar.get('CODUSU'), hogar.get('NRO_HOGAR'))
        condicion_habitabilidad = hogar.get('CONDICION_DE_HABITABILIDAD', '')
        diccionario_condicion_hogar[clave_hogar] = condicion_habitabilidad  # Carga del diccionario creado, formato: {(codusu, nro_hogar): condicion_habitabilidad, ...}

    # Se filtran de la lista_individuos inicial el anio y ultimo trimestre (maximo trimestre del set obtenido previamente)
    lista_individuos_filtrados = []
    for individuo in lista_individuos:
        if int(individuo['ANO4']) == anio and int(individuo['TRIMESTRE']) == trimestre_mas_alto:
            lista_individuos_filtrados.append(individuo)

    # Se inicializa en 0 el contador de personas que cumplen los parametros
    contador_personas = 0

    # Se evaluan las condiciones para cada individuo filtrado y se suma según corresponda
    for individuo in lista_individuos_filtrados:
        codusu = individuo.get('CODUSU')
        nro_hogar = individuo.get('NRO_HOGAR')
        nivel_educativo = individuo.get('NIVEL_ED_str', '')
        condicion_habitabilidad = diccionario_condicion_hogar.get((codusu, nro_hogar), '')  # Retorna la condicion de habitabilidad asociada del diccionario creado previamente

        # Se verifica si cumple ambas condiciones. Caso afirmativo, se suma al contador el valor de la columna 'PONDERA'
        if (nivel_educativo == 'Superior o universitario') and (condicion_habitabilidad == 'Insuficiente'):
            pondera = int(individuo.get('PONDERA', '0'))
            contador_personas += pondera

    # Devuelve el diccionario con los datos del: año, trimestre y cantidad de personas calculadas
    return {
        'anio': anio,
        'trimestre': trimestre_mas_alto,
        'cantidad_personas': contador_personas
    }