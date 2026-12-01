"""Reglas para administrar pacientes, personal y citas."""

from sistema_salud.modelos import CitaMedica, FabricaAtencion, Paciente, PersonalSalud, validar_fecha_hora
from sistema_salud.repositorios import DatosCentro
from sistema_salud.seguridad import crear_huella_dni


def _siguiente_numero(registros):
    """Siguiente número libre a partir de códigos como PAC-007."""
    numeros = [int(codigo.split("-")[-1]) for codigo in registros]
    return max(numeros, default=0) + 1


class CentroSalud:
    """Servicio principal. No sabe si los datos van a memoria o a TXT:
    recibe un lector y un escritor desde fuera (ver main.py)."""

    def __init__(self, lector, escritor):
        self._escritor = escritor
        datos = lector.cargar()
        self.pacientes = datos.pacientes
        self.personal = datos.personal
        self.citas = datos.citas
        self._contador_pacientes = _siguiente_numero(self.pacientes)
        self._contador_personal = _siguiente_numero(self.personal)
        self._contador_citas = _siguiente_numero(self.citas)

    def _guardar(self):
        self._escritor.guardar(DatosCentro(self.pacientes, self.personal, self.citas))

    # ---------- pacientes ----------

    def registrar_paciente(self, nombres, apellidos, dni, telefono):
        huella = crear_huella_dni(dni)
        if any(p.huella_dni == huella for p in self.pacientes.values()):
            raise ValueError("Ya existe un paciente con ese DNI.")

        codigo = f"PAC-{self._contador_pacientes:03d}"
        paciente = Paciente(codigo, nombres, apellidos, dni, telefono)
        self.pacientes[codigo] = paciente
        self._contador_pacientes += 1
        self._guardar()
        return paciente

    def actualizar_paciente(self, codigo, nombres, apellidos, telefono, dni=None):
        if codigo not in self.pacientes:
            raise KeyError("No se encontró el paciente seleccionado.")
        if dni:
            huella = crear_huella_dni(dni)
            for otro_codigo, otro in self.pacientes.items():
                if otro_codigo != codigo and otro.huella_dni == huella:
                    raise ValueError("Ese DNI ya pertenece a otro paciente.")
        self.pacientes[codigo].actualizar(nombres, apellidos, telefono, dni)
        self._guardar()

    def buscar_paciente_por_dni(self, dni):
        return next((p for p in self.pacientes.values() if p.coincide_dni(dni)), None)

    # ---------- personal ----------

    def registrar_personal(self, nombres, apellidos, telefono, area):
        codigo = f"PER-{self._contador_personal:03d}"
        profesional = PersonalSalud(codigo, nombres, apellidos, telefono, area)
        self.personal[codigo] = profesional
        self._contador_personal += 1
        self._guardar()
        return profesional

    # ---------- citas ----------

    def programar_cita(self, codigo_paciente, codigo_profesional, fecha, hora, motivo):
        if codigo_paciente not in self.pacientes:
            raise KeyError("Seleccione un paciente registrado.")
        if codigo_profesional not in self.personal:
            raise KeyError("Seleccione un profesional registrado.")

        fecha, hora = validar_fecha_hora(fecha, hora)
        for cita in self.citas.values():
            if not cita.ocupa_horario(fecha, hora):
                continue
            if cita.profesional.codigo == codigo_profesional:
                raise ValueError("El profesional ya tiene una cita en ese horario.")
            if cita.paciente.codigo == codigo_paciente:
                raise ValueError("El paciente ya tiene otra cita en ese horario.")

        codigo = f"CIT-{self._contador_citas:03d}"
        cita = CitaMedica(
            codigo,
            self.pacientes[codigo_paciente],
            self.personal[codigo_profesional],
            fecha,
            hora,
            motivo,
        )
        self.citas[codigo] = cita
        self._contador_citas += 1
        self._guardar()
        return cita

    def cancelar_cita(self, codigo):
        if codigo not in self.citas:
            raise KeyError("No se encontró la cita seleccionada.")
        self.citas[codigo].cancelar()
        self._guardar()

    def registrar_atencion(self, codigo_cita, sintomas, diagnostico, indicaciones):
        if codigo_cita not in self.citas:
            raise KeyError("No se encontró la cita seleccionada.")
        atencion = FabricaAtencion.crear(sintomas, diagnostico, indicaciones)
        self.citas[codigo_cita].registrar_atencion(atencion)
        self._guardar()
        return atencion

    def obtener_atencion(self, codigo_cita):
        cita = self.citas.get(codigo_cita)
        if cita is None or cita.atencion is None:
            raise KeyError("Esa cita no tiene una atención registrada.")
        return cita.atencion

    # ---------- consultas (map / filter) ----------

    def listar_pacientes(self):
        return list(map(lambda paciente: paciente.resumen(), self.pacientes.values()))

    def listar_personal(self):
        return list(map(lambda persona: persona.resumen(), self.personal.values()))

    def listar_citas(self):
        return list(map(lambda cita: cita.resumen(), self.citas.values()))

    def codigos_citas_por_estado(self, estado):
        return [c.codigo for c in filter(lambda c: c.estado == estado, self.citas.values())]
