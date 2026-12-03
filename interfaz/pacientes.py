import tkinter as tk
from tkinter import ttk, messagebox
from base_datos.pacientes_db import (
    guardar_paciente,
    obtener_pacientes,
    generar_id_paciente
)

class ModuloPacientes:

    def __init__ ( self, contenedor ):

        self.contenedor = contenedor
        self.crear_interfaz ()
        self.cargar_pacientes ()

#Validar pacientes
    def validar_nombres ( self, texto ):
        if texto == "":
            return True

        return all (
            caracter.isalpha () or caracter.isspace ()
            for caracter in texto
        )
    
#Crear interfaz
    def crear_interfaz ( self ):

#Titulo
        tk.Label (
            self.contenedor,
            text = "Registro de pacientes",
            font = ( "Arial", 22, "bold" ),
            bg = "#F2F4F7",
            fg = "#243447"
        ).pack ( anchor = "w", padx = 30, pady = 20 )

#Formulario
        formulario = tk.LabelFrame (
            self.contenedor,
            text = "Datos del paciente",
            font = ( "Arial", 12 ),
            bg = "#F2F4F7",
            padx = 15,
            pady = 15,
        )
        formulario.pack ( fill = "x", padx = 30, pady = 10 )

        tk.Label ( formulario, text = "Nombre completo:", bg = "#F2F4F7" ).grid ( row = 0, column = 0, sticky = "w", pady = 8 )
        self.nombre = tk.Entry ( formulario, width = 35 )
        self.nombre.grid ( row = 0, column = 1, padx = 10 )

        tk.Label ( formulario, text = "Sexo:", bg = "#F2F4F7" ).grid ( row = 1, column = 0, sticky = "w", pady = 8 )
        self.sexo = ttk.Combobox (
            formulario,
            values = [ "Masculino", "Femnenino" ],
            state = "readonly",
            width = 32
        )
        self.sexo.grid ( row = 1, column = 1, padx = 10 )

        tk.Label ( formulario, text = "Edad:", bg = "#F2F4F7" ).grid ( row = 2, column = 0, sticky = "w", pady = 8 )
        self.edad = tk.Entry ( formulario, width = 35 )
        self.edad.grid ( row = 2, column = 1, padx = 10 )

        tk.Label ( formulario, text = "Informacion clinica:", bg = "#F2F4F7" ).grid ( row = 3, column = 0, sticky = "nw", pady = 8 )
        self.historial = tk.Text ( formulario, width = 35, height = 4 )
        self.historial.grid ( row = 3, column = 1, padx = 10 )

#Boton
        tk.Button (
            formulario,
            text = "Aceptar",
            font = ( "Arial", 12 ),
            bg = "#F2F4F7",
            fg = "white",
            command = self.registrar_paciente
        ).grid ( row = 4, column = 1, sticky = "e", padx = 10, ipadx = 0, ipady = 0 )

#Tabla de pacientes
        self.tabla = ttk.Treeview (
            self.contenedor,
            columns = ( "id", "nombre", "edad", "sexo", "historial" ),
            show = "headings"
        )

        self.tabla.heading ( "id", text = "ID" )
        self.tabla.heading ( "nombre", text = "Nombre" )
        self.tabla.heading ( "edad", text = "Edad" )
        self.tabla.heading ( "sexo", text = "Sexo" )
        self.tabla.heading ( "historial", text = "Historial" )

        self.tabla.column("id", width=100, anchor="center")
        self.tabla.column("nombre", width=180, anchor="center")
        self.tabla.column("edad", width=70, anchor="center")
        self.tabla.column("sexo", width=100, anchor="center")
        self.tabla.column("historial", width=250, anchor="w")

        self.tabla.pack ( fill = "both", expand = True, padx = 30, pady = 20 )

#Registro de pacientes
    def registrar_paciente ( self ):

            nombre = self.nombre.get ().strip ()
            edad = self.edad.get ().strip ()
            sexo = self.sexo.get ().strip ()
            historial = self.historial.get ( "1.0", "end").strip ()

            if not nombre or not edad or not sexo:
                messagebox.showwarning (
                    "Datos incompletos",
                    "Complete los datos solicitados"
                )
                return
            
            if not nombre.isalpha ():
                messagebox.showwarning(
                    "ERROR",
                    "Ingrese unicamente letras en nombre"
                )
                return

            if not edad.isdigit () or not ( 1 <= int ( edad ) <= 120):
                messagebox.showwarning(
                    "ERROR",
                    "Ingrese unicamente numeros en edad"
                )
                return
            
            try:
#Guardar en sqlite
                paciente_id = guardar_paciente (
                    nombre,
                    int ( edad ),
                    sexo,
                    historial
                )
#Generar id
                codigo = generar_id_paciente ( paciente_id )

#Actualizar tabla
                self.tabla.insert (
                    "",
                    "end",
                    values = ( codigo, nombre, edad, sexo, historial )
                )

    #Limpiar formulario
                self.nombre.delete ( 0, "end" )
                self.edad.delete ( 0, "end" )
                self.sexo.set ( "" )
                self.historial.delete ( "1.0", "end" )

                messagebox.showinfo (
                    "Registro exitoso",
                    f"Paciente { nombre } registrado correctamente.\n\n ID asignado: { codigo } "
                )

            except Exception as error:

                messagebox.showerror (
                        "Error de registro",
                        f"No se pudo guardar el paciente: \n { error }"
                    )
                
    def cargar_pacientes ( self ):

        paciente = obtener_pacientes ()

        for paciente in paciente:

            paciente_id = generar_id_paciente ( paciente [ 0 ] )
            self.tabla.insert (
                "",
                "end",
                values = ( 
                    paciente_id,
                    paciente [ 1 ],
                    paciente [ 3 ],
                    paciente [ 2 ],
                    paciente [ 4 ]
                )
            )

