"""Reportes del sistema.

Para agregar un reporte nuevo basta con crear otra subclase de Reporte y
añadirla a REPORTES. La interfaz no se modifica.
"""

from abc import ABC, abstractmethod
from datetime import date, timedelta
from functools import reduce


def contar_por_estado(citas):
    return reduce(
        lambda conteo, cita: {**conteo, cita.estado: conteo[cita.estado] + 1},
        citas,
        {"Programada": 0, "Atendida": 0, "Cancelada": 0},
    )


class Reporte(ABC):
    titulo = "Reporte"

    @abstractmethod
    def generar(self, centro):
        """Devuelve una lista de líneas de texto."""


class ReporteGeneral(Reporte):
    titulo = "Resumen general"

    def generar(self, centro):
        conteo = contar_por_estado(centro.citas.values())
        return [
            f"Pacientes registrados: {len(centro.pacientes)}",
            f"Personal registrado: {len(centro.personal)}",
            f"Citas programadas: {conteo['Programada']}",
            f"Citas atendidas: {conteo['Atendida']}",
            f"Citas canceladas: {conteo['Cancelada']}",
        ]


class ReporteSemanal(Reporte):
    titulo = "Semana actual"

    def __init__(self, hoy=None):
        self._hoy = hoy

    def generar(self, centro):
        hoy = self._hoy or date.today()
        inicio = hoy - timedelta(days=hoy.weekday())
        fin = inicio + timedelta(days=6)
        citas_semana = list(filter(
            lambda cita: inicio.isoformat() <= cita.fecha <= fin.isoformat(),
            centro.citas.values(),
        ))
        conteo = contar_por_estado(citas_semana)
        return [
            f"Del {inicio.isoformat()} al {fin.isoformat()}",
            f"Total de citas: {len(citas_semana)}",
            f"Programadas: {conteo['Programada']} | Atendidas: {conteo['Atendida']} | "
            f"Canceladas: {conteo['Cancelada']}",
        ]


class ReportePorArea(Reporte):
    titulo = "Citas por área"

    def generar(self, centro):
        activas = [c for c in centro.citas.values() if c.estado != "Cancelada"]
        por_area = reduce(
            lambda total, cita: {**total, cita.profesional.area: total.get(cita.profesional.area, 0) + 1},
            activas,
            {},
        )
        if not por_area:
            return ["Todavía no hay citas activas."]
        return [f"{area}: {cantidad}" for area, cantidad in sorted(por_area.items())]


class DirectorioContactos(Reporte):
    """Lista pacientes y personal juntos. Trata a todos como Persona."""

    titulo = "Directorio de contactos"

    def generar(self, centro):
        personas = list(centro.pacientes.values()) + list(centro.personal.values())
        if not personas:
            return ["Sin registros."]
        return [f"{p.descripcion()} - Tel. {p.telefono}" for p in personas]


REPORTES = (ReporteGeneral(), ReporteSemanal(), ReportePorArea(), DirectorioContactos())
