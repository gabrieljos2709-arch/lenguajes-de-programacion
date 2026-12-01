"""Lectura y escritura de los registros (memoria o archivos TXT)."""

import os
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path

from sistema_salud import seguridad
from sistema_salud.modelos import AtencionMedica, CitaMedica, Paciente, PersonalSalud

SEPARADOR = "|"


@dataclass
class DatosCentro:
    pacientes: dict = field(default_factory=dict)
    personal: dict = field(default_factory=dict)
    citas: dict = field(default_factory=dict)


class LectorRegistros(ABC):
    """Solo sabe cargar los registros."""

    @abstractmethod
    def cargar(self):
        """Devuelve un DatosCentro con todo lo guardado."""


class EscritorRegistros(ABC):
    """Solo sabe guardar los registros."""

    @abstractmethod
    def guardar(self, datos):
        """Guarda pacientes, personal, citas y atenciones."""


class RepositorioMemoria(LectorRegistros, EscritorRegistros):
    """Guarda todo en memoria. Se usa en las pruebas."""

    def __init__(self, datos=None):
        self._datos = datos or DatosCentro()
        self.veces_guardado = 0

    def cargar(self):
        return DatosCentro(
            dict(self._datos.pacientes),
            dict(self._datos.personal),
            dict(self._datos.citas),
        )

    def guardar(self, datos):
        self._datos = DatosCentro(dict(datos.pacientes), dict(datos.personal), dict(datos.citas))
        self.veces_guardado += 1


class RepositorioTXT(LectorRegistros, EscritorRegistros):
    """Guarda cada tipo de registro en su propio archivo de texto.

    Formato: un registro por línea y los campos separados por |
      pacientes.txt   codigo|nombres|apellidos|huella_dni|dni_visible|telefono
      personal.txt    codigo|nombres|apellidos|telefono|area
      citas.txt       codigo|cod_paciente|cod_personal|fecha|hora|motivo|estado
      atenciones.txt  cod_cita|sintomas|diagnostico|indicaciones
    """

    def __init__(self, carpeta):
        self.carpeta = Path(carpeta)
        self.carpeta.mkdir(parents=True, exist_ok=True)
        self.advertencias = []
        self._preparar_clave()

    def _ruta(self, nombre):
        return self.carpeta / nombre

    def _preparar_clave(self):
        # Sin esta clave las huellas del DNI cambiarían en cada ejecución y no
        # se podrían detectar duplicados de pacientes ya guardados.
        ruta = self._ruta("clave_dni.txt")
        if ruta.exists():
            clave = bytes.fromhex(ruta.read_text(encoding="utf-8").strip())
        else:
            clave = seguridad.generar_clave()
            ruta.write_text(clave.hex(), encoding="utf-8")
        seguridad.usar_clave(clave)

    # ---------- lectura ----------

    def _leer_lineas(self, nombre, cantidad_campos):
        ruta = self._ruta(nombre)
        if not ruta.exists():
            return []
        filas = []
        with open(ruta, "r", encoding="utf-8") as archivo:
            for numero, linea in enumerate(archivo, start=1):
                linea = linea.rstrip("\n")
                if not linea.strip():
                    continue
                campos = linea.split(SEPARADOR)
                if len(campos) != cantidad_campos:
                    self.advertencias.append(f"{nombre}, línea {numero}: formato incorrecto, se omitió.")
                    continue
                filas.append((numero, campos))
        return filas

    def cargar(self):
        self.advertencias = []
        datos = DatosCentro()

        for numero, c in self._leer_lineas("pacientes.txt", 6):
            try:
                paciente = Paciente.desde_registro(*c)
                datos.pacientes[paciente.codigo] = paciente
            except ValueError as error:
                self.advertencias.append(f"pacientes.txt, línea {numero}: {error}")

        for numero, c in self._leer_lineas("personal.txt", 5):
            try:
                profesional = PersonalSalud(*c)
                datos.personal[profesional.codigo] = profesional
            except ValueError as error:
                self.advertencias.append(f"personal.txt, línea {numero}: {error}")

        for numero, c in self._leer_lineas("citas.txt", 7):
            codigo, cod_paciente, cod_personal, fecha, hora, motivo, estado = c
            paciente = datos.pacientes.get(cod_paciente)
            profesional = datos.personal.get(cod_personal)
            if paciente is None or profesional is None:
                self.advertencias.append(f"citas.txt, línea {numero}: paciente o profesional no existe.")
                continue
            try:
                cita = CitaMedica.desde_registro(codigo, paciente, profesional, fecha, hora, motivo, estado)
                datos.citas[codigo] = cita
            except ValueError as error:
                self.advertencias.append(f"citas.txt, línea {numero}: {error}")

        for numero, c in self._leer_lineas("atenciones.txt", 4):
            cita = datos.citas.get(c[0])
            if cita is None:
                self.advertencias.append(f"atenciones.txt, línea {numero}: la cita {c[0]} no existe.")
                continue
            try:
                cita.atencion = AtencionMedica(c[1], c[2], c[3])
            except ValueError as error:
                self.advertencias.append(f"atenciones.txt, línea {numero}: {error}")

        return datos

    # ---------- escritura ----------

    def _escribir(self, nombre, filas):
        # Se escribe primero en un archivo temporal y luego se reemplaza,
        # para no dejar el archivo a medias si algo falla.
        ruta = self._ruta(nombre)
        temporal = ruta.with_suffix(".tmp")
        with open(temporal, "w", encoding="utf-8") as archivo:
            for fila in filas:
                archivo.write(SEPARADOR.join(fila) + "\n")
        os.replace(temporal, ruta)

    def guardar(self, datos):
        self._escribir("pacientes.txt", [
            (p.codigo, p.nombres, p.apellidos, p.huella_dni, p.dni_visible, p.telefono)
            for p in datos.pacientes.values()
        ])
        self._escribir("personal.txt", [
            (p.codigo, p.nombres, p.apellidos, p.telefono, p.area)
            for p in datos.personal.values()
        ])
        self._escribir("citas.txt", [
            (c.codigo, c.paciente.codigo, c.profesional.codigo, c.fecha, c.hora, c.motivo, c.estado)
            for c in datos.citas.values()
        ])
        self._escribir("atenciones.txt", [
            (c.codigo, c.atencion.sintomas, c.atencion.diagnostico, c.atencion.indicaciones)
            for c in datos.citas.values()
            if c.atencion is not None
        ])
