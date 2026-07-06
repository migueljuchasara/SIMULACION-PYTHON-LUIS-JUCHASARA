"""
main.py
-------
Punto de entrada de "Planta Procesadora de Quinua — El Grano Que Te Falta".

Simulación del modelo Lotka-Volterra aplicada a una planta procesadora
de quinua.

Ejecutar con:
    python main.py
"""

import tkinter as tk
from interfaz import QuinuaGameApp


def main():
    root = tk.Tk()
    app = QuinuaGameApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
