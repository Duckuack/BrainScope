
import tkinter as tk
from interfaz.pacientes import ModuloPacientes
from interfaz.estudios import ModuloEstudios
from interfaz.graficador import ModuloGraficador
from interfaz.comparador import ModuloComparador
from interfaz.analisis import ModuloAnalisis
from interfaz.reportes import ModuloReportes

class VentanaPrincipal:

    def __init__ ( self, ventana ):
        self.ventana = ventana

        self.ventana.title ( "BrainScope" )
        self.ventana.geometry ( "1000x650" )
        self.ventana.minsize ( 800, 500 )
        self.ventana.configure ( bg ="#F2F4F7" )

        self.crear_interfaz ()

    def crear_interfaz ( self ):

        encabezado = tk.Frame (
            self.ventana,
            bg = "#243447",
            height = 70
        )
        encabezado.pack ( fill = "x" )
        encabezado.pack_propagate ( False )

        tk.Label (
            encabezado,
            text = "BrainScope",
            font = ( "Arial", 22, "bold" ),
            bg = "#243447",
            fg = "white"
        ).pack ( side = "left", padx = 25, pady = 15 )

        principal = tk.Frame ( self.ventana, bg = "#F2F4F7" )
        principal.pack ( fill = "both", expand = True )

        menu = tk.Frame (
            principal,
            bg = "#34495E",
            width = 220
        )
        menu.pack ( side = "left", fill = "y")
        menu.pack_propagate ( False )

        tk.Label (
            menu,
            text = "MENU PRINCIPAL",
            font = ( "Arial", 11, "bold" ),
            bg = "#34495E",
            fg = "white"
        ).pack ( pady = 25 )

        self.contenido = tk.Frame (
            principal,
            bg = "#F2F4F7"
        )
        self.contenido.pack (
            side = "right",
            fill = "both",
            expand = True
        )

        secciones = [
            "Pacientes",
            "Estudios EEG",
            "Analisis EEG",
            "Comparacion",
            "Espectro FFT",
            "Reportes"
        ]

        for seccion in secciones:

            boton = tk.Button (
                menu,
                text = seccion,
                font = ( "Arial", 12, "bold" ),
                bg = "#34495E",
                fg = "white",
                activebackground = "#526A82",
                activeforeground = "White",
                relief = "flat",
                anchor = "w",
                padx = 20,
                pady = 12,
                command = lambda s = seccion: self.mostrar_seccion ( s )
            )

            boton.pack ( fill = "x" )

        self.mostrar_seccion ( "Pacientes" )

    def mostrar_seccion ( self, seccion ):

        for elemento in self.contenido.winfo_children ():
            elemento.destroy ()

        if seccion == "Pacientes":
            ModuloPacientes ( self.contenido )

        elif seccion == "Estudios EEG":
            ModuloEstudios ( self.contenido )

        elif seccion == "Analisis EEG":
            ModuloGraficador ( self.contenido )

        elif seccion == "Comparacion":
            ModuloComparador ( self.contenido )

        elif seccion == "Espectro FFT":
            ModuloAnalisis ( self.contenido )
            
        elif seccion == "Reportes":
            ModuloReportes ( self.contenido )


        else:
            tk.Label (
                self.contenido,
                text = seccion,
                font = ( "Arial", 24, "bold" ),
                bg = "#F2F4F7",
                fg = "#243447"
            ).pack ( anchor = "w", padx = 35, pady = 35 )

            tk.Label (
                self.contenido,
                text = f"Bienvenido a la seccion de { seccion }",
                font = ( "Arial", 12 ),
                bg = "#F2F4F7",
                fg = "#526477"
            ).pack ( anchor = "w", padx = 35 )
