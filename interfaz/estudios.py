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

        self.crear_interfaz ()

    def crear_interfaz ( self ):

#Titulo
        titulo = tk.Label (
            self.contenedor,
            text = "Registro de estudios EEG",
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
        self.combo_pacientes.grid ( row = 0, column = 1, padx = 10, pady = 10 )
        self.combo_pacientes.set ( "" )

        self.cargar_pacientes ()
        
#Actualizar lista
        tk.Button (
            formulario,
            text = "Actualizar pacientes",
            command = self.cargar_pacientes
        ).grid ( row = 0, column = 2, padx = 10 )

#Frecuencia cardiaca
        tk.Label (
            formulario,
            text = "Frecuencia cardiaca (lpm).",
            bg = "#F2F4F7"
        ).grid ( row = 1, column = 0, padx = 10, pady = 8, sticky = "e" )

        self.frecuencia_cardiaca = tk.Entry ( formulario )
        self.frecuencia_cardiaca.grid ( row= 1, column = 1, padx = 10, pady = 8 )

#Frecuecnia respiratoria
        tk.Label (
            formulario,
            text = "Frecuencia respiratoria",
            bg = "#F2F4F7"
        ).grid ( row = 2, column = 0, padx = 10, pady = 8, sticky = "e" )

        self.frecuencia_respiratoria = tk.Entry ( formulario )
        self.frecuencia_respiratoria.grid ( row =2, column =1, padx = 10, pady = 8 )

#Temperatura
        tk.Label (
            formulario,
            text = "Temperatura",
            bg = "#F2F4F7"
        ).grid ( row = 3, column = 0, padx = 10, pady = 8, sticky = "e" )

        self.temperatura = tk.Entry ( formulario )
        self.temperatura.grid ( row = 3, column = 1, padx = 10, pady = 8)

#Presion arterial
        tk.Label (
            formulario,
            text = "Presion arterial",
            bg = "#F2F4F7"
        ).grid ( row = 4, column = 0, padx = 10, pady = 8, sticky = "e" )

        self.presion_arterial = tk.Entry ( formulario )
        self.presion_arterial.grid ( row = 4, column = 1, pady = 10, padx = 8 )

#Saturacion oxigeno
        tk.Label (
            formulario,
            text = "Saturacion de oxigeno",
            bg = "#F2F4F7"
        ).grid ( row = 5, column = 0, padx = 10, pady = 8, sticky = "e" )

        self.saturacion_oxigeno = tk.Entry ( formulario )
        self.saturacion_oxigeno.grid ( row = 5, column = 1, pady = 10, padx = 8 )

#Observaciones
        tk.Label (
            formulario,
            text = "Obsevaciones",
            bg = "#F2F4F7"
        ).grid ( row = 6, column = 0, padx = 10, pady = 8, sticky = "e" )

        self.observaciones = tk.Text (
            formulario,
            width = 35,
            height = 4
        )

        self.observaciones.grid ( row = 6, column = 1, padx = 10, pady = 8 )

#Archivos csv
        tk.Button (
            formulario,
            text = "Seleccionar EEG",
            command = self.seleccionar_csv
        ).grid ( row = 1, column = 2, padx = 10, pady = 12 )

        self.etiqueta_archivo = tk.Label (
            formulario,
            text = "Ningun archivo seleccionado",
            bg = "#F2F4F7",
            fg = "#526477"
        )
        self.etiqueta_archivo.grid ( row = 9, column = 1, padx = 10 )

#Guardar estudio
        tk.Button (
            formulario,
            text = "Guardar estudio",
            command = self.registrar_estudio,
            bg = "#243447",
            fg = "white",
            font = ( "Arial", 11, "bold" ),
            width = 22
        ).grid ( row = 2, column = 2, pady =15 )

    def cargar_pacientes ( self ):

        pacientes = obtener_pacientes ()

        self.lista_pacientes = {}
        opciones = []

        for paciente in pacientes:

            nombre = f"{ paciente [ 1 ] }"

            opciones.append ( nombre )
            self.lista_pacientes [ nombre ] = paciente [ 0 ]

        self.combo_pacientes [ "values" ] = opciones

        self.combo_pacientes.set ( "" )

    def seleccionar_csv ( self ):

        archivo = filedialog.askopenfilename (
            title = "Seleccionar archivo EEG",
            filetypes = [
                ( "Archivos CSV", "*.csv" ),
                ( "Todos los arcivos", "*.*" )
            ]
        )
        if archivo:

            self.archivo_csv = archivo

            self.etiqueta_archivo.config (
                text = archivo.split ( "/") [ -1 ].split ( "\\" ) [ -1 ]
            )

    def registrar_estudio(self):

        paciente_seleccionado = self.combo_pacientes.get().strip()

        campos = {
            "Frecuencia cardíaca": self.frecuencia_cardiaca.get().strip(),
            "Frecuencia respiratoria": self.frecuencia_respiratoria.get().strip(),
            "Temperatura": self.temperatura.get().strip(),
            "Saturación de oxígeno": self.saturacion_oxigeno.get().strip(),
            "Presión arterial": self.presion_arterial.get().strip(),
            "Observaciones": self.observaciones.get("1.0", tk.END).strip(),
            "Archivo CSV": self.archivo_csv
        }

        faltantes = [nombre for nombre, valor in campos.items() if not valor]

        if faltantes:
            messagebox.showwarning(
                "Datos incompletos",
                f"Faltan los siguientes campos:\n " + "\n ".join(faltantes)
            )
            return

        if not paciente_seleccionado or paciente_seleccionado not in self.lista_pacientes:
                messagebox.showwarning (
                    "Paciente requerido",
                    "Selecciona un paciente"
                )
                return

        paciente_id = self.lista_pacientes [ paciente_seleccionado ]

        try:

                frecuencia_cardiaca = self.convertir_numeros (
                    self.frecuencia_cardiaca.get ()
                )

                frecuencia_respiratoria = self.convertir_numeros (
                    self.frecuencia_respiratoria.get ()
                )

                temperatura = self.convertir_numeros (
                    self.temperatura.get ()
                )

                saturacion_oxigeno = self.convertir_numeros (
                    self.saturacion_oxigeno.get ()
                )

                presion_arterial = self.presion_arterial.get ().strip ()

                observaciones = self.observaciones.get (
                    "1.0", tk.END
                ).strip ()

                guardar_estudio (
                    paciente_id,
                    frecuencia_cardiaca,
                    frecuencia_respiratoria,
                    temperatura,
                    presion_arterial,
                    saturacion_oxigeno,
                    observaciones,
                    self.archivo_csv
                )

                messagebox.showinfo (
                    "Estudio registrado",
                    "El estuio EEG se guado correctamente"
                )
                self.limpiar_formulario ()

        except ValueError:
                messagebox.showerror (
                    "Datos invalidos",
                    "Verifica que los signos vitales contengan numeros validos"
                )

        except Exception as error:
                messagebox.showerror (
                    "Error",
                    f"No se pudo guardar el estudio: \n{ error }"
                )

    def convertir_numeros ( self, valor ):

            valor = valor.strip ()

            if not valor:
                return None

            return float (valor.replace ( ", ", "." ) )

    def limpiar_formulario ( self ):
            
            self.combo_pacientes.set ( " " )
            self.frecuencia_cardiaca.delete ( 0, tk.END )
            self.frecuencia_respiratoria.delete ( 0, tk.END )
            self.temperatura.delete ( 0, tk.END )
            self.presion_arterial.delete ( 0, tk.END )
            self.saturacion_oxigeno.delete ( 0, tk.END )
            self.observaciones.delete ( "1.0", tk.END )

            self.archivo_csv = None

            self.etiqueta_archivo.config (
                text = "Ningun archivo seleccionado"
            )