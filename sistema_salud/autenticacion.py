"""Inicio de sesión: usuarios guardados en usuarios.txt.

La contraseña no se guarda: se guarda una sal aleatoria y el hash PBKDF2.
"""

import hashlib
import hmac
import os
import secrets
from pathlib import Path

ITERACIONES = 100_000


def calcular_hash(clave, sal):
    return hashlib.pbkdf2_hmac("sha256", clave.encode("utf-8"), sal, ITERACIONES).hex()


class RepositorioUsuariosTXT:
    """Formato de usuarios.txt: usuario|sal|hash"""

    def __init__(self, carpeta):
        self.ruta = Path(carpeta) / "usuarios.txt"
        self.ruta.parent.mkdir(parents=True, exist_ok=True)

    def cargar(self):
        usuarios = {}
        if not self.ruta.exists():
            return usuarios
        with open(self.ruta, "r", encoding="utf-8") as archivo:
            for linea in archivo:
                campos = linea.strip().split("|")
                if len(campos) == 3:
                    usuarios[campos[0]] = (campos[1], campos[2])
        return usuarios

    def guardar(self, usuarios):
        temporal = self.ruta.with_suffix(".tmp")
        with open(temporal, "w", encoding="utf-8") as archivo:
            for usuario, (sal, hash_clave) in usuarios.items():
                archivo.write(f"{usuario}|{sal}|{hash_clave}\n")
        os.replace(temporal, self.ruta)


class ServicioAutenticacion:
    def __init__(self, repositorio):
        self._repositorio = repositorio
        self._usuarios = repositorio.cargar()

    def hay_usuarios(self):
        return bool(self._usuarios)

    def crear_usuario(self, usuario, clave, confirmacion):
        usuario = usuario.strip().lower()
        if not (3 <= len(usuario) <= 20) or not usuario.replace("_", "").replace(".", "").isalnum():
            raise ValueError("El usuario debe tener de 3 a 20 letras o números (se permite . y _).")
        if usuario in self._usuarios:
            raise ValueError("Ese usuario ya existe.")
        if len(clave) < 6:
            raise ValueError("La contraseña debe tener al menos 6 caracteres.")
        if clave != confirmacion:
            raise ValueError("Las contraseñas no coinciden.")

        sal = secrets.token_bytes(16)
        self._usuarios[usuario] = (sal.hex(), calcular_hash(clave, sal))
        self._repositorio.guardar(self._usuarios)
        return usuario

    def iniciar_sesion(self, usuario, clave):
        usuario = usuario.strip().lower()
        datos = self._usuarios.get(usuario)
        if datos is None:
            return False
        sal, hash_guardado = datos
        return hmac.compare_digest(calcular_hash(clave, bytes.fromhex(sal)), hash_guardado)
