import sqlite3
from pathlib import Path

#Ruta principal
RUTA_PROYECTO = Path ( __file__ ).resolve ().parent.parent

#Ubicacion de la base de datos
RUTA_BD = RUTA_PROYECTO /"datos" / "brainscope.db"


def conectar ():

    RUTA_BD.parent.mkdir ( parents = True, exist_ok = True )
    conexion = sqlite3.connect ( RUTA_BD )
    conexion.execute ( "PRAGMA foreign_keys = ON " )
    return conexion

def crear_tablas ():

    conexion = conectar ()
    cursor = conexion.cursor ()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pacientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            edad INTEGER NOT NULL,
            sexo TEXT NOT NULL,
            historial TEXT,
            fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS estudios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            paciente_id INTEGER NOT NULL,
            fecha_estudio TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            frecuencia_cardiaca REAL,
            frecuencia_respiratoria REAL,
            temperatura REAL,
            presion_arterial TEXT,
            saturacion_oxigeno REAL,
            observaciones TEXT,
            archivo_csv TEXT,
            FOREIGN KEY (paciente_id)
                REFERENCES pacientes(id)
                ON DELETE CASCADE
        )
    """)

    conexion.commit ()
    conexion.close ()
    
