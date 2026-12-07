import os 
import tkinter as tk
from tkinter import ttk, messagebox

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

from base_datos.pacientes_db import obtener_pacientes
from base_datos.estudios_db import obtener_estudios_por_paciente
from procesamiento.lectura_csv import leer_csv_eeg

class ModuloGraficador:

    def __init__ ( self, contenedor ):
        self.contenedor = contenedor
        self.lista_pacientes = []
        self.lista_estudios = []
        self.datos_eeg_actual = None
        self.vars_canales = {}

        self.crear_interfaz ()
        self.cargar_pacientes ()

    def crear_interfaz ( self ):

        tk.Label (
            self.contenedor,
            text = "Analisis y visualizacion de EEG",
            font = ( "Arial", 20, "bold" ),
            bg = "#F2F4F7",
            fg = "#243447"
        ).pack ( anchor = "w", padx = 25, pady = ( 20, 10 ) )

        panel_controles = tk.Frame ( self.contenedor, bg = "white", bd = 1, relief = "solid" )
        panel_controles.pack ( fill = "x", padx = 25, pady = 5 )

        fila_selectores = tk.Frame ( panel_controles, bg = "white" )
        fila_selectores.pack ( fill = "x", padx = 15, pady = 12 )

        tk.Label (
            fila_selectores,
            text = "paciente",
            font = ( "Arial", 10, "bold" ),
            bg = "#F2F4F7",
            fg = "#243447"
        ).pack ( side = "left", padx = ( 0, 5 ) )

        self.combo_pacientes = ttk.Combobox ( fila_selectores, state = "readonly", width = 28 )
        self.combo_pacientes.pack ( side = "left", padx = ( 0, 20 ) )
        self.combo_pacientes.bind ( "<<Combobox Selected>>", self.al_seleccionar_paciente )

        tk.Label (
            fila_selectores,
            text = "Estudio EEG",
            font = ( "Arial", 10, "bold" ),
            bg = "white",
            fg = "#243447"
        ).pack ( side = "left", padx = ( 0, 5 ) )

        self.combo_estudios = ttk.Combobox ( fila_selectores, state = "readonly", width = 35 )
        self.combo_estudios.pack ( side = "left", padx = ( 0, 15 ) )
        self.combo_estudios.bind ( "<<ComboboxSelected", self.al_seleccionar_estudio )

        tk.Button (
            fila_selectores,
            text = "Actualizar grafica",
            font = ( "Arial", 10, "bold" ),
            bg = "#243447",
            fg = "white",
            relief = "flat",
            pdx = 12,
            pdy = 4,
            command = self.cargar_y_graficar_estudio
        ).pack ( side = "left" )
