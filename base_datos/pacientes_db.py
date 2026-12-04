from base_datos.conexion import conectar

def generar_id_paciente ( id_numerico ):

    return f"PAC-{ id_numerico: }" 

def guardar_paciente ( nombre, edad, sexo, historial ):

    conexion = conectar ()
    cursor = conexion.cursor ()

    cursor.execute ("""
        INSERT INTO pacientes (nombre, sexo, edad, historial)
        VALUES (?, ?, ?, ? )
    """, ( nombre, edad, sexo, historial ) )

    conexion.commit ()
    paciente_id = cursor.lastrowid
    conexion.close ()

    return paciente_id

def obtener_pacientes ():

    conexion = conectar ()
    cursor = conexion.cursor ()

    cursor.execute ( """
        SELECT id, nombre, edad, sexo, historial, fecha_registro
        FROM pacientes
        ORDER BY id ASC
    """)

    pacientes = cursor.fetchall ()
    conexion.close ()

    return pacientes

def obtener_pacientes_por_id ( paciente_id ):

    conexion = conectar ()
    cursor = conexion.cursor ()

    cursor.execute ("""
        SELECT id, nombre, edad, sexo, historial, fecha_registro
        FROM pacientes
        WHERE id = ?
    """, ( paciente_id, ) )

    paciente = cursor.fetchone ()
    conexion.close ()

    return paciente

def actualizar_paciente (paciente_id, nombre, edad, sexo, historial ):

    conexion = conectar ()
    cursor = conexion.cursor ()

    cursor.execute ("""
        UPDATE pacientes
        SET nombre = ?, edad = ?, sexo = ?, historial = ?
        WHERE id = ?
    """, ( nombre, edad, sexo, historial, paciente_id ) )

    conexion.commit ()
    conexion.close ()

def eliminar_paciente ( paciente_id ):

    conexion = conectar ()
    cursor = conexion.cursor ()

    cursor.execute ("""
        DELETE FROM pacientes
        WHERE id = ?
    """, ( paciente_id, ) )

    conexion.commit ()
    conexion.close ()



