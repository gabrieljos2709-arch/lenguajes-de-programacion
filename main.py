"""Punto de entrada del sistema del Puesto de Salud Nuevo Amanecer."""

from pathlib import Path

from sistema_salud.autenticacion import RepositorioUsuariosTXT, ServicioAutenticacion
from sistema_salud.centro_salud import CentroSalud
from sistema_salud.interfaz import AplicacionSalud
from sistema_salud.login import VentanaLogin
from sistema_salud.reportes import REPORTES
from sistema_salud.repositorios import RepositorioTXT

CARPETA_DATOS = Path(__file__).resolve().parent / "data"


def main():
    autenticacion = ServicioAutenticacion(RepositorioUsuariosTXT(CARPETA_DATOS))

    while True:
        login = VentanaLogin(autenticacion)
        login.mainloop()
        if login.usuario is None:
            break

        # Aquí se decide dónde se guardan los datos. CentroSalud solo conoce
        # las interfaces LectorRegistros y EscritorRegistros.
        repositorio = RepositorioTXT(CARPETA_DATOS)
        centro = CentroSalud(lector=repositorio, escritor=repositorio)
        app = AplicacionSalud(centro, REPORTES, avisos=repositorio.advertencias, usuario=login.usuario)
        app.mainloop()
        if not app.cerrar_sesion_pedido:
            break


if __name__ == "__main__":
    main()
