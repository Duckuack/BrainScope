import tkinter as tk
from interfaz.ventana_principal import VentanaPrincipal
from base_datos.conexion import crear_tablas

def main ():
    crear_tablas ()
    ventana = tk.Tk ()
    app = VentanaPrincipal ( ventana )
    ventana.mainloop ()

if __name__ == "__main__" :
    main ()
