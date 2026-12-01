"""Pruebas del sistema con unittest (viene incluido en Python).

Ejecutar desde la carpeta del proyecto:
    python -m unittest discover -s tests -v
"""

import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from sistema_salud.autenticacion import RepositorioUsuariosTXT, ServicioAutenticacion
from sistema_salud.centro_salud import CentroSalud
from sistema_salud.modelos import CitaMedica, Persona
from sistema_salud.reportes import DirectorioContactos, ReportePorArea, ReporteSemanal
from sistema_salud.repositorios import RepositorioMemoria, RepositorioTXT


def manana():
    return (date.today() + timedelta(days=1)).isoformat()


class PruebasCentroSalud(unittest.TestCase):
    def setUp(self):
        self.repo = RepositorioMemoria()
        self.centro = CentroSalud(lector=self.repo, escritor=self.repo)

    def registrar_datos(self):
        paciente = self.centro.registrar_paciente("Ana", "Rojas", "12345678", "987654321")
        profesional = self.centro.registrar_personal("Luis", "Paredes", "912345678", "Medicina general")
        return paciente, profesional

    def test_registro_y_dni_protegido(self):
        paciente = self.centro.registrar_paciente("Ana", "Rojas", "12345678", "987654321")
        self.assertEqual(paciente.codigo, "PAC-001")
        self.assertEqual(paciente.resumen()[4], "****5678")
        self.assertNotIn("12345678", str(paciente.resumen()))

    def test_rechaza_dni_incorrecto_y_duplicado(self):
        with self.assertRaisesRegex(ValueError, "8 dígitos"):
            self.centro.registrar_paciente("Ana", "Rojas", "123", "987654321")
        self.registrar_datos()
        with self.assertRaisesRegex(ValueError, "Ya existe"):
            self.centro.registrar_paciente("Otra", "Persona", "12345678", "999999999")

    def test_rechaza_separador_de_archivo(self):
        with self.assertRaisesRegex(ValueError, r"\|"):
            self.centro.registrar_paciente("Ana|X", "Rojas", "12345678", "987654321")

    def test_actualizacion_conserva_historia_clinica(self):
        paciente, _ = self.registrar_datos()
        historia = paciente.historia_clinica
        self.centro.actualizar_paciente(paciente.codigo, "Ana Maria", "Rojas", "987654321")
        self.assertEqual(paciente.nombres, "Ana Maria")
        self.assertEqual(paciente.historia_clinica, historia)

    def test_busqueda_por_dni(self):
        paciente, _ = self.registrar_datos()
        self.assertIs(self.centro.buscar_paciente_por_dni("12345678"), paciente)
        self.assertIsNone(self.centro.buscar_paciente_por_dni("87654321"))

    def test_rechaza_area_no_disponible(self):
        with self.assertRaisesRegex(ValueError, "área válida"):
            self.centro.registrar_personal("Luis", "Paredes", "912345678", "Farmacia")

    def test_evita_doble_reserva_del_profesional(self):
        paciente, profesional = self.registrar_datos()
        otro = self.centro.registrar_paciente("Rosa", "Diaz", "11112222", "955555555")
        self.centro.programar_cita(paciente.codigo, profesional.codigo, manana(), "09:00", "Control")
        with self.assertRaisesRegex(ValueError, "profesional ya tiene"):
            self.centro.programar_cita(otro.codigo, profesional.codigo, manana(), "9:00", "Consulta")

    def test_evita_doble_reserva_del_paciente(self):
        paciente, profesional = self.registrar_datos()
        obstetra = self.centro.registrar_personal("Carla", "Vega", "922222222", "Obstetricia")
        self.centro.programar_cita(paciente.codigo, profesional.codigo, manana(), "10:00", "Control")
        with self.assertRaisesRegex(ValueError, "paciente ya tiene"):
            self.centro.programar_cita(paciente.codigo, obstetra.codigo, manana(), "10:00", "Control")

    def test_rechaza_fecha_pasada(self):
        paciente, profesional = self.registrar_datos()
        ayer = (date.today() - timedelta(days=1)).isoformat()
        with self.assertRaisesRegex(ValueError, "pasado"):
            self.centro.programar_cita(paciente.codigo, profesional.codigo, ayer, "10:00", "Control")

    def test_cancelacion_y_atencion(self):
        paciente, profesional = self.registrar_datos()
        cita = self.centro.programar_cita(paciente.codigo, profesional.codigo, manana(), "10:00", "Control")
        self.centro.cancelar_cita(cita.codigo)
        self.assertEqual(cita.estado, "Cancelada")
        with self.assertRaisesRegex(ValueError, "no está disponible"):
            self.centro.registrar_atencion(cita.codigo, "Dolor", "Cefalea", "Reposo")

    def test_atencion_se_puede_consultar(self):
        paciente, profesional = self.registrar_datos()
        cita = self.centro.programar_cita(paciente.codigo, profesional.codigo, manana(), "11:00", "Control")
        self.centro.registrar_atencion(cita.codigo, "Fiebre", "Gripe", "Paracetamol")
        self.assertEqual(self.centro.obtener_atencion(cita.codigo).diagnostico, "Gripe")
        self.assertEqual(self.centro.codigos_citas_por_estado("Atendida"), [cita.codigo])

    def test_cada_cambio_se_guarda(self):
        self.registrar_datos()
        self.assertEqual(self.repo.veces_guardado, 2)


class PruebasReportes(unittest.TestCase):
    """Los reportes se prueban con datos armados a mano."""

    def setUp(self):
        self.repo = RepositorioMemoria()
        self.centro = CentroSalud(self.repo, self.repo)
        paciente = self.centro.registrar_paciente("Ana", "Rojas", "12345678", "987654321")
        medico = self.centro.registrar_personal("Luis", "Paredes", "912345678", "Medicina general")
        lunes = date(2026, 11, 30)
        # Cita restaurada: así se puede usar una fecha fija sin depender del día de hoy
        self.centro.citas["CIT-001"] = CitaMedica.desde_registro(
            "CIT-001", paciente, medico, lunes.isoformat(), "08:00", "Control", "Programada"
        )
        self.hoy = lunes + timedelta(days=2)

    def test_reporte_semanal(self):
        lineas = ReporteSemanal(hoy=self.hoy).generar(self.centro)
        self.assertIn("Total de citas: 1", lineas)

    def test_reporte_por_area(self):
        self.assertEqual(ReportePorArea().generar(self.centro), ["Medicina general: 1"])

    def test_directorio_usa_cualquier_persona(self):
        # LSP: Paciente y PersonalSalud se usan igual a través de Persona
        lineas = DirectorioContactos().generar(self.centro)
        self.assertEqual(len(lineas), 2)
        for persona in list(self.centro.pacientes.values()) + list(self.centro.personal.values()):
            self.assertIsInstance(persona, Persona)


class PruebasRepositorioTXT(unittest.TestCase):
    def setUp(self):
        self._temporal = tempfile.TemporaryDirectory()
        self.carpeta = Path(self._temporal.name)

    def tearDown(self):
        self._temporal.cleanup()

    def abrir_centro(self):
        repo = RepositorioTXT(self.carpeta)
        return CentroSalud(repo, repo), repo

    def test_guardar_cerrar_y_recuperar(self):
        centro, _ = self.abrir_centro()
        paciente = centro.registrar_paciente("Ana", "Rojas", "12345678", "987654321")
        medico = centro.registrar_personal("Luis", "Paredes", "912345678", "Medicina general")
        cita = centro.programar_cita(paciente.codigo, medico.codigo, manana(), "09:30", "Control")
        centro.registrar_atencion(cita.codigo, "Tos", "Resfrío", "Reposo")

        # Se crea un centro nuevo, como si se reiniciara el programa
        reabierto, repo = self.abrir_centro()
        self.assertEqual(repo.advertencias, [])
        self.assertEqual(reabierto.listar_pacientes(), centro.listar_pacientes())
        self.assertEqual(reabierto.listar_personal(), centro.listar_personal())
        self.assertEqual(reabierto.citas["CIT-001"].estado, "Atendida")
        self.assertEqual(reabierto.obtener_atencion("CIT-001").indicaciones, "Reposo")

        # El DNI sigue detectándose como duplicado después de reiniciar
        with self.assertRaisesRegex(ValueError, "Ya existe"):
            reabierto.registrar_paciente("Otra", "Persona", "12345678", "999999999")
        # Y los códigos continúan donde se quedaron
        self.assertEqual(reabierto.registrar_paciente("Rosa", "Diaz", "11112222", "955555555").codigo, "PAC-002")

    def test_dni_no_se_guarda_en_texto_plano(self):
        centro, _ = self.abrir_centro()
        centro.registrar_paciente("Ana", "Rojas", "12345678", "987654321")
        contenido = (self.carpeta / "pacientes.txt").read_text(encoding="utf-8")
        self.assertNotIn("12345678", contenido)
        self.assertIn("****5678", contenido)

    def test_linea_danada_se_omite(self):
        centro, _ = self.abrir_centro()
        centro.registrar_personal("Luis", "Paredes", "912345678", "Tópico")
        with open(self.carpeta / "personal.txt", "a", encoding="utf-8") as archivo:
            archivo.write("linea|incompleta\n")
        reabierto, repo = self.abrir_centro()
        self.assertEqual(len(reabierto.personal), 1)
        self.assertEqual(len(repo.advertencias), 1)


class PruebasInicioSesion(unittest.TestCase):
    def setUp(self):
        self._temporal = tempfile.TemporaryDirectory()
        self.carpeta = Path(self._temporal.name)
        self.auth = ServicioAutenticacion(RepositorioUsuariosTXT(self.carpeta))

    def tearDown(self):
        self._temporal.cleanup()

    def test_primer_usuario_y_login(self):
        self.assertFalse(self.auth.hay_usuarios())
        self.auth.crear_usuario("Admision", "clave123", "clave123")
        self.assertTrue(self.auth.iniciar_sesion("admision", "clave123"))
        self.assertFalse(self.auth.iniciar_sesion("admision", "otra"))
        self.assertFalse(self.auth.iniciar_sesion("nadie", "clave123"))

    def test_validaciones_al_crear(self):
        with self.assertRaisesRegex(ValueError, "6 caracteres"):
            self.auth.crear_usuario("admin", "123", "123")
        with self.assertRaisesRegex(ValueError, "no coinciden"):
            self.auth.crear_usuario("admin", "clave123", "clave124")
        with self.assertRaisesRegex(ValueError, "usuario"):
            self.auth.crear_usuario("a|b", "clave123", "clave123")

    def test_contrasena_no_se_guarda_y_persiste(self):
        self.auth.crear_usuario("admin", "clave123", "clave123")
        contenido = (self.carpeta / "usuarios.txt").read_text(encoding="utf-8")
        self.assertNotIn("clave123", contenido)
        reabierto = ServicioAutenticacion(RepositorioUsuariosTXT(self.carpeta))
        self.assertTrue(reabierto.iniciar_sesion("admin", "clave123"))


if __name__ == "__main__":
    unittest.main()
