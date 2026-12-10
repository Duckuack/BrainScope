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

        self.combo_pacientes = ttk.Combobox ( fila_selectores, state = "readonly", width = 22 )
        self.combo_pacientes.pack ( side = "left", padx = ( 0, 20 ) )
        self.combo_pacientes.bind ( "<<Combobox Selected>>", self.al_seleccionar_paciente )

        tk.Label (
            fila_selectores,
            text = "Estudio EEG",
            font = ( "Arial", 10, "bold" ),
            bg = "white",
            fg = "#243447"
        ).pack ( side = "left", padx = ( 0, 5 ) )

        self.combo_estudios = ttk.Combobox ( fila_selectores, state = "readonly", width = 28 )
        self.combo_estudios.pack ( side = "left", padx = ( 0, 15 ) )
        self.combo_estudios.bind ( "<<ComboboxSelected>>", self.al_seleccionar_estudio )

        tk.Button (
            fila_selectores,
            text = "Actualizar grafica",
            font = ( "Arial", 10, "bold" ),
            bg = "#243447",
            fg = "white",
            relief = "flat",
            padx = 12,
            pady = 4,
            command = self.cargar_y_graficar_estudios
        ).pack ( side = "left" )

        self.frame_canales = tk.Frame ( panel_controles, bg = "white" )
        self.frame_canales.pack ( fill = "x", padx = 15, pady = ( 0, 10 ) )

        self.frame_grafica = tk.Frame ( self.contenedor, bg = "white", bd = 1, relief = "solid" )
        self.frame_grafica.pack ( fill = "both", expand = True, padx = 25, pady = ( 10, 20 ) )

        self.figura = Figure ( figsize = ( 8, 4.2 ), dpi = 100 )
        self.ax =self.figura.add_subplot ( 111 )
        self.ax.set_title ( "Seleccione un paciente y un estudio para visualizar" )
        self.ax.set_xlabel ( "Tiempo (s)")
        self.ax.set_ylabel ( "Amplitud ( µV )" )
        self.ax.grid ( True, linestyle = "--", alpha = 0.5 )

        self.canvas = FigureCanvasTkAgg ( self.figura, master = self.frame_grafica )
        self.canvas.draw ()
        self.canvas.get_tk_widget ().pack ( fill = "both", expand = True )

        toolbar = NavigationToolbar2Tk ( self.canvas, self.frame_grafica )
        toolbar.update ()

    def cargar_pacientes ( self ):

        try:
            pacientes = obtener_pacientes ()
        except Exception as e:
            messagebox.shoeerror ( "Error", f"No se pudieron cargar los pacientes: { e }" )
            return

        self.lista_pacientes = pacientes
        nombres = [ f"{ p [ 0 ] } - { p [ 1 ] }" for p in pacientes ]
        self.combo_pacientes [ "values" ] = nombres

        if nombres:
            self.combo_pacientes.current ( 0 )
            self.al_seleccionar_paciente ()

    def al_seleccionar_paciente ( self, event = None ):

        indice = self.combo_pacientes.current ()
        if indice < 0 or not self.lista_pacientes:
            return

        paciente_id = self.lista_pacientes [ indice ] [ 0 ]
        try:
            estudios = obtener_estudios_por_paciente ( paciente_id )
        except Exception as e:
            messagebox.showerror ( "Error", f"No se pueden cargar los estudios: { e }" )
            return

        self.lista_estudios = estudios
        self.combo_estudios.set ( "" )
        self.limpiar_canales ()

        if not estudios:
            self.combo_estudios [ "values" ] = []
            self.limpiar_grafica ( "Este paciente aun no tiene estudios registrdos" )
            return

        opciones = []
        for e in estudios:
            nombre_archivo = os.path.basename ( str ( e [ -1 ] ) ) if e [ -1 ] else "Sin archivo"
            opciones.append ( f"ID { e [ 0 ] } | { e [ 2 ] } 1 { nombre_archivo } " )

        self.combo_estudios [ "values" ] = opciones
        self.combo_estudios.current ( 0 )
        self.cargar_y_graficar_estudios ()

    def al_seleccionar_estudio ( self, event = None ):
        
        self.cargar_y_graficar_estudios ()

    def limpiar_canales ( self ):

        for widget in self.frame_canales.winfo_children ():
            widget.destroy ()
        self.vars_canales.clear ()

    def crear_controles_canales ( self, nombres_canales ):
        
        self.limpiar_canales ()

        tk.Label (
            self.frame_canales,
            text = "Canales visibles",
            font = ( "Arial", 9, "bold" ),
            bg = "white",
            fg = "#526477"
        ).pack ( side = "left", padx = ( 0, 10 ) )

        for canal in nombres_canales:

            var = tk.BooleanVar ( value = True )
            self.vars_canales [ canal ] = var
            chk = tk.Checkbutton (
                self.frame_canales,
                text = canal,
                variable = var,
                bg = "white",
                command = self.actualizar_dibujo
            )
            chk.pack ( side = "left", padx = 6 )

    def cargar_y_graficar_estudios ( self ):

        indice= self.combo_estudios.current ()
        if indice < 0 or not self.lista_estudios:
            return

        estudio = self.lista_estudios [ indice ]
        ruta_csv = estudio [ -1 ]

        try:
            self.datos_eeg_actual = leer_csv_eeg ( ruta_csv )
            self.crear_controles_canales ( self.datos_eeg_actual ["nombre_canales"] )
            self.actualizar_dibujo ()

        except Exception as e:
            self.datos_eeg_actual = None
            self.limpiar_canales ()
            self.limpiar_grafica ( f"No se pudo leer el archivo EEG: \n{e}" )
            messagebox.showwarning ( "Aviso de lectura", f"Error al cargar el CSV: \n{e}" )

    def actualizar_dibujo ( self ):

        if not self.datos_eeg_actual:
            return

        tiempo = self.datos_eeg_actual [ "tiempo" ]
        canales = self.datos_eeg_actual [ "canales" ]

        self.ax.clear ()

        canales_seleccionados = [
            nombre for nombre, var in self.vars_canales.items () if var.get ()
        ]

        if not canales_seleccionados:
            self.ax.set_title ( "Seleccione al menos un canal para visualizar" )

        else:
            desplazamiento = 0
            paso = 80

            for nombre in canales_seleccionados:
                senal = canales [ nombre ]
                self.ax.plot ( tiempo, senal + desplazamiento, label = nombre, linewidth = 1.0 )
                desplazamiento -= paso

            self.ax.set_title (
                f"Registro EEG (Fs: { self.datos_eeg_actual ['frecuencia_estimada' ]} Hz | "
                f"Muestras: { self.datos_eeg_actual ['num_muestras']} )"
            )
            self.ax.legend ( loc = "upper right", fontsize = 8 )

        self.ax.set_xlabel ( "Tiempo (segundos)" )
        self.ax.set_ylabel ( "Amplitud relatica (µV)" )
        self.ax.grid ( True, linestyle = "--", alpha = 0.5 )
        self.figura.tight_layout ()
        self.canvas.draw ()

    def limpiar_grafica ( self, mensaje ):

        self.ax.clear ()
        self.ax.set_title ( mensaje )
        self.ax.set_xlabel ( "Tiempo (s)" )
        self.ax.set_ylabel ( "Amplitud (µV)" )
        self.ax.grid ( True, linestyle = "--", alpha = 0.5 )
        self.canvas.draw ()