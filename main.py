import tkinter as tk
from interfaz.ventana_principal import VentanaPrincipal

def main ():
    ventana = tk.Tk ()
    app = VentanaPrincipal ( ventana )
    ventana.mainloop ()

if __name__ == "__main__" :
    main ()
