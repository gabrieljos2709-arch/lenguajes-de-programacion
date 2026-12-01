"""Ventana de inicio de sesión."""

import tkinter as tk
from tkinter import messagebox, ttk

INTENTOS_MAXIMOS = 3


class VentanaLogin(tk.Tk):
    """Si no hay usuarios, pide crear el primero. Si hay, pide iniciar sesión.

    Al cerrarse, self.usuario tiene el nombre del usuario o None.
    """

    def __init__(self, autenticacion):
        super().__init__()
        self.autenticacion = autenticacion
        self.usuario = None
        self.intentos = 0
        self.primer_uso = not autenticacion.hay_usuarios()

        self.title("Puesto de Salud Nuevo Amanecer | Ingreso")
        self.resizable(False, False)

        marco = ttk.Frame(self, padding=24)
        marco.pack()
        ttk.Label(marco, text="Puesto de Salud Nuevo Amanecer", font=("Arial", 14, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(0, 4)
        )
        subtitulo = "Primer uso: cree el usuario administrador" if self.primer_uso else "Iniciar sesión"
        ttk.Label(marco, text=subtitulo).grid(row=1, column=0, columnspan=2, pady=(0, 14))

        ttk.Label(marco, text="Usuario").grid(row=2, column=0, sticky="w", pady=4)
        self.ent_usuario = ttk.Entry(marco, width=26)
        self.ent_usuario.grid(row=2, column=1, pady=4)

        ttk.Label(marco, text="Contraseña").grid(row=3, column=0, sticky="w", pady=4)
        self.ent_clave = ttk.Entry(marco, width=26, show="*")
        self.ent_clave.grid(row=3, column=1, pady=4)

        fila = 4
        if self.primer_uso:
            ttk.Label(marco, text="Repetir contraseña").grid(row=4, column=0, sticky="w", pady=4, padx=(0, 8))
            self.ent_confirmacion = ttk.Entry(marco, width=26, show="*")
            self.ent_confirmacion.grid(row=4, column=1, pady=4)
            fila = 5

        texto_boton = "Crear usuario e ingresar" if self.primer_uso else "Ingresar"
        ttk.Button(marco, text=texto_boton, command=self._ingresar).grid(
            row=fila, column=0, columnspan=2, pady=(14, 0), sticky="ew"
        )

        self.bind("<Return>", lambda _evento: self._ingresar())
        self.ent_usuario.focus()
        self.eval("tk::PlaceWindow . center")

    def _ingresar(self):
        usuario = self.ent_usuario.get()
        clave = self.ent_clave.get()

        if self.primer_uso:
            try:
                self.usuario = self.autenticacion.crear_usuario(usuario, clave, self.ent_confirmacion.get())
            except ValueError as error:
                messagebox.showerror("No se pudo crear", str(error), parent=self)
                return
            self.destroy()
            return

        if self.autenticacion.iniciar_sesion(usuario, clave):
            self.usuario = usuario.strip().lower()
            self.destroy()
            return

        self.intentos += 1
        restantes = INTENTOS_MAXIMOS - self.intentos
        if restantes <= 0:
            messagebox.showerror("Acceso bloqueado", "Demasiados intentos. El programa se cerrará.", parent=self)
            self.destroy()
            return
        messagebox.showerror("Datos incorrectos", f"Usuario o contraseña incorrectos. Le quedan {restantes} intentos.", parent=self)
        self.ent_clave.delete(0, tk.END)
