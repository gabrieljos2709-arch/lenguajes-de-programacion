"""Interfaz gráfica sencilla desarrollada con Tkinter."""

import tkinter as tk
from tkinter import messagebox, ttk
from datetime import date, timedelta

from sistema_salud.centro_salud import CentroSalud
from sistema_salud.modelos import AREAS


NOMBRE_CENTRO = "Puesto de Salud Nuevo Amanecer"


class AplicacionSalud(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(NOMBRE_CENTRO + " | Sistema de gestión")
        self.geometry("1080x700")
        self.minsize(900, 600)
        self.centro = CentroSalud()

        titulo = ttk.Label(self, text=NOMBRE_CENTRO, font=("Arial", 17, "bold"))
        titulo.pack(pady=(12, 2))
        subtitulo = ttk.Label(self, text="Registro de pacientes, citas y atenciones")
        subtitulo.pack(pady=(0, 10))

        self.pestanas = ttk.Notebook(self)
        self.pestanas.pack(fill="both", expand=True, padx=12, pady=8)

        self._crear_pestana_pacientes()
        self._crear_pestana_personal()
        self._crear_pestana_citas()
        self._crear_pestana_atenciones()
        self._actualizar_listas()

    def _crear_pestana_pacientes(self):
        pestana = ttk.Frame(self.pestanas, padding=12)
        self.pestanas.add(pestana, text="Pacientes")

        formulario = ttk.LabelFrame(pestana, text="Datos del paciente", padding=10)
        formulario.pack(fill="x", pady=(0, 10))

        self.ent_paciente_nombres = self._agregar_campo(formulario, "Nombres", 0, 0)
        self.ent_paciente_apellidos = self._agregar_campo(formulario, "Apellidos", 0, 2)
        self.ent_paciente_dni = self._agregar_campo(formulario, "DNI (8 dígitos)", 1, 0)
        self.ent_paciente_telefono = self._agregar_campo(formulario, "Teléfono (9 dígitos)", 1, 2)

        botones = ttk.Frame(formulario)
        botones.grid(row=2, column=0, columnspan=4, sticky="w", pady=(8, 0))
        ttk.Button(botones, text="Registrar paciente", command=self._registrar_paciente).pack(side="left", padx=(0, 8))
        ttk.Button(botones, text="Actualizar seleccionado", command=self._actualizar_paciente).pack(side="left")
        ttk.Label(
            formulario,
            text="Para actualizar, seleccione una fila y complete los datos. El DNI puede dejarse vacío para conservarlo.",
        ).grid(row=3, column=0, columnspan=4, sticky="w", pady=(8, 0))

        columnas = ("codigo", "historia", "nombres", "apellidos", "dni", "telefono")
        self.tabla_pacientes = self._crear_tabla(pestana, columnas, ("Código", "Historia clínica", "Nombres", "Apellidos", "DNI", "Teléfono"))
        self.tabla_pacientes.bind("<<TreeviewSelect>>", self._seleccionar_paciente)

    def _crear_pestana_personal(self):
        pestana = ttk.Frame(self.pestanas, padding=12)
        self.pestanas.add(pestana, text="Personal")

        formulario = ttk.LabelFrame(pestana, text="Registrar personal de salud", padding=10)
        formulario.pack(fill="x", pady=(0, 10))
        self.ent_personal_nombres = self._agregar_campo(formulario, "Nombres", 0, 0)
        self.ent_personal_apellidos = self._agregar_campo(formulario, "Apellidos", 0, 2)
        self.ent_personal_telefono = self._agregar_campo(formulario, "Teléfono", 1, 0)

        ttk.Label(formulario, text="Área").grid(row=1, column=2, sticky="w", padx=5, pady=3)
        self.combo_area = ttk.Combobox(formulario, values=AREAS, state="readonly", width=27)
        self.combo_area.grid(row=1, column=3, sticky="w", padx=5, pady=3)
        self.combo_area.current(0)
        ttk.Button(formulario, text="Registrar personal", command=self._registrar_personal).grid(
            row=2, column=0, columnspan=2, sticky="w", padx=5, pady=8
        )

        columnas = ("codigo", "nombres", "apellidos", "area", "telefono")
        self.tabla_personal = self._crear_tabla(pestana, columnas, ("Código", "Nombres", "Apellidos", "Área", "Teléfono"))

    def _crear_pestana_citas(self):
        pestana = ttk.Frame(self.pestanas, padding=12)
        self.pestanas.add(pestana, text="Citas")

        formulario = ttk.LabelFrame(pestana, text="Programar una cita", padding=10)
        formulario.pack(fill="x", pady=(0, 10))

        ttk.Label(formulario, text="Código de paciente").grid(row=0, column=0, sticky="w", padx=5, pady=3)
        self.combo_paciente = ttk.Combobox(formulario, state="readonly", width=23)
        self.combo_paciente.grid(row=0, column=1, sticky="w", padx=5, pady=3)

        ttk.Label(formulario, text="Código de profesional").grid(row=0, column=2, sticky="w", padx=5, pady=3)
        self.combo_profesional = ttk.Combobox(formulario, state="readonly", width=23)
        self.combo_profesional.grid(row=0, column=3, sticky="w", padx=5, pady=3)

        self.ent_fecha = self._agregar_campo(formulario, "Fecha (AAAA-MM-DD)", 1, 0)
        self.ent_fecha.insert(0, (date.today() + timedelta(days=1)).isoformat())
        self.ent_hora = self._agregar_campo(formulario, "Hora (HH:MM)", 1, 2)
        self.ent_hora.insert(0, "09:00")
        self.ent_motivo = self._agregar_campo(formulario, "Motivo", 2, 0)
        ttk.Button(formulario, text="Programar cita", command=self._programar_cita).grid(
            row=2, column=2, columnspan=2, sticky="w", padx=5, pady=3
        )

        botones = ttk.Frame(pestana)
        botones.pack(fill="x", pady=(0, 6))
        ttk.Button(botones, text="Cancelar cita seleccionada", command=self._cancelar_cita).pack(side="left")
        ttk.Label(botones, text="No se permite asignar dos citas al mismo profesional en la misma fecha y hora.").pack(side="left", padx=12)

        columnas = ("codigo", "fecha", "hora", "paciente", "nombre", "profesional", "area", "estado")
        self.tabla_citas = self._crear_tabla(
            pestana, columnas,
            ("Código", "Fecha", "Hora", "Paciente", "Nombre", "Profesional", "Área", "Estado"),
        )

    def _crear_pestana_atenciones(self):
        pestana = ttk.Frame(self.pestanas, padding=12)
        self.pestanas.add(pestana, text="Atenciones y reportes")

        formulario = ttk.LabelFrame(pestana, text="Registrar atención médica", padding=10)
        formulario.pack(fill="x", pady=(0, 12))

        ttk.Label(formulario, text="Cita programada").grid(row=0, column=0, sticky="w", padx=5, pady=4)
        self.combo_cita_atencion = ttk.Combobox(formulario, state="readonly", width=20)
        self.combo_cita_atencion.grid(row=0, column=1, sticky="w", padx=5, pady=4)

        self.ent_sintomas = self._agregar_campo(formulario, "Síntomas", 1, 0)
        self.ent_diagnostico = self._agregar_campo(formulario, "Diagnóstico", 1, 2)
        self.ent_indicaciones = self._agregar_campo(formulario, "Indicaciones", 2, 0)
        ttk.Button(formulario, text="Guardar atención", command=self._registrar_atencion).grid(
            row=2, column=2, sticky="w", padx=5, pady=4
        )
        ttk.Label(
            formulario,
            text="Los datos clínicos no se muestran en los listados y se pierden al cerrar este prototipo.",
        ).grid(row=3, column=0, columnspan=4, sticky="w", padx=5, pady=(6, 0))

        reporte = ttk.LabelFrame(pestana, text="Resumen del sistema", padding=12)
        reporte.pack(fill="x")
        self.lbl_reporte = ttk.Label(reporte, text="Todavía no hay registros.", justify="left", font=("Arial", 11))
        self.lbl_reporte.pack(anchor="w")
        ttk.Button(reporte, text="Actualizar resumen", command=self._actualizar_reporte).pack(anchor="w", pady=(8, 0))

    @staticmethod
    def _agregar_campo(contenedor, texto, fila, columna):
        ttk.Label(contenedor, text=texto).grid(row=fila, column=columna, sticky="w", padx=5, pady=3)
        entrada = ttk.Entry(contenedor, width=29)
        entrada.grid(row=fila, column=columna + 1, sticky="w", padx=5, pady=3)
        return entrada

    @staticmethod
    def _crear_tabla(contenedor, columnas, encabezados):
        marco = ttk.Frame(contenedor)
        marco.pack(fill="both", expand=True)
        tabla = ttk.Treeview(marco, columns=columnas, show="headings", height=13)
        barra = ttk.Scrollbar(marco, orient="vertical", command=tabla.yview)
        tabla.configure(yscrollcommand=barra.set)
        for columna, encabezado in zip(columnas, encabezados):
            tabla.heading(columna, text=encabezado)
            tabla.column(columna, width=115, minwidth=85, anchor="w")
        tabla.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        return tabla

    @staticmethod
    def _limpiar(entradas):
        for entrada in entradas:
            entrada.delete(0, tk.END)

    def _mostrar_error(self, error):
        messagebox.showerror("No se pudo completar", str(error), parent=self)

    def _registrar_paciente(self):
        try:
            paciente = self.centro.registrar_paciente(
                self.ent_paciente_nombres.get(),
                self.ent_paciente_apellidos.get(),
                self.ent_paciente_dni.get(),
                self.ent_paciente_telefono.get(),
            )
            messagebox.showinfo("Registro correcto", f"Paciente registrado: {paciente.codigo}\nHistoria: {paciente.historia_clinica}", parent=self)
            self._limpiar((self.ent_paciente_nombres, self.ent_paciente_apellidos, self.ent_paciente_dni, self.ent_paciente_telefono))
            self._actualizar_listas()
        except (ValueError, KeyError) as error:
            self._mostrar_error(error)

    def _seleccionar_paciente(self, _evento=None):
        seleccion = self.tabla_pacientes.selection()
        if not seleccion:
            return
        valores = self.tabla_pacientes.item(seleccion[0], "values")
        self._limpiar((self.ent_paciente_nombres, self.ent_paciente_apellidos, self.ent_paciente_dni, self.ent_paciente_telefono))
        self.ent_paciente_nombres.insert(0, valores[2])
        self.ent_paciente_apellidos.insert(0, valores[3])
        self.ent_paciente_telefono.insert(0, valores[5])

    def _actualizar_paciente(self):
        seleccion = self.tabla_pacientes.selection()
        if not seleccion:
            messagebox.showwarning("Seleccione un paciente", "Elija una fila de la tabla.", parent=self)
            return
        codigo = self.tabla_pacientes.item(seleccion[0], "values")[0]
        dni = self.ent_paciente_dni.get().strip() or None
        try:
            self.centro.actualizar_paciente(
                codigo,
                self.ent_paciente_nombres.get(),
                self.ent_paciente_apellidos.get(),
                self.ent_paciente_telefono.get(),
                dni,
            )
            messagebox.showinfo("Actualización", "Los datos del paciente se actualizaron.", parent=self)
            self._actualizar_listas()
        except (ValueError, KeyError) as error:
            self._mostrar_error(error)

    def _registrar_personal(self):
        try:
            profesional = self.centro.registrar_personal(
                self.ent_personal_nombres.get(),
                self.ent_personal_apellidos.get(),
                self.ent_personal_telefono.get(),
                self.combo_area.get(),
            )
            messagebox.showinfo("Registro correcto", f"Personal registrado: {profesional.codigo}", parent=self)
            self._limpiar((self.ent_personal_nombres, self.ent_personal_apellidos, self.ent_personal_telefono))
            self._actualizar_listas()
        except (ValueError, KeyError) as error:
            self._mostrar_error(error)

    def _programar_cita(self):
        try:
            cita = self.centro.programar_cita(
                self.combo_paciente.get(),
                self.combo_profesional.get(),
                self.ent_fecha.get(),
                self.ent_hora.get(),
                self.ent_motivo.get(),
            )
            messagebox.showinfo("Cita programada", f"Se registró la cita {cita.codigo}.", parent=self)
            self.ent_motivo.delete(0, tk.END)
            self._actualizar_listas()
        except (ValueError, KeyError) as error:
            self._mostrar_error(error)

    def _cancelar_cita(self):
        seleccion = self.tabla_citas.selection()
        if not seleccion:
            messagebox.showwarning("Seleccione una cita", "Elija una fila de la tabla.", parent=self)
            return
        codigo = self.tabla_citas.item(seleccion[0], "values")[0]
        try:
            self.centro.cancelar_cita(codigo)
            self._actualizar_listas()
            messagebox.showinfo("Cita cancelada", f"La cita {codigo} fue cancelada.", parent=self)
        except (ValueError, KeyError) as error:
            self._mostrar_error(error)

    def _registrar_atencion(self):
        try:
            self.centro.registrar_atencion(
                self.combo_cita_atencion.get(),
                self.ent_sintomas.get(),
                self.ent_diagnostico.get(),
                self.ent_indicaciones.get(),
            )
            messagebox.showinfo("Atención registrada", "La atención quedó asociada a la cita.", parent=self)
            self._limpiar((self.ent_sintomas, self.ent_diagnostico, self.ent_indicaciones))
            self._actualizar_listas()
        except (ValueError, KeyError) as error:
            self._mostrar_error(error)

    def _actualizar_listas(self):
        self._cargar_tabla(self.tabla_pacientes, self.centro.listar_pacientes())
        self._cargar_tabla(self.tabla_personal, self.centro.listar_personal())
        self._cargar_tabla(self.tabla_citas, self.centro.listar_citas())

        self.combo_paciente["values"] = list(self.centro.pacientes.keys())
        self.combo_profesional["values"] = list(self.centro.personal.keys())
        self.combo_cita_atencion["values"] = self.centro.codigos_citas_programadas()
        self._actualizar_reporte()

    @staticmethod
    def _cargar_tabla(tabla, filas):
        for item in tabla.get_children():
            tabla.delete(item)
        for fila in filas:
            tabla.insert("", tk.END, values=fila)

    def _actualizar_reporte(self):
        datos = self.centro.generar_reporte()
        semanal = self.centro.generar_reporte_semanal()
        texto = (
            f"RESUMEN GENERAL\n"
            f"Pacientes registrados: {datos['Pacientes']}\n"
            f"Personal registrado: {datos['Personal']}\n"
            f"Citas programadas: {datos['Programada']}\n"
            f"Citas atendidas: {datos['Atendida']}\n"
            f"Citas canceladas: {datos['Cancelada']}\n\n"
            f"SEMANA ACTUAL ({semanal['Inicio']} al {semanal['Fin']})\n"
            f"Total de citas: {semanal['Total']}\n"
            f"Programadas: {semanal['Programada']} | Atendidas: {semanal['Atendida']} | "
            f"Canceladas: {semanal['Cancelada']}"
        )
        self.lbl_reporte.config(text=texto)
