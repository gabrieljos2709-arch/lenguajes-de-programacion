"""Punto de entrada del sistema del Puesto de Salud Nuevo Amanecer."""

from sistema_salud.interfaz import AplicacionSalud


if __name__ == "__main__":
    app = AplicacionSalud()
    app.mainloop()
