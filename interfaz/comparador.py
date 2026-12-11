import os
import tkinter as tk

from tkinter import ttk, messagebox
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

from base_datos.pacientes_db import obtener_pacientes
from base_datos.estudios_db import obtener_estudios_por_paciente
from procesamiento.lectura_csv import leer_csv_eeg


class ModuloComparador:

    def __init__ ( self, contenedor ):

        self.contenedor = contenedor
        self.lista_pacientes = []
        self.estudios_a = []
        self.estudios_b = []
        self.datos_a = None
        self.datos_b = None

        self.crear_interfaz ()
        self.cargar_pacientes ()

    def crear_interfaz ( self ):

        tk.Label (
            self.contenedor,
            text = "Comparacion de Estudios EEG",
            font = ( "Arial", 20, "bold" ),
            bg = "#F2F4F7",
            fg = "#243447"
        ).pack ( anchor = "w", padx = 25, pady = ( 15, 8) )

        panel_controles = tk.Frame ( self.contenedor, bg = "white", bd = 1, relief = "solid" )
        panel_controles.pack ( fill = "x", padx = 25, pady = 5 )

        fila_selectores = tk.Frame ( panel_controles, bg = "white" ) 
        fila_selectores.pack ( fill = "x", padx = 15, pady = 10 )

        marco_a = tk.LabelFrame (
            fila_selectores,
            text = "Estudio A (Referencia)",
            font = ( "Arial", 9, "bold" ),
            bg = "white",
            fg = "#1F618D",
            padx = 8,
            pady = 6
        )
        marco_a.pack ( side = "left", fill = "x", expand = True, padx = ( 0, 8 ) )

        tk.Label ( marco_a, text = "Paciente:", bg = "white", font = ( "Arial", 9 ) ).grid ( row = 0, column = 0, sticky = "w" )
        self.combo_pac_a = ttk.Combobox ( marco_a, state = "readonly", width = 22 )
        self.combo_pac_a.grid ( row = 0, column = 1, padx = 5, pady = 2 )
        self.combo_pac_a.bind ( "<<ComboboxSelected>>", lambda e: self.cargar_estudios ( "A" ) )

        tk.Label ( marco_a, text = "Estudio:", bg = "white", font = ( "Arial", 9 ) ).grid ( row = 1, column = 0, sticky = "w" )
        self.combo_est_a = ttk.Combobox ( marco_a, state = "readonly", width = 22 )
        self.combo_est_a.grid ( row = 1, column = 1, padx = 5, pady = 2 )

        marco_b = tk.LabelFrame (
            fila_selectores,
            text = "Estudios B (Comparar)",
            font = ( "Arial", 9, "bold" ),
            bg = "white",
            fg = "#B03A2E",
            padx = 8,
            pady = 6
        )
        marco_b.pack ( side = "left", fill = "x", expand = True, padx = ( 8, 0 ) )

        tk.Label ( marco_b, text = "Paciente:", bg = "white", font = ( "Arial", 9 ) ).grid ( row = 0, column = 0, sticky = "w" )
        self.combo_pac_b = ttk.Combobox ( marco_b, state = "readonly", width = 22 )
        self.combo_pac_b.grid ( row = 0, column = 1, padx = 5, pady = 2 )
        self.combo_pac_b.bind ( "<<ComboboxSelected>>", lambda e: self.cargar_estudios ( "B" ) )

        tk.Label ( marco_b, text = "Estudio:", bg = "white", font = ( "Arial", 9 ) ).grid ( row = 1, column = 0, sticky = "w" )
        self.combo_est_b = ttk.Combobox ( marco_b, state = "readonly", width = 22 )
        self.combo_est_b.grid ( row = 1, column = 1, padx = 5, pady = 2 )

        fila_opciones = tk.Frame ( panel_controles, bg = "white" )
        fila_opciones.pack ( fill = "x", padx = 15, pady = ( 0, 15 ) )

        tk.Label ( fila_opciones, text = "Canal:", font = ( "Arial", 9, "bold" ), bg = "white" ).pack ( side = "left" )
        self.combo_canal = ttk.Combobox ( fila_opciones, state = "readonly", width = 15 )
        self.combo_canal.pack ( side = "left", padx = ( 5, 15 ) )
        self.combo_canal.bind ( "<<ComboboxSelected>>", lambda e: self.actualizar_grafica () )

        tk.Label ( fila_opciones, text = "Modulo de vista:", font = ( " Arial", 9, "bold" ), bg = "white" ).pack ( side = "left" )
        self.modo_vista = tk.StringVar ( value = "Separadas" )

        ttk.Radiobutton (
            fila_opciones, text = "Graficas separadas", variable = self.modo_vista,
            value = "Separadas", command = self.actualizar_grafica
        ).pack ( side = "left", padx = 6 )

        ttk.Radiobutton (
            fila_opciones, text = "Superpuestas", variable = self.modo_vista,
            value = "Superpuestas", command = self.actualizar_grafica
        ).pack ( side = "left", padx = 6 )

        tk.Button (
            fila_opciones,
            text = "Comparar Estudios",
            font = ( "Arial", 10, "bold" ),
            bg = "#243447",
            fg = "white",
            relief = "flat",
            padx = 14,
            pady = 4,
            command = self.ejecutar_comparacion
        ).pack ( side = "right" )

        self.frame_grafica = tk.Frame ( self.contenedor, bg = "white", bd = 1, relief = "solid" )
        self.frame_grafica.pack ( fill = "both", expand = True, padx = 25, pady = ( 8, 18 ) )

        self.figura = Figure ( figsize = ( 8, 4.2 ), dpi = 100 )
        self.canvas = FigureCanvasTkAgg ( self.figura, master = self.frame_grafica )
        self.canvas.draw ()
        self.canvas.get_tk_widget ().pack ( fill = "both", expand = True )

        toolbar = NavigationToolbar2Tk ( self.canvas, self.frame_grafica )
        toolbar.update ()

    def cargar_pacientes ( self ):

        try:
            pacientes = obtener_pacientes ()
        except Exception as e:
            messagebox.showerror ( "Errror", f"No se puedieron cargar los pacientes: {e}" )
            return

        self.lista_pacientes = pacientes
        nombres = [ f"{ p [ 0 ] } - { p [ 1 ] }" for p in pacientes ]
        self.combo_pac_a [ "values" ] = nombres
        self.combo_pac_b [ "values" ] = nombres

        if nombres:
            self.combo_pac_a.current ( 0 )
            self.combo_pac_b.current ( 0 )
            self.cargar_estudios ( "A" )
            self.cargar_estudios ( "B" )

    def cargar_estudios ( self, lado ):

        combo_pac = self.combo_pac_a if lado == "A" else self.combo_pac_b
        combo_est = self.combo_est_a if lado == "A" else self.combo_est_b

        idx = combo_pac.current ()
        if idx < 0 or not self.lista_pacientes:
            return

        paciente_id = self.lista_pacientes [ idx ] [ 0 ]
        estudios = obtener_estudios_por_paciente ( paciente_id )

        if lado == "A":
            self.estudios_a = estudios
        else:
            self.estudios_b = estudios

        opciones = []
        for e in estudios:
            archivo = os.path.basename ( str ( e [ -1 ] ) ) if e [ -1 ] else "Sin CSV"
            opciones.append ( f"ID { e [ 0 ] } | { archivo }" )

        combo_est [ "values" ] = opciones
        if opciones:
            if lado == "B" and len ( opciones ) > 1:
                combo_est.current ( 1 )
            else:
                combo_est.current ( 0 )
        else:
            combo_est.set ( "" )

    def ejecutar_comparacion ( self ):

        idx_a = self.combo_est_a.current ()
        idx_b = self.combo_est_b.current ()

        if idx_a < 0 or idx_b < 0:
            messagebox.showwarning ( "Seleccion incompleta", "Selecciona ambos estuduios (A) y (B) para comparar" )
            return
        
        ruta_a = self.estudios_a [ idx_a ] [ -1 ]
        ruta_b = self.estudios_b [ idx_b ] [ -1 ]

        try:
            self.datos_a = leer_csv_eeg ( ruta_a )
            self.datos_b = leer_csv_eeg ( ruta_b )

        except Exception as e:
            messagebox.showerror ( "Error al leer CSV", f"No se pudieron cargar los archivos:\n{ e }" )
            return

        lista_canales_a = self.datos_a.get ( "nombres_canales" ) or self.datos_a.get ( "nombre_canales" ) or list ( self.datos_a [ "canales" ].keys () )
        lista_canales_b = self.datos_b.get ( "nombres_canales" ) or self.datos_b.get ( "nombre_canales" ) or list ( self.datos_b [ "canales" ].keys () )

        canales_a = set ( lista_canales_a )
        canales_b = set ( lista_canales_b )
        comunes = [ c for c in lista_canales_a if c in canales_b ]

        if not comunes:
            messagebox.showwarning ( "Canales imcompatibles", "Los dos estudios no cmparten nombres de canales en comun" )
            return

        canal_actual = self.combo_canal.get ()
        self.combo_canal [ "values" ] = comunes
        if canal_actual in comunes:
            self.combo_canal.set ( canal_actual )

        else:
            self.combo_canal.current ( 0 )

        self.actualizar_grafica ()

    def actualizar_grafica ( self ):

        if not self.datos_a or not self.datos_b:
            return

        canal = self.combo_canal.get ()
        if not canal:
            return

        t_a = self.datos_a [ "tiempo" ]
        y_a = self.datos_a [ "canales" ] [ canal ]
        t_b = self.datos_b [ "tiempo" ]
        y_b = self.datos_b [ "canales" ] [ canal ]

        nombre_a = self.combo_est_a.get ()
        nombre_b = self.combo_est_b.get ()

        self.figura.clear ()

        if self.modo_vista.get () == "Separadas":
            ax1 = self.figura.add_subplot ( 211 )
            ax2 = self.figura.add_subplot ( 212, sharex = ax1 )

            ax1.plot ( t_a, y_a, color = "#1F618D", linewidth = 1.0 )
            ax1.set_title ( f"Estudio A ( {nombre_a} ) - {canal}", fontsize = 10, fontweight = "bold" )
            ax1.set_ylabel ( "Amplitud (µV)" )
            ax1.grid ( True, linestyle = "--", alpha = 0.5 )

            
            ax2.plot ( t_b, y_b, color = "#B03A2E", linewidth = 1.0 )
            ax2.set_title ( f"Estudio B ( {nombre_b} ) - {canal}", fontsize = 10, fontweight = "bold" )
            ax2.set_ylabel ( "Amplitud (µV)" )
            ax2.grid ( True, linestyle = "--", alpha = 0.5 )

        else: 
            ax = self.figura.add_subplot ( 111 )
            ax.plot ( t_a, y_a, color = "#1F618D", linewidth = 1.1, label = f"Estudio A: {nombre_a}" )
            ax.plot ( t_b, y_b, color = "#B03A2E", linewidth = 1.1, alpha = 0.8, label = f"Estudio B: {nombre_b}" )
            ax.set_title ( f"Comparacion Superpuesta - {canal}", fontsize = 11, fontweight = "bold" )
            ax.set_xlabel ( "Tiempo (segundos)" )
            ax.set_ylabel ( "Amplitud (µV)" )
            ax.legend ( loc = "upper right", fontsize = 8 )
            ax.grid ( True, linestyle = "--", alpha = 0.5 )

        self.figura.tight_layout ()
        self.canvas.draw ()
