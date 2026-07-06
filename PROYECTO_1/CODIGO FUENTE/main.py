# -*- coding: utf-8 -*-
"""
main.py
-------
Punto de entrada de la Calculadora de Simulación.
Ejecutar con:

    python main.py
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from ui import CalculadoraSimulacion


def main():
    app = CalculadoraSimulacion()
    app.mainloop()


if __name__ == "__main__":
    main()
