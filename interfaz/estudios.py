import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from base_datos.pacientes_db import obtener_pacientes

from base_datos.estudios_db import (
    guardar_estudio,
    obtener_estudios_por_paciente,
    eliminar_estudio
)

class ModuloEstudios:

    def __init__ ( self, contenedor ):

        self.contenedor = contenedor
        self.archivo_csv = None
        self.lista_pacientes = {}

    def self_crear_interfaz ( self ):

#Titulo
        titulo = tk.Label (
            self.cotenedor,
            text = "Registro de estudios EGG",
            font = ( "Arial", 20, "bold" ),
            bg = "#F2F4F7",
            fg = "#243447"
        )

        titulo.pack ( pady = 20 )

#Formulario
        formulario = tk.Frame (
            self.contenedor,
            bg = "#F2F4F7"
        )

        formulario.pack ( pady = 10 )

#Seccion del paciente
        tk.Label (
            formulario,
            text = "Seleccionar paciente:",
            font = ( "Arial", 11 ),
            bg = "#F2F4F7"
        ).grid ( row = 0, column = 0, padx = 10, pady = 10, sticky = "e" )

        self.combo_pacientes = ttk.Combobox (
            formulario,
            width = 35,
            state = "readonly"
        )
        self.combo_pacientes.grid (
            row = 0, column = 1, padx = 10, pady = 10
        )

        self.cargar_pacientes ()
        
#Actualizar lista
        tk.Button (
            formulario,
            text = "Actualizar pacientes",
            command = self.cargar_pacientes
        ).grid ( row = 0, column = 2, padx = 10 )

        