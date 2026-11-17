"""Pruebas del sistema usando unittest (incluido en Python)."""

import unittest
from datetime import date, timedelta

from sistema_salud.centro_salud import CentroSalud


class PruebasSistemaSalud(unittest.TestCase):
    def setUp(self):
        CentroSalud.reiniciar_para_pruebas()
        self.centro = CentroSalud()

    def registrar_datos(self):
        paciente = self.centro.registrar_paciente(
            "Ana", "Rojas", "12345678", "987654321"
        )
        profesional = self.centro.registrar_personal(
            "Luis", "Paredes", "912345678", "Medicina general"
        )
        return paciente, profesional

    def fecha_futura(self):
        return (date.today() + timedelta(days=1)).isoformat()

    def test_registro_y_dni_protegido(self):
        paciente = self.centro.registrar_paciente(
            "Ana", "Rojas", "12345678", "987654321"
        )
        self.assertEqual(paciente.codigo, "PAC-001")
        self.assertEqual(paciente.resumen()[4], "****5678")
        self.assertNotIn("12345678", str(paciente.resumen()))

    def test_rechaza_dni_incorrecto_y_duplicado(self):
        with self.assertRaisesRegex(ValueError, "8 dígitos"):
            self.centro.registrar_paciente("Ana", "Rojas", "123", "987654321")
        self.registrar_datos()
        with self.assertRaisesRegex(ValueError, "Ya existe"):
            self.centro.registrar_paciente(
                "Otra", "Persona", "12345678", "999999999"
            )

    def test_actualizacion_conserva_historia_clinica(self):
        paciente, _ = self.registrar_datos()
        historia = paciente.historia_clinica
        self.centro.actualizar_paciente(
            paciente.codigo, "Ana Maria", "Rojas", "987654321"
        )
        self.assertEqual(paciente.nombres, "Ana Maria")
        self.assertEqual(paciente.historia_clinica, historia)

    def test_rechaza_area_no_disponible(self):
        with self.assertRaisesRegex(ValueError, "área válida"):
            self.centro.registrar_personal(
                "Luis", "Paredes", "912345678", "Farmacia"
            )

    def test_programa_cita_y_evita_doble_reserva(self):
        paciente, profesional = self.registrar_datos()
        self.centro.programar_cita(
            paciente.codigo, profesional.codigo, self.fecha_futura(), "09:00", "Control"
        )
        with self.assertRaisesRegex(ValueError, "ya tiene una cita"):
            self.centro.programar_cita(
                paciente.codigo, profesional.codigo, self.fecha_futura(), "09:00", "Consulta"
            )

    def test_cancelacion_y_atencion(self):
        paciente, profesional = self.registrar_datos()
        cita = self.centro.programar_cita(
            paciente.codigo, profesional.codigo, self.fecha_futura(), "10:00", "Control"
        )
        self.centro.cancelar_cita(cita.codigo)
        self.assertEqual(cita.estado, "Cancelada")
        with self.assertRaisesRegex(ValueError, "no está disponible"):
            self.centro.registrar_atencion(
                cita.codigo, "Dolor", "Cefalea", "Reposo"
            )

    def test_reporte_semanal(self):
        paciente, profesional = self.registrar_datos()
        self.centro.programar_cita(
            paciente.codigo, profesional.codigo, date.today().isoformat(), "11:00", "Control"
        )
        reporte = self.centro.generar_reporte_semanal()
        self.assertEqual(reporte["Total"], 1)
        self.assertEqual(reporte["Programada"], 1)

    def test_singleton_comparte_registros(self):
        otro_centro = CentroSalud()
        self.assertIs(self.centro, otro_centro)


if __name__ == "__main__":
    unittest.main()
