"""Validación y protección del DNI de los pacientes."""

import hashlib
import hmac
import secrets

# Clave usada para calcular la huella del DNI. El repositorio TXT la reemplaza
# por la que tiene guardada, así las huellas siguen sirviendo al reiniciar.
_clave = secrets.token_bytes(32)


def generar_clave():
    return secrets.token_bytes(32)


def usar_clave(clave):
    global _clave
    _clave = clave


def validar_dni(dni):
    """Comprueba que el DNI tenga exactamente ocho dígitos."""
    dni = str(dni).strip()
    if len(dni) != 8 or not dni.isdigit():
        raise ValueError("El DNI debe tener exactamente 8 dígitos.")
    return dni


def crear_huella_dni(dni):
    """Huella HMAC del DNI: sirve para comparar sin guardar el número."""
    dni = validar_dni(dni)
    return hmac.new(_clave, dni.encode("utf-8"), hashlib.sha256).hexdigest()


def enmascarar_dni(dni):
    """Deja visibles solo los últimos cuatro dígitos."""
    dni = validar_dni(dni)
    return "****" + dni[-4:]
