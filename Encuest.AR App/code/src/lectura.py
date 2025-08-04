from pathlib import Path
import csv


def leer_archivos(carpeta):
    """
    Lee los dataset .txt y devuelve sus registros.
    
    Args: 
        carpeta (str): ruta a la carpeta que contiene los dataset.
    Returns:
        list: lista de diccionarios con los registros.
    """
    carpeta = Path(carpeta)
    datos = []

    try:
        if not carpeta.exists():
            raise FileNotFoundError("La carpeta no existe")
        
    
        for archivo in carpeta.glob("*.txt"):
            try:
                with archivo.open(mode= 'r', encoding= 'utf-8') as f:
                    csv_reader = csv.DictReader(f, delimiter = ';')
                    for fila in csv_reader:
                        datos.append(fila)
                        
            except csv.Error as e:
                print(f"Error en el formato del archivo: {e}")
            
    except Exception as e:
        print(f"Se produjo un error: {e}")
    
    return datos


def guardar_dataset(dataset, csv_combinado):
    """"
    guardar un dataset combinado en un csv
    
    Args:
        dataset (list): lista de diccionarios.
        csv_combinado (str): ruta donde se guardó el archivo.
    
    Returns:
        str: La ruta del archivo si se guardó correctamente, None si hubo un error.
    """
    
    if not dataset:
        print("El dataset está vacío.")
        return None
    
    try:
        with open(csv_combinado, mode='w', encoding='utf-8', newline='') as f:
        # Newline se usa para evitar líneas en blanco al escribir el archivo CSV
            writer = csv.DictWriter(f, fieldnames=dataset[0].keys(), delimiter=';')
            writer.writeheader()
            writer.writerows(dataset)
        return csv_combinado
    
    except Exception as e:
        print(f"Error al guardar el archivo: {e}")
        return None

