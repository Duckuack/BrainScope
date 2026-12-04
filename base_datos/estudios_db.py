from base_datos.conexion import conectar

def guardar_estudio (
        paciente_id,
        frecuencia_cardiaca,
        frecuencia_respiratoria,
        temperatura,
        presion_arterial,
        saturacion_oxigeno,
        observaciones,
        archivo_csv
    ):
    conexion = conectar ()
    cursor = conexion.cursor ()

    cursor.execute ("""
        INSERT INTO estudios (
        paciente_id,
        frecuencia_cardiaca,
        frecuencia_respiratoria,
        temperatura,
        presion_arterial,
        saturacion_oxigeno,
        observaciones,
        archivo_csv
        )
        VALUES ( ?, ?, ?, ?, ?, ?, ?, ? )
        """, (
            paciente_id,
            frecuencia_cardiaca,
            frecuencia_respiratoria,
            temperatura,
            presion_arterial,
            saturacion_oxigeno,
            observaciones,
            archivo_csv
        ))

    conexion.commit ()
    estudio_id = cursor.lastrowid
    conexion.close ()

    return estudio_id

def obtener_estudios_por_paciente ( paciente_id ):
    conexion = conectar ()
    cursor = conexion.cursor ()

    cursor.execute ("""
        SELECT *
        FROM estudios
        WHERE paciente_id = ?
        ORDER BY fecha_estudios DESC
    """, ( paciente_id, ) )

    estudios = cursor.fetchall ()
    conexion.close ()

    return estudios

def eliminar_estudio ( estudio_id ):
    conexion = conectar ()
    cursor = conexion.cursor ()

    cursor.execute ("""
        DELETE FROM estudios
        WHERE id = ?
    """, ( estudio_id, ) )

    conexion.commit ()
    conexion.close ()