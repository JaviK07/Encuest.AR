# Proyecto: TRABAJO PRÁCTICO INTEGRADOR

## Descripción

Este proyecto consiste en el desarrollo de **Encuest.AR**, una herramienta para buscar y visualizar información proveniente de la Encuesta Permanente de Hogares (EPH).

El procesamiento inicial de los archivos `.txt` de individuos y hogares se realiza en las notebooks `main_individuos.ipynb` y `main_hogares.ipynb`, donde se agregan las columnas necesarias para el análisis posterior.

Las consultas y generación de resultados se realizan en `resultados_consultas.ipynb`.

Además, se desarrolla una **interfaz amigable con Streamlit** que permite visualizar y explorar interactivamente los datos procesados.

---

## Estructura del Proyecto

- **`files/`**: contiene las carpetas con los datasets.
  - `hogares/`: datasets de hogares.
  - `individuos/`: datasets de individuos.
- **`notebooks/`**: notebooks principales.
  - `main_individuos.ipynb`: procesamiento de datasets de individuos.
  - `main_hogares.ipynb`: procesamiento de datasets de hogares.
  - `resultados_consultas.ipynb`: consultas y visualización de resultados.
- **`src/`**: funciones Python para procesar y analizar los archivos.
  - `consultas.py`: funciones para consultas de análisis.
  - `creacion_columnas_hogares.py`: agrega columnas a archivos de hogares.
  - `creacion_columnas_individuos.py`: agrega columnas a archivos de individuos.
  - `lectura.py`: funciones de lectura y guardado de archivos.
- **`streamlit/`**: aplicación web interactiva desarrollada con Streamlit.
  - `inicio.py`: página principal de la app.
  - `pages/`: páginas adicionales de la app.
- `.gitignore`
- `LICENSE`
- `requirements.txt`
- `README.md`

---

El proyecto incluye una aplicación web interactiva construida con Streamlit para visualizar y explorar los resultados.


## Instalación

### 1. Obtener el repositorio

- **Opción 1:** Descargar como archivo ZIP desde GitLab.  
  Desde el botón azul **Code**, seleccionar **Download ZIP**, luego extraer el contenido en tu máquina local.

- **Opción 2:** Clonar el repositorio utilizando:
  ```bash
  git clone https://gitlab.catedras.linti.unlp.edu.ar/python-2025/proyectos/grupo14/code.git

### 2. Crear y activar un entorno virtual

Se recomienda utilizar un entorno virtual para aislar las dependencias del proyecto.

Ejecutar en la terminal:

```bash
python -m venv nombre_entorno
```

En Windows:
```bash
nombre_entorno\Scripts\activate
```


En Mac/Linux:
```bash
source nombre_entorno/bin/activate
```
Una vez activado el entorno, verás (nombre_entorno) al inicio de tu línea de comandos, indicando que está activo.


### 3. Instalar dependencias
Con el entorno virtual activado, instala las dependencias necesarias usando el archivo requirements.txt:
```bash
pip install -r requirements.txt
```

### Ejecución del Programa
Procesa y genera los CSV combinados con columnas agregadas ejecutando las notebooks.
```bash
jupyter notebook notebooks/main_hogares.ipynb
```
```bash
jupyter notebook notebooks/main_individuos.ipynb
```

Ejecuta las celdas del notebook. 
Asegúrate de seguir las instrucciones iniciales para realizar los imports necesarios.

### Ejecución de aplicación web interactiva

Para ejecutar Encuest.AR y explorar los datos procesados de forma interactiva, correr:

```bash
streamlit run streamlit/inicio.py
```

### Observaciones
- Este proyecto fue desarrollado y probado con **Python 3.12.9**, pero debería ser compatible con Python 3.8 o superior. Verifica tu versión ejecutando:
```bash
python --version




