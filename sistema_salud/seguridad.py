"""Funciones sencillas para validar y proteger el DNI durante la sesión."""

import hashlib
import hmac
import secrets

# La clave cambia al iniciar el programa. El prototipo no guarda datos en disco.
_CLAVE_SESION = secrets.token_bytes(32)


def validar_dni(dni):
    """Comprueba que el DNI tenga exactamente ocho dígitos."""
    dni = str(dni).strip()
    if len(dni) != 8 or not dni.isdigit():
        raise ValueError("El DNI debe tener exactamente 8 dígitos.")
    return dni


def crear_huella_dni(dni):
    """Devuelve una huella HMAC para comparar DNI sin guardar el número original."""
    dni = validar_dni(dni)
    return hmac.new(_CLAVE_SESION, dni.encode("utf-8"), hashlib.sha256).hexdigest()


def enmascarar_dni(dni):
    """Muestra solo los últimos cuatro dígitos del DNI."""
    dni = validar_dni(dni)
    return "****" + dni[-4:]
