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

    conexion.commit ()
    conexion.close ()
    
