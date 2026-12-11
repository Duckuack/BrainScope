import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from base_datos.pacientes_db import obtener_pacientes
from base_datos.estudios_db import obtener_estudios_por_paciente
from procesamiento.lectura_csv import leer_csv_eeg
from reportes.generar_reporte import construir_texto_reporte, guardar_reporte_txt


class ModuloReportes:

    def __init__ ( self, contenedor ):

        self.contenedor = contenedor
        self.lista_pacientes = []
        self.lista_estudios = []
        self.texto_reporte_actual = ""

        self.crear_interfaz ()
        self.cargar_pacientes ()

    def crear_interfaz ( self ):

        tk.Label (
            self.contenedor,
            text = "Generacion de Reportes Clinicos EEG",
            font = ( "Arial", 20, "bold" ),
            bg = "#F2F4F7",
            fg = "#243447"
        ).pack ( anchor = "w", padx = 20, pady = ( 12, 6 ) )

        panel_controles = tk.Frame ( self.contenedor, bg = "white", bd = 1, relief = "solid" )
        panel_controles.pack ( fill = "x", padx = 20, pady = 4 )

        fila_selectores = tk.Frame ( panel_controles, bg = "white" )
        fila_selectores.pack ( fill = "x", padx = 12, pady = 10 )

        tk.Label (
            fila_selectores,
            text = "Paciente:",
            font = ( "Arial", 9, "bold" ),
            bg = "white",
            fg = "#243447"
        ).pack ( side = "left", padx = ( 0, 5 ) )

        self.combo_pacientes = ttk.Combobox ( fila_selectores, state = "readonly", width = 18 )
        self.combo_pacientes.pack ( side = "left", padx = ( 0, 12 ) )
        self.combo_pacientes.bind ( "<<ComboboxSelected>>", self.al_seleccionar_paciente )

        tk.Label (
            fila_selectores,
            text = "Estudio:",
            font = ( "Arial", 9, "bold" ),
            bg = "white",
            fg = "#243447"
        ).pack ( side = "left", padx = ( 0, 5 ) )

        self.combo_estudios = ttk.Combobox ( fila_selectores, state = "readonly", width = 26 )
        self.combo_estudios.pack ( side = "left", padx = ( 0, 12 ) )
        self.combo_estudios.bind ( "<<ComboboxSelected>>", self.generar_vista_previa )

        tk.Button (
            fila_selectores,
            text = "Exportar TXT",
            font = ( "Arial", 9, "bold" ),
            bg = "#243447",
            fg = "white",
            relief = "flat",
            padx = 12,
            pady = 4,
            command = self.exportar_reporte
        ).pack ( side = "right" )

        panel_preview = tk.Frame ( self.contenedor, bg = "white", bd = 1, relief = "solid" )
        panel_preview.pack ( fill = "both", expand = True, padx = 20, pady = ( 6, 16 ) )

        scrollbar = tk.Scrollbar ( panel_preview )
        scrollbar.pack ( side = "right", fill = "y" )

        self.area_texto = tk.Text (
            panel_preview,
            font = ( "Consolas", 9 ),
            bg = "white",
            fg = "#1C2833",
            wrap = "word",
            yscrollcommand = scrollbar.set,
            padx = 12,
            pady = 10
        )
        self.area_texto.pack ( fill = "both", expand = True )
        scrollbar.config ( command = self.area_texto.yview )

    def cargar_pacientes ( self ):

        try:
            pacientes = obtener_pacientes ()
        except Exception as e:
            messagebox.showerror ( "Error", f"No se pudieron cargar los pacientes:\n{ e }" )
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
            messagebox.showerror ( "Error", f"No se pudieron cargar los estudios:\n{ e }" )
            return

        self.lista_estudios = estudios
        self.combo_estudios.set ( "" )

        if not estudios:
            self.combo_estudios [ "values" ] = []
            self.mostrar_texto ( "Este paciente aun no tiene estudios registrados para generar un reporte." )
            self.texto_reporte_actual = ""
            return

        opciones = []
        for e in estudios:
            nombre_archivo = os.path.basename ( str ( e [ -1 ] ) ) if e [ -1 ] else "Sin archivo"
            opciones.append ( f"ID { e [ 0 ] } | { nombre_archivo }" )

        self.combo_estudios [ "values" ] = opciones
        self.combo_estudios.current ( 0 )
        self.generar_vista_previa ()

    def generar_vista_previa ( self, event = None ):

        idx_pac = self.combo_pacientes.current ()
        idx_est = self.combo_estudios.current ()

        if idx_pac < 0 or idx_est < 0 or not self.lista_estudios:
            return

        paciente = self.lista_pacientes [ idx_pac ]
        estudio = self.lista_estudios [ idx_est ]
        ruta_csv = estudio [ -1 ]

        try:
            datos_eeg = leer_csv_eeg ( ruta_csv )
            self.texto_reporte_actual = construir_texto_reporte ( paciente, estudio, datos_eeg )
            self.mostrar_texto ( self.texto_reporte_actual )
        except Exception as e:
            self.texto_reporte_actual = ""
            self.mostrar_texto ( f"No se pudo generar el reporte:\n{ e }" )

    def mostrar_texto ( self, contenido ):

        self.area_texto.config ( state = "normal" )
        self.area_texto.delete ( "1.0", tk.END )
        self.area_texto.insert ( "1.0", contenido )
        self.area_texto.config ( state = "disabled" )

    def exportar_reporte ( self ):

        if not self.texto_reporte_actual:
            messagebox.showwarning ( "Sin reporte", "Selecciona un paciente y un estudio valido primero." )
            return

        idx_pac = self.combo_pacientes.current ()
        idx_est = self.combo_estudios.current ()
        paciente = self.lista_pacientes [ idx_pac ]
        estudio = self.lista_estudios [ idx_est ]

        nombre_sugerido = f"Reporte_EEG_Pac{ paciente [ 0 ] }_Est{ estudio [ 0 ] }.txt"

        ruta_guardado = filedialog.asksaveasfilename (
            title = "Guardar reporte EEG",
            defaultextension = ".txt",
            initialfile = nombre_sugerido,
            filetypes = [ ( "Archivo de texto", "*.txt" ), ( "Todos los archivos", "*.*" ) ]
        )

        if not ruta_guardado:
            return

        try:
            guardar_reporte_txt ( ruta_guardado, self.texto_reporte_actual )
            messagebox.showinfo ( "Reporte exportado", f"El reporte se guardo correctamente en:\n{ ruta_guardado }" )
        except Exception as e:
            messagebox.showerror ( "Error al guardar", f"No se pudo guardar el archivo:\n{ e }" )