import os
from datetime import datetime
from procesamiento.bandas_cerebrales import analizar_senal_eeg


def construir_texto_reporte ( paciente, estudio, datos_eeg ):

    fecha_emision = datetime.now ().strftime ( "%Y-%m-%d %H:%M:%S" )
    nombre_archivo = os.path.basename ( str ( estudio [ -1 ] ) ) if estudio [ -1 ] else "Sin archivo"

    lineas = [
        "                    BRAINSCOPE - REPORTE DE ESTUDIO EEG               ",
        f"Fecha de emision del reporte : { fecha_emision }",
        "",
        "DATOS DEL PACIENTE",
        "----------------------------------------------------------------------",
        f"ID Paciente   : { paciente [ 0 ] }",
        f"Nombre        : { paciente [ 1 ] }",
        f"Edad          : { paciente [ 3 ] } años",
        f"Sexo          : { paciente [ 2 ] }",
        f"Observaciones : { paciente [ 4 ] if len ( paciente ) > 4 and paciente [ 4 ] else 'Ninguna' }",
        "",
        "DATOS DEL ESTUDIO Y SIGNOS VITALES",
        "----------------------------------------------------------------------",
        f"ID Estudio              : { estudio [ 0 ] }",
        f"Fecha de registro       : { estudio [ 2 ] }",
        f"Frecuencia cardiaca     : { estudio [ 3 ] } lpm",
        f"Frecuencia respiratoria : { estudio [ 4 ] } rpm",
        f"Temperatura             : { estudio [ 5 ] } °C",
        f"Presion arterial        : { estudio [ 6 ] } mmHg",
        f"Saturacion de oxigeno   : { estudio [ 7 ] } %",
        f"Archivo EEG asociado    : { nombre_archivo }",
        f"Observaciones clinicas  : { estudio [ 8 ] if estudio [ 8 ] else 'Ninguna' }",
        "",
        "PARAMETROS DE LA SENAL EEG",
        "----------------------------------------------------------------------",
        f"Frecuencia de muestreo  : { datos_eeg [ 'frecuencia_estimada' ] } Hz",
        f"Total de muestras       : { datos_eeg [ 'num_muestras' ] }",
        f"Duracion aproximada     : { round ( datos_eeg [ 'num_muestras' ] / datos_eeg [ 'frecuencia_estimada' ], 2 ) } segundos",
        "",
        "ANALISIS ESTADISTICO Y ESPECTRAL POR CANAL (FFT)",
        "----------------------------------------------------------------------"
    ]

    fs = datos_eeg [ "frecuencia_estimada" ]
    canales = datos_eeg [ "canales" ]

    for nombre_canal, senal in canales.items ():
        res = analizar_senal_eeg ( senal, fs )
        bandas = res [ "porcentajes_bandas" ]

        lineas.extend ( [
            f"\n[ Canal: { nombre_canal } ]",
            f"  - Minimo / Maximo      : { res [ 'minimo' ] } µV  /  { res [ 'maximo' ] } µV",
            f"  - Amplitud pico a pico : { res [ 'amplitud' ] } µV",
            f"  - Media / Desv. Est.   : { res [ 'media' ] } µV  /  { res [ 'desviacion' ] } µV",
            f"  - Frecuencia dominante : { res [ 'frecuencia_pico' ] } Hz ({ res [ 'banda_dominante' ] })",
            "  - Distribucion de potencia por bandas:",
            f"      * Delta (0.5-4 Hz) : { bandas [ 'Delta (0.5-4 Hz)' ] } %",
            f"      * Theta (4-8 Hz)   : { bandas [ 'Theta (4-8 Hz)' ] } %",
            f"      * Alfa (8-13 Hz)   : { bandas [ 'Alfa (8-13 Hz)' ] } %",
            f"      * Beta (13-30 Hz)  : { bandas [ 'Beta (13-30 Hz)' ] } %",
            f"      * Gamma (>30 Hz)   : { bandas [ 'Gamma (>30 Hz)' ] } %",
            f"  - Nota orientativa     : { res [ 'observacion' ] }"
        ] )
        
    return "\n".join ( lineas )


def guardar_reporte_txt ( ruta_destino, contenido_texto ):

    with open ( ruta_destino, "w", encoding = "utf-8" ) as archivo:
        archivo.write ( contenido_texto )