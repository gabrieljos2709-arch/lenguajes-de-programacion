"""Clases principales del sistema."""

from datetime import date, datetime

from sistema_salud.seguridad import crear_huella_dni, enmascarar_dni

AREAS = ("Medicina general", "Obstetricia", "Tópico")


class Persona:
    """Clase base con los datos comunes de una persona."""

    def __init__(self, nombres, apellidos, telefono):
        nombres = nombres.strip()
        apellidos = apellidos.strip()
        telefono = telefono.strip()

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

    def actualizar_datos_personales(self, nombres, apellidos, telefono):
        nueva_persona = Persona(nombres, apellidos, telefono)
        self._nombres = nueva_persona.nombres
        self._apellidos = nueva_persona.apellidos
        self._telefono = nueva_persona.telefono


class Paciente(Persona):
    """Paciente con código e historia clínica."""

    def __init__(self, codigo, nombres, apellidos, dni, telefono):
        super().__init__(nombres, apellidos, telefono)
        self.codigo = codigo
        self.historia_clinica = "HCL-" + codigo.split("-")[-1]
        self._huella_dni = crear_huella_dni(dni)
        self._dni_visible = enmascarar_dni(dni)

    def coincide_dni(self, dni):
        return self._huella_dni == crear_huella_dni(dni)

    def actualizar(self, nombres, apellidos, telefono, dni=None):
        self.actualizar_datos_personales(nombres, apellidos, telefono)
        if dni:
            self._huella_dni = crear_huella_dni(dni)
            self._dni_visible = enmascarar_dni(dni)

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
    """Personal que atiende en una de las áreas disponibles."""

    def __init__(self, codigo, nombres, apellidos, telefono, area):
        super().__init__(nombres, apellidos, telefono)
        if area not in AREAS:
            raise ValueError("Seleccione un área válida.")
        self.codigo = codigo
        self.area = area

    def resumen(self):
        return (self.codigo, self.nombres, self.apellidos, self.area, self.telefono)


class AtencionMedica:
    """Información de una atención vinculada a una cita."""

    def __init__(self, sintomas, diagnostico, indicaciones):
        datos = (sintomas.strip(), diagnostico.strip(), indicaciones.strip())
        if any(not dato for dato in datos):
            raise ValueError("Complete síntomas, diagnóstico e indicaciones.")

        # Los campos son privados y no se muestran en los listados del sistema.
        self._sintomas, self._diagnostico, self._indicaciones = datos

    def __repr__(self):
        return "AtencionMedica(datos_clinicos_no_mostrados=True)"


class FabricaAtencion:
    """Crea objetos de atención en un solo punto (patrón Factory sencillo)."""

    @staticmethod
    def crear(sintomas, diagnostico, indicaciones):
        return AtencionMedica(sintomas, diagnostico, indicaciones)


class CitaMedica:
    """Cita que puede contener una atención médica."""

    def __init__(self, codigo, paciente, profesional, fecha, hora, motivo):
        try:
            fecha_validada = datetime.strptime(fecha.strip(), "%Y-%m-%d").date()
            hora_validada = datetime.strptime(hora.strip(), "%H:%M").strftime("%H:%M")
        except ValueError as error:
            raise ValueError("Use fecha AAAA-MM-DD y hora HH:MM.") from error

        if fecha_validada < date.today():
            raise ValueError("La fecha de la cita no puede estar en el pasado.")
        if not motivo.strip():
            raise ValueError("Ingrese el motivo de la cita.")

        self.codigo = codigo
        self.paciente = paciente
        self.profesional = profesional
        self.fecha = fecha_validada.isoformat()
        self.hora = hora_validada
        self._motivo = motivo.strip()
        self.estado = "Programada"
        self.atencion = None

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
            f"{self.paciente.nombres} {self.paciente.apellidos}",
            self.profesional.codigo,
            self.profesional.area,
            self.estado,
        )
