"""Entidades del sistema: personas, citas y atenciones."""

from abc import ABC, abstractmethod
from datetime import date, datetime

from sistema_salud.seguridad import crear_huella_dni, enmascarar_dni

AREAS = ("Medicina general", "Obstetricia", "Tópico")
ESTADOS_CITA = ("Programada", "Atendida", "Cancelada")


def texto_valido(valor, campo):
    """Quita espacios y rechaza el separador que usan los archivos TXT."""
    valor = str(valor).strip()
    if "|" in valor or "\n" in valor:
        raise ValueError(f"{campo} no puede tener el carácter | ni saltos de línea.")
    return valor


def validar_fecha_hora(fecha, hora):
    try:
        fecha = datetime.strptime(fecha.strip(), "%Y-%m-%d").date()
        hora = datetime.strptime(hora.strip(), "%H:%M").strftime("%H:%M")
    except ValueError as error:
        raise ValueError("Use fecha AAAA-MM-DD y hora HH:MM.") from error
    return fecha.isoformat(), hora


class Persona(ABC):
    """Datos comunes de pacientes y personal de salud."""

    def __init__(self, codigo, nombres, apellidos, telefono):
        self.codigo = codigo
        self._asignar_datos(nombres, apellidos, telefono)

    def _asignar_datos(self, nombres, apellidos, telefono):
        nombres = texto_valido(nombres, "Nombres")
        apellidos = texto_valido(apellidos, "Apellidos")
        telefono = str(telefono).strip()

        if not nombres or not apellidos:
            raise ValueError("Ingrese nombres y apellidos.")
        if len(telefono) != 9 or not telefono.isdigit():
            raise ValueError("El teléfono debe tener 9 dígitos.")

        self._nombres = nombres
        self._apellidos = apellidos
        self._telefono = telefono

    @property
    def nombres(self):
        return self._nombres

    @property
    def apellidos(self):
        return self._apellidos

    @property
    def telefono(self):
        return self._telefono

    def nombre_completo(self):
        return f"{self._nombres} {self._apellidos}"

    def actualizar_datos_personales(self, nombres, apellidos, telefono):
        self._asignar_datos(nombres, apellidos, telefono)

    @abstractmethod
    def descripcion(self):
        """Texto corto que identifica a la persona (lo usa el directorio)."""

    @abstractmethod
    def resumen(self):
        """Fila que se muestra en las tablas de la interfaz."""


class Paciente(Persona):
    """Paciente con historia clínica. El DNI se guarda como huella."""

    def __init__(self, codigo, nombres, apellidos, dni, telefono):
        super().__init__(codigo, nombres, apellidos, telefono)
        self.historia_clinica = "HCL-" + codigo.split("-")[-1]
        self._huella_dni = crear_huella_dni(dni)
        self._dni_visible = enmascarar_dni(dni)

    @classmethod
    def desde_registro(cls, codigo, nombres, apellidos, huella, dni_visible, telefono):
        """Reconstruye un paciente leído del archivo (ya no se tiene el DNI)."""
        paciente = cls.__new__(cls)
        Persona.__init__(paciente, codigo, nombres, apellidos, telefono)
        paciente.historia_clinica = "HCL-" + codigo.split("-")[-1]
        paciente._huella_dni = huella
        paciente._dni_visible = dni_visible
        return paciente

    @property
    def huella_dni(self):
        return self._huella_dni

    @property
    def dni_visible(self):
        return self._dni_visible

    def coincide_dni(self, dni):
        return self._huella_dni == crear_huella_dni(dni)

    def actualizar(self, nombres, apellidos, telefono, dni=None):
        self.actualizar_datos_personales(nombres, apellidos, telefono)
        if dni:
            self._huella_dni = crear_huella_dni(dni)
            self._dni_visible = enmascarar_dni(dni)

    def descripcion(self):
        return f"Paciente {self.nombre_completo()} ({self.historia_clinica})"

    def resumen(self):
        return (
            self.codigo,
            self.historia_clinica,
            self.nombres,
            self.apellidos,
            self._dni_visible,
            self.telefono,
        )


class PersonalSalud(Persona):
    """Profesional que atiende en una de las áreas del puesto."""

    def __init__(self, codigo, nombres, apellidos, telefono, area):
        super().__init__(codigo, nombres, apellidos, telefono)
        if area not in AREAS:
            raise ValueError("Seleccione un área válida.")
        self.area = area

    def descripcion(self):
        return f"{self.area}: {self.nombre_completo()}"

    def resumen(self):
        return (self.codigo, self.nombres, self.apellidos, self.area, self.telefono)


class AtencionMedica:
    """Datos clínicos de una cita atendida. No aparecen en los listados."""

    def __init__(self, sintomas, diagnostico, indicaciones):
        datos = (
            texto_valido(sintomas, "Síntomas"),
            texto_valido(diagnostico, "Diagnóstico"),
            texto_valido(indicaciones, "Indicaciones"),
        )
        if any(not dato for dato in datos):
            raise ValueError("Complete síntomas, diagnóstico e indicaciones.")
        self._sintomas, self._diagnostico, self._indicaciones = datos

    @property
    def sintomas(self):
        return self._sintomas

    @property
    def diagnostico(self):
        return self._diagnostico

    @property
    def indicaciones(self):
        return self._indicaciones

    def __repr__(self):
        return "AtencionMedica(datos_clinicos_no_mostrados=True)"


class FabricaAtencion:
    """Punto único para crear atenciones (patrón Factory)."""

    @staticmethod
    def crear(sintomas, diagnostico, indicaciones):
        return AtencionMedica(sintomas, diagnostico, indicaciones)


class CitaMedica:
    """Cita entre un paciente y un profesional."""

    def __init__(self, codigo, paciente, profesional, fecha, hora, motivo):
        fecha, hora = validar_fecha_hora(fecha, hora)
        ahora = datetime.now()
        if fecha < date.today().isoformat():
            raise ValueError("La fecha de la cita no puede estar en el pasado.")
        if fecha == date.today().isoformat() and hora < ahora.strftime("%H:%M"):
            raise ValueError("Esa hora de hoy ya pasó.")
        motivo = texto_valido(motivo, "Motivo")
        if not motivo:
            raise ValueError("Ingrese el motivo de la cita.")

        self.codigo = codigo
        self.paciente = paciente
        self.profesional = profesional
        self.fecha = fecha
        self.hora = hora
        self.motivo = motivo
        self.estado = "Programada"
        self.atencion = None

    @classmethod
    def desde_registro(cls, codigo, paciente, profesional, fecha, hora, motivo, estado):
        """Reconstruye una cita del archivo sin volver a validar la fecha.

        Una cita guardada la semana pasada es válida aunque hoy ya esté en el pasado.
        """
        if estado not in ESTADOS_CITA:
            raise ValueError(f"Estado de cita desconocido: {estado}")
        cita = cls.__new__(cls)
        cita.codigo = codigo
        cita.paciente = paciente
        cita.profesional = profesional
        cita.fecha, cita.hora = validar_fecha_hora(fecha, hora)
        cita.motivo = motivo
        cita.estado = estado
        cita.atencion = None
        return cita

    def ocupa_horario(self, fecha, hora):
        return self.estado != "Cancelada" and self.fecha == fecha and self.hora == hora

    def cancelar(self):
        if self.estado != "Programada":
            raise ValueError("Solo se pueden cancelar citas programadas.")
        self.estado = "Cancelada"

    def registrar_atencion(self, atencion):
        if self.estado != "Programada":
            raise ValueError("La cita no está disponible para atención.")
        self.atencion = atencion
        self.estado = "Atendida"

    def resumen(self):
        return (
            self.codigo,
            self.fecha,
            self.hora,
            self.paciente.codigo,
            self.paciente.nombre_completo(),
            self.profesional.codigo,
            self.profesional.area,
            self.estado,
        )
