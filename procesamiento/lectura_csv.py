import os 
import pandas as pd
import numpy as np

def leer_csv_eeg ( ruta_archivo, frecuencia_muestreo = 250.0 ):

    """ Lee un archivo CSV de señales EEG y devuelve el tiempo y los canales"""

    if not ruta_archivo or not os.path.exists ( ruta_archivo ):
        raise FileNotFoundError ( "No se encontro el archivo especificado" )

    if not ruta_archivo.lower ( ).endswith ( ".csv" ):
        raise ValueError ( "El archivo seleccionado no es .csv" )

#Leer csv
    try:
        df = pd.read_csv ( ruta_archivo )

    except pd.errors.EmptyDataError:
        raise ValueError ( "El archivo CSV esta completamente vacio" )

    except Exception as e:
        raise ValueError ( f"Error al leer el formato del archivo: { e }" )

#Comprobacion del archivo
    if df.empty or len ( df.columns ) == 0:
        raise ValueError ( "El archivo CSV no tiene registros validos" )

    df.columns = [ str ( col ).strip () for col in df.columns ]

    for col in df.columns:
        df [ col ] = pd.to_numeric ( df [ col ], errors = "coerce" )

    df.dropna ( how = "all", inplace = True )

    if df.isnull ().values.any ():
        df = df.interpolate ( method = "linear").bfill (). ffill ()
        if df.isnull ().values.any ():
            raise ValueError ( "El archivo contiene valores no numericos o corruptos" )

    posibles_nombres_tiempo = { "tiempo", "time", "t", "segundos", "seconds", "timestamp" }
    col_tiempo = None

    for col in df.columns:
        if col.lower () in posibles_nombres_tiempo:
            col_tiempo = col
            break

    if col_tiempo is not None:
        tiempo = df [ col_tiempo ].to_numpy ( dtype = float )
        columnas_canales = [ c for c in df.columns if c != col_tiempo ]

        if len ( tiempo ) > 1 and ( tiempo [ 1 ] - tiempo [ 0 ] ) > 0:
            frecuencia_estimada = round ( 1.0 / ( tiempo [ 1 ] - tiempo [ 0 ] ), 2 ) 
        else: 
            frecuencia_estimada = frecuencia_muestreo

    else: 
        columnas_canales = list ( df.columns )
        num_muestras = len ( df )
        tiempo = np.arange ( num_muestras ) / float ( frecuencia_muestreo )
        frecuencia_estimada = frecuencia_muestreo

    if not columnas_canales:
        raise ValueError ( "No se encontraron columnas de canales EEG en el archivo" )

    canales = {
        canal: df [ canal ].to_numpy ( dtype = float )
        for canal in columnas_canales
    }

    return {
        "tiempo": tiempo,
        "canales": canales,
        "nombre_canales": columnas_canales,
        "frecuecnia_estimada": frecuencia_estimada,
        "num_muestras": len ( tiempo ),
    }