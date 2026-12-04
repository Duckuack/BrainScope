import tkinter as tk
from tkinter import ttk, messagebox
from base_datos.pacientes_db import (
    guardar_paciente,
    obtener_pacientes,
    obtener_pacientes_por_id,
    generar_id_paciente,
    actualizar_paciente,
    eliminar_paciente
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
        self.boton_registrar = tk.Button (
            formulario,
            text = "Aceptar",
            font = ( "Arial", 12 ),
            bg = "#F2F4F7",
            fg = "white",
            command = self.registrar_paciente
        )

        self.boton_registrar.grid (
            row = 4,
            column = 1,
            sticky = "e",
            padx = 10,
            ipadx = 0,
            ipady = 0 
        )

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

        marco_botones = tk.Frame ( self.contenedor )
        marco_botones.pack ( pady = 10 )

        tk.Button (
            marco_botones,
            text = "Editar paciente",
            command = self.editar_seleccionado,
            bg = "#2980B9",
            fg = "white",
            width = 20,
            font = ("Arial", 10, "bold" )
        ).pack ( side = "left", padx = 5 )

        tk.Button (
            marco_botones,
            text = "Eliminar paciente",
            command = self.eliminar_seleccionado,
            bg = "#C0392B",
            fg = "white",
            width = 18
        ).pack ( side = "left", padx = 5 )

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
            
            if not all (
                caracter.isalpha () or caracter.isspace ()
                for caracter in nombre
            ):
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
                    iid = str ( paciente_id ),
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

        for elemento in self.tabla.get_children ():
            self.tabla.delete ( elemento )

        pacientes = obtener_pacientes ()

        for paciente in pacientes:

            paciente_id = generar_id_paciente ( paciente [ 0 ] )
            self.tabla.insert (
                "",
                "end",
                iid = str ( paciente [ 0 ],),
                values = ( 
                    paciente_id,
                    paciente [ 1 ],
                    paciente [ 3 ],
                    paciente [ 2 ],
                    paciente [ 4 ]
                )
            )

    def editar_seleccionado ( self ):

        self.boton_registrar.config (
            text = "Guardar cambios",
            command = self.guardar_cambios
        )

        seleccionado = self.tabla.selection ()

        if not seleccionado:
            messagebox.showwarning (
                "Sin seleccion",
                "Selecciona un paciente para editar."
            )
            return

        paciente_id = int ( seleccionado [ 0 ] )
        paciente = obtener_pacientes_por_id ( paciente_id)

        if paciente is None:
            messagebox.showerror (
                "Error",
                "No se encontro al paciente"
            )
            return

        self.id_editando = paciente_id

        self.nombre.delete ( 0, tk.END )
        self.nombre.insert ( 0, paciente [ 1 ] )

        self.edad.delete ( 0, tk.END )
        self.edad.insert ( 0, paciente [ 3 ] )

        self.sexo.set ( paciente [ 2 ] )

        self.historial.delete ( "1.0", tk.END )
        self.historial.insert ( "1.0", paciente [ 4 ] or "" )
        self.boton_registrar.config ( text = "Guardar cambios" )
        

    def eliminar_seleccionado ( self ):

        seleccionado = self.tabla.selection ()

        if not seleccionado:
            messagebox.showwarning (
                "Sin seleccion",
                "Selecciona un paciente de la tabla"
            )
            return

        confirmar = messagebox.askyesno (
            "Confirmar eliminacion",
            "¿Estas seguro que deseas eliminar al paciente?"
        )

        if not confirmar:
            return

        try:

            paciente_id = int ( seleccionado [ 0 ] )
            eliminar_paciente ( paciente_id )
            self.tabla.delete ( seleccionado [ 0 ] )

            messagebox.showinfo (
                "Elimincion exitosa",
                "El paciente fue eliminado correctamente."
            )
        except Exception as error:
            messagebox.showerror (
                "Error",
                f"No se puede eliminar el paciente: \n { error }"
            )

    def guardar_cambios ( self ):

        nombre = self.nombre.get ().strip ()
        edad = self.edad.get ().strip ()
        sexo = self.sexo.get ()
        historial = self.historial.get ( "1.0", tk.END).strip ()

        if not nombre or not edad or not sexo:
            messagebox.showwarning (
                "Datos incompletos",
                "Completa los campos obligatorios"
            )
            return

        try:
            edad = int ( edad )

            if edad <= 0:
                raise ValueError

            actualizar_paciente (
                self.id_editando,
                nombre,
                edad,
                sexo,
                historial
            )

            messagebox.showinfo (
                "Actualizacion exitosa",
                "Los datos del paciente se actualizaron correctamente"
            )

            self.id_editando = None
            self.cargar_pacientes ()
            self.limpiar_formulario ()

            self.boton_registrar.config (
                text = "Aceptar",
                command = self.registrar_paciente
            )

        except ValueError:
            messagebox.showerror (
                "Edad invalida",
                "Ingresa una edad valida"
            )

    def limpiar_formulario(self):

        self.nombre.delete(0, tk.END)
        self.edad.delete(0, tk.END)
        self.sexo.set("")
        self.historial.delete("1.0", tk.END)