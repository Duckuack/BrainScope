import os
import tkinter as tk
from tkinter import ttk, messagebox

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from base_datos.pacientes_db import obtener_pacientes
from base_datos.estudios_db import obtener_estudios_por_paciente
from procesamiento.lectura_csv import leer_csv_eeg
from procesamiento.bandas_cerebrales import analizar_senal_eeg


class ModuloAnalisis:

    def __init__ ( self, contenedor ):

        self.contenedor = contenedor
        self.lista_pacientes = []
        self.lista_estudios = []
        self.datos_eeg = None

        self.crear_interfaz ()
        self.cargar_pacientes ()

    def crear_interfaz ( self ):

        tk.Label (
            self.contenedor,
            text = "Analisis Espectral y Bandas EEG",
            font = ( "Arial", 20, "bold" ),
            bg = "#F2F4F7",
            fg = "#243447"
        ).pack ( anchor = "w", padx = 20, pady = ( 12, 6 ) )

        panel_controles = tk.Frame ( self.contenedor, bg = "white", bd = 1, relief = "solid" )
        panel_controles.pack ( fill = "x", padx = 20, pady = 4 )

        fila_selectores = tk.Frame ( panel_controles, bg = "white" )
        fila_selectores.pack ( fill = "x", padx = 10, pady = 8 )

        tk.Label (
            fila_selectores,
            text = "Paciente:",
            font = ( "Arial", 9, "bold" ),
            bg = "white",
            fg = "#243447"
        ).pack ( side = "left", padx = ( 0, 4 ) )

        self.combo_pacientes = ttk.Combobox ( fila_selectores, state = "readonly", width = 15 )
        self.combo_pacientes.pack ( side = "left", padx = ( 0, 10 ) )
        self.combo_pacientes.bind ( "<<ComboboxSelected>>", self.al_seleccionar_paciente )

        tk.Label (
            fila_selectores,
            text = "Estudio:",
            font = ( "Arial", 9, "bold" ),
            bg = "white",
            fg = "#243447"
        ).pack ( side = "left", padx = ( 0, 4 ) )

        self.combo_estudios = ttk.Combobox ( fila_selectores, state = "readonly", width = 22 )
        self.combo_estudios.pack ( side = "left", padx = ( 0, 10 ) )
        self.combo_estudios.bind ( "<<ComboboxSelected>>", self.al_seleccionar_estudio )

        tk.Label (
            fila_selectores,
            text = "Canal:",
            font = ( "Arial", 9, "bold" ),
            bg = "white",
            fg = "#243447"
        ).pack ( side = "left", padx = ( 0, 4 ) )

        self.combo_canal = ttk.Combobox ( fila_selectores, state = "readonly", width = 10 )
        self.combo_canal.pack ( side = "left", padx = ( 0, 10 ) )
        self.combo_canal.bind ( "<<ComboboxSelected>>", self.ejecutar_analisis )

        tk.Button (
            fila_selectores,
            text = "Analizar",
            font = ( "Arial", 9, "bold" ),
            bg = "#243447",
            fg = "white",
            relief = "flat",
            padx = 10,
            pady = 3,
            command = self.ejecutar_analisis
        ).pack ( side = "right" )

        panel_resultados = tk.Frame ( self.contenedor, bg = "white", bd = 1, relief = "solid" )
        panel_resultados.pack ( fill = "x", padx = 20, pady = 4 )

        self.lbl_estadisticas = tk.Label (
            panel_resultados,
            text = "Min: -- µV  |  Max: -- µV  |  Amplitud: -- µV  |  Media: -- µV  |  Desv. Est: -- µV  |  Frec. Pico: -- Hz",
            font = ( "Arial", 9, "bold" ),
            bg = "white",
            fg = "#243447",
            wraplength = 720,
            justify = "left"
        )
        self.lbl_estadisticas.pack ( anchor = "w", padx = 12, pady = ( 6, 2 ) )

        self.lbl_observacion = tk.Label (
            panel_resultados,
            text = "Selecciona un estudio y un canal para calcular el espectro FFT y bandas cerebrales.",
            font = ( "Arial", 9 ),
            bg = "white",
            fg = "#526477",
            wraplength = 720,
            justify = "left"
        )
        self.lbl_observacion.pack ( anchor = "w", padx = 12, pady = ( 2, 6 ) )

        self.frame_grafica = tk.Frame ( self.contenedor, bg = "white", bd = 1, relief = "solid" )
        self.frame_grafica.pack ( fill = "both", expand = True, padx = 20, pady = ( 4, 15 ) )

        self.figura = Figure ( figsize = ( 8, 3.8 ), dpi = 100 )
        self.canvas = FigureCanvasTkAgg ( self.figura, master = self.frame_grafica )
        self.canvas.draw ()
        self.canvas.get_tk_widget ().pack ( fill = "both", expand = True )

    def cargar_pacientes ( self ):

        try:
            pacientes = obtener_pacientes ()
        except Exception as e:
            messagebox.showerror ( "Error", f"No se pudieron cargar los pacientes: { e }" )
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
            messagebox.showerror ( "Error", f"No se pudieron cargar los estudios: { e }" )
            return

        self.lista_estudios = estudios
        self.combo_estudios.set ( "" )
        self.combo_canal.set ( "" )
        self.combo_canal [ "values" ] = []

        if not estudios:
            self.combo_estudios [ "values" ] = []
            self.limpiar_vista ( "Este paciente aun no tiene estudios registrados" )
            return

        opciones = []
        for e in estudios:
            nombre_archivo = os.path.basename ( str ( e [ -1 ] ) ) if e [ -1 ] else "Sin archivo"
            opciones.append ( f"ID { e [ 0 ] } | { nombre_archivo }" )

        self.combo_estudios [ "values" ] = opciones
        self.combo_estudios.current ( 0 )
        self.al_seleccionar_estudio ()

    def al_seleccionar_estudio ( self, event = None ):

        indice = self.combo_estudios.current ()
        if indice < 0 or not self.lista_estudios:
            return

        ruta_csv = self.lista_estudios [ indice ] [ -1 ]

        try:
            self.datos_eeg = leer_csv_eeg ( ruta_csv )
        except Exception as e:
            self.datos_eeg = None
            messagebox.showwarning ( "Error de lectura", f"No se pudo leer el archivo CSV:\n{ e }" )
            return

        canales = self.datos_eeg.get ( "nombre_canales" ) or self.datos_eeg.get ( "nombres_canales" ) or list ( self.datos_eeg [ "canales" ].keys () )
        self.combo_canal [ "values" ] = canales

        if canales:
            self.combo_canal.current ( 0 )
            self.ejecutar_analisis ()

    def ejecutar_analisis ( self, event = None ):

        if not self.datos_eeg:
            return

        canal = self.combo_canal.get ()
        if not canal or canal not in self.datos_eeg [ "canales" ]:
            return

        senal = self.datos_eeg [ "canales" ] [ canal ]
        fs = self.datos_eeg [ "frecuencia_estimada" ]

        try:
            res = analizar_senal_eeg ( senal, fs )
        except Exception as e:
            messagebox.showerror ( "Error en analisis", f"No se pudo analizar la senal:\n{ e }" )
            return

        self.lbl_estadisticas.config (
            text = (
                f"Min: { res [ 'minimo' ] } µV  |  "
                f"Max: { res [ 'maximo' ] } µV  |  "
                f"Amplitud: { res [ 'amplitud' ] } µV  |  "
                f"Media: { res [ 'media' ] } µV  |  "
                f"Desv. Est: { res [ 'desviacion' ] } µV  |  "
                f"Frec. Pico: { res [ 'frecuencia_pico' ] } Hz"
            )
        )

        self.lbl_observacion.config ( text = res [ "observacion" ] )

        self.dibujar_graficas ( res, canal, fs )

    def dibujar_graficas ( self, res, canal, fs ):

        self.figura.clear ()

        ax1 = self.figura.add_subplot ( 121 )
        frec = res [ "frecuencias" ]
        mag = res [ "magnitud" ]
        limite_hz = min ( 50.0, fs / 2.0 )
        mascara = ( frec >= 0.5 ) & ( frec <= limite_hz )

        ax1.plot ( frec [ mascara ], mag [ mascara ], color = "#1F618D", linewidth = 1.2 )
        ax1.set_title ( f"Espectro FFT - { canal }", fontsize = 10, fontweight = "bold" )
        ax1.set_xlabel ( "Frecuencia (Hz)" )
        ax1.set_ylabel ( "Magnitud (µV)" )
        ax1.grid ( True, linestyle = "--", alpha = 0.5 )

        ax2 = self.figura.add_subplot ( 122 )
        etiquetas = [ "Delta", "Theta", "Alfa", "Beta", "Gamma" ]
        valores = list ( res [ "porcentajes_bandas" ].values () )
        colores = [ "#5D6D7E", "#2E86C1", "#28B463", "#D68910", "#CB4335" ]

        barras = ax2.bar ( etiquetas, valores, color = colores )
        ax2.set_title ( "Potencia relativa por banda (%)", fontsize = 10, fontweight = "bold" )
        ax2.set_ylabel ( "Potencia (%)" )
        ax2.set_ylim ( 0, max ( 100, max ( valores ) + 15 ) )
        ax2.grid ( True, axis = "y", linestyle = "--", alpha = 0.5 )

        for barra, val in zip ( barras, valores ):
            ax2.text (
                barra.get_x () + barra.get_width () / 2.0,
                val + 1.5,
                f"{ val }%",
                ha = "center",
                va = "bottom",
                fontsize = 8,
                fontweight = "bold"
            )

        self.figura.tight_layout ()
        self.canvas.draw ()

    def limpiar_vista ( self, mensaje ):

        self.lbl_estadisticas.config (
            text = "Min: -- µV  |  Max: -- µV  |  Amplitud: -- µV  |  Media: -- µV  |  Desv. Est: -- µV  |  Frec. Pico: -- Hz"
        )
        self.lbl_observacion.config ( text = mensaje )
        self.figura.clear ()
        ax = self.figura.add_subplot ( 111 )
        ax.set_title ( mensaje )
        self.canvas.draw ()