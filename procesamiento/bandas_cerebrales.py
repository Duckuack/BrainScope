import numpy as np


BANDAS_EEG = {
    "Delta (0.5-4 Hz)": ( 0.5, 4.0 ),
    "Theta (4-8 Hz)": ( 4.0, 8.0 ),
    "Alfa (8-13 Hz)": ( 8.0, 13.0 ),
    "Beta (13-30 Hz)": ( 13.0, 30.0 ),
    "Gamma (>30 Hz)": ( 30.0, 100.0 )
}


def analizar_senal_eeg ( senal, fs ):

    datos = np.asarray ( senal, dtype = float )
    n = len ( datos )

    if n < 4 or fs <= 0:
        raise ValueError ( "La senal no tiene suficientes muestras o la frecuencia es invalida" )

    valor_min = float ( np.min ( datos ) )
    valor_max = float ( np.max ( datos ) )
    amplitud_pp = valor_max - valor_min
    media = float ( np.mean ( datos ) )
    desviacion = float ( np.std ( datos ) )

    senal_centrada = datos - media
    fft_valores = np.fft.rfft ( senal_centrada )
    frecuencias = np.fft.rfftfreq ( n, d = 1.0 / fs )
    magnitud = np.abs ( fft_valores ) * 2.0 / n
    potencia = np.abs ( fft_valores ) ** 2

    mascara_valida = ( frecuencias >= 0.5 ) & ( frecuencias <= min ( 100.0, fs / 2.0 ) )
    potencia_total = float ( np.sum ( potencia [ mascara_valida ] ) )

    porcentajes_bandas = {}

    for nombre_banda, ( f_min, f_max ) in BANDAS_EEG.items ():
        mascara = ( frecuencias >= f_min ) & ( frecuencias < f_max )
        potencia_banda = float ( np.sum ( potencia [ mascara ] ) )

        if potencia_total > 0:
            porcentaje = ( potencia_banda / potencia_total ) * 100.0
        else:
            porcentaje = 0.0

        porcentajes_bandas [ nombre_banda ] = round ( porcentaje, 2 )

    banda_dominante = max ( porcentajes_bandas, key = porcentajes_bandas.get )

    if sum ( mascara_valida ) > 0:
        idx_pico = np.argmax ( magnitud [ mascara_valida ] )
        frecuencia_pico = float ( frecuencias [ mascara_valida ] [ idx_pico ] )
    else:
        frecuencia_pico = 0.0

    observacion = generar_observacion_orientativa ( banda_dominante, frecuencias, magnitud )

    return {
        "minimo": round ( valor_min, 2 ),
        "maximo": round ( valor_max, 2 ),
        "amplitud": round ( amplitud_pp, 2 ),
        "media": round ( media, 2 ),
        "desviacion": round ( desviacion, 2 ),
        "frecuencia_pico": round ( frecuencia_pico, 2 ),
        "banda_dominante": banda_dominante,
        "porcentajes_bandas": porcentajes_bandas,
        "frecuencias": frecuencias,
        "magnitud": magnitud,
        "observacion": observacion
    }


def generar_observacion_orientativa ( banda_dominante, frecuencias, magnitud ):

    descripciones = {
        "Delta (0.5-4 Hz)": "Predominio de ondas lentas (0.5-4 Hz), asociado habitualmente a sueno profundo o reposo marcado.",
        "Theta (4-8 Hz)": "Predominio de actividad Theta (4-8 Hz), vinculada comunmente a somnolencia o relajacion ligera.",
        "Alfa (8-13 Hz)": "Predominio de ritmo Alfa (8-13 Hz), caracteristico de estado de vigilia relajada con ojos cerrados.",
        "Beta (13-30 Hz)": "Predominio de actividad Beta (13-30 Hz), relacionada con concentracion, alerta o actividad cognitiva.",
        "Gamma (>30 Hz)": "Predominio de frecuencias altas (>30 Hz), asociadas a procesamiento sensorial o posible ruido muscular."
    }

    texto_base = descripciones.get ( banda_dominante, "" )

    mascara_60hz = ( frecuencias >= 58.0 ) & ( frecuencias <= 62.0 )
    if np.any ( mascara_60hz ):
        pico_60 = float ( np.max ( magnitud [ mascara_60hz ] ) )
        pico_general = float ( np.max ( magnitud ) )
        if pico_general > 0 and ( pico_60 / pico_general ) > 0.4:
            texto_base += " Nota: Se detecta componente cercano a 60 Hz (posible interferencia electrica)."

    return f"Indicador orientativo: { texto_base }"