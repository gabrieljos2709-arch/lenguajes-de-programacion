"""Reglas principales para administrar pacientes, personal y citas."""

from datetime import date, datetime, timedelta
from functools import reduce

from sistema_salud.modelos import CitaMedica, FabricaAtencion, Paciente, PersonalSalud
from sistema_salud.seguridad import crear_huella_dni


class CentroSalud:
    """Administra los registros en una única instancia (patrón Singleton)."""

    _instancia = None

    def __new__(cls):
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia.pacientes = {}
            cls._instancia.personal = {}
            cls._instancia.citas = {}
            cls._instancia._contador_pacientes = 1
            cls._instancia._contador_personal = 1
            cls._instancia._contador_citas = 1
        return cls._instancia

    def registrar_paciente(self, nombres, apellidos, dni, telefono):
        huella = crear_huella_dni(dni)
        if any(p._huella_dni == huella for p in self.pacientes.values()):
            raise ValueError("Ya existe un paciente con ese DNI.")

        codigo = f"PAC-{self._contador_pacientes:03d}"
        paciente = Paciente(codigo, nombres, apellidos, dni, telefono)
        self.pacientes[codigo] = paciente
        self._contador_pacientes += 1
        return paciente

    def actualizar_paciente(self, codigo, nombres, apellidos, telefono, dni=None):
        if codigo not in self.pacientes:
            raise KeyError("No se encontró el paciente seleccionado.")

        paciente = self.pacientes[codigo]
        if dni:
            huella = crear_huella_dni(dni)
            for otro_codigo, otro in self.pacientes.items():
                if otro_codigo != codigo and otro._huella_dni == huella:
                    raise ValueError("Ese DNI ya pertenece a otro paciente.")
        paciente.actualizar(nombres, apellidos, telefono, dni)

    def registrar_personal(self, nombres, apellidos, telefono, area):
        codigo = f"PER-{self._contador_personal:03d}"
        profesional = PersonalSalud(codigo, nombres, apellidos, telefono, area)
        self.personal[codigo] = profesional
        self._contador_personal += 1
        return profesional

    def programar_cita(self, codigo_paciente, codigo_profesional, fecha, hora, motivo):
        if codigo_paciente not in self.pacientes:
            raise KeyError("Seleccione un paciente registrado.")
        if codigo_profesional not in self.personal:
            raise KeyError("Seleccione un profesional registrado.")

        # Normaliza fecha y hora para evitar duplicados por formatos diferentes.
        try:
            fecha = datetime.strptime(fecha.strip(), "%Y-%m-%d").date().isoformat()
            hora = datetime.strptime(hora.strip(), "%H:%M").strftime("%H:%M")
        except ValueError as error:
            raise ValueError("Use fecha AAAA-MM-DD y hora HH:MM.") from error

        for cita in self.citas.values():
            mismo_horario = (
                cita.profesional.codigo == codigo_profesional
                and cita.fecha == fecha
                and cita.hora == hora
                and cita.estado != "Cancelada"
            )
            if mismo_horario:
                raise ValueError("El profesional ya tiene una cita en ese horario.")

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
        return cita

    def cancelar_cita(self, codigo):
        if codigo not in self.citas:
            raise KeyError("No se encontró la cita seleccionada.")
        self.citas[codigo].cancelar()

    def registrar_atencion(self, codigo_cita, sintomas, diagnostico, indicaciones):
        if codigo_cita not in self.citas:
            raise KeyError("No se encontró la cita seleccionada.")
        atencion = FabricaAtencion.crear(sintomas, diagnostico, indicaciones)
        self.citas[codigo_cita].registrar_atencion(atencion)
        return atencion

    # Programación funcional: transforma, filtra y resume colecciones.
    def listar_pacientes(self):
        return list(map(lambda paciente: paciente.resumen(), self.pacientes.values()))

    def listar_personal(self):
        return list(map(lambda persona: persona.resumen(), self.personal.values()))

    def listar_citas(self):
        return list(map(lambda cita: cita.resumen(), self.citas.values()))

    def listar_citas_programadas(self):
        citas = filter(lambda cita: cita.estado == "Programada", self.citas.values())
        return list(map(lambda cita: cita.resumen(), citas))

    def codigos_citas_programadas(self):
        return [cita.codigo for cita in self.citas.values() if cita.estado == "Programada"]

    def generar_reporte(self):
        cantidades = {"Programada": 0, "Atendida": 0, "Cancelada": 0}
        resultado = reduce(
            lambda conteo, cita: {
                **conteo,
                cita.estado: conteo[cita.estado] + 1,
            },
            self.citas.values(),
            cantidades,
        )
        resultado["Pacientes"] = len(self.pacientes)
        resultado["Personal"] = len(self.personal)
        return resultado

    def generar_reporte_semanal(self):
        """Cuenta las citas cuya fecha está dentro de la semana actual."""
        hoy = date.today()
        inicio = hoy - timedelta(days=hoy.weekday())
        fin = inicio + timedelta(days=6)
        citas_semana = list(filter(
            lambda cita: inicio <= date.fromisoformat(cita.fecha) <= fin,
            self.citas.values(),
        ))
        conteo = reduce(
            lambda total, cita: {
                **total,
                cita.estado: total[cita.estado] + 1,
            },
            citas_semana,
            {"Programada": 0, "Atendida": 0, "Cancelada": 0},
        )
        conteo["Inicio"] = inicio.isoformat()
        conteo["Fin"] = fin.isoformat()
        conteo["Total"] = len(citas_semana)
        return conteo

    @staticmethod
    def reiniciar_para_pruebas():
        """Permite que cada prueba comience con registros vacíos."""
        CentroSalud._instancia = None
