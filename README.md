# SistemaRural-PE – Puesto de Salud Nuevo Amanecer

Aplicación de escritorio en Python y Tkinter para registrar pacientes, personal de salud, citas y atenciones de un puesto de salud rural. Los datos se guardan en archivos TXT dentro de la carpeta `data/`.

Proyecto final del curso **Lenguaje de Programación** – Universidad Privada del Norte – Grupo 8.

| Integrante | Código |
|---|---|
| Gabriel Joshua Lluque Rojas | N00537650 |
| Jeremy Axel Mallqui Ylasaca | N00575091 |
| Kiara Chavez Mejia | N00526733 |

## Requisitos

- Python 3.10 o superior (Tkinter ya viene incluido en el instalador de Windows).
- No usa librerías externas.

## Cómo ejecutar

```bash
python main.py
```

## Cómo correr las pruebas

```bash
python -m unittest discover -s tests -v
```

## Funciones

- Inicio de sesión con usuario y contraseña. La primera vez pide crear el usuario administrador. Las contraseñas se guardan con hash PBKDF2 y sal en `usuarios.txt`; después de 3 intentos fallidos el programa se cierra.
- Registrar y actualizar pacientes. El DNI no se guarda completo: se muestra como `****1234` y se compara con una huella HMAC.
- Buscar paciente por DNI.
- Registrar personal de salud (Medicina general, Obstetricia, Tópico).
- Programar y cancelar citas. No deja cruzar horarios del profesional ni del paciente.
- Registrar la atención de una cita y consultarla después.
- Reportes: resumen general, semana actual, citas por área y directorio de contactos.
- Todo se guarda en TXT y se recupera al volver a abrir el programa.

## Estructura

```
main.py                     arma el sistema (repositorio TXT + servicio + ventana)
sistema_salud/
  modelos.py                Persona, Paciente, PersonalSalud, CitaMedica, AtencionMedica
  seguridad.py              validación y huella del DNI
  autenticacion.py          usuarios y contraseñas (ServicioAutenticacion, RepositorioUsuariosTXT)
  login.py                  ventana de inicio de sesión
  repositorios.py           LectorRegistros, EscritorRegistros, RepositorioTXT, RepositorioMemoria
  centro_salud.py           reglas del negocio (CentroSalud)
  reportes.py               Reporte y sus subclases
  interfaz.py               ventana Tkinter (AplicacionSalud)
tests/test_sistema.py       pruebas con unittest
docs/uml/                   diagramas UML (fuente .dot y .png)
data/                       archivos TXT generados al usar el programa
```

## Archivos TXT

Un registro por línea, campos separados por `|`:

| Archivo | Campos |
|---|---|
| pacientes.txt | codigo, nombres, apellidos, huella_dni, dni_visible, telefono |
| personal.txt | codigo, nombres, apellidos, telefono, area |
| citas.txt | codigo, cod_paciente, cod_personal, fecha, hora, motivo, estado |
| atenciones.txt | cod_cita, sintomas, diagnostico, indicaciones |
| usuarios.txt | usuario, sal, hash_contraseña |

`clave_dni.txt` guarda la clave de la huella del DNI. Los archivos de `data/` no se suben al repositorio (`.gitignore`).

## Principios SOLID

| Principio | Dónde se ve |
|---|---|
| SRP | Cada módulo tiene una tarea: modelos, seguridad, repositorios, reglas, reportes, interfaz. |
| OCP | Para agregar un reporte se crea otra subclase de `Reporte`; la interfaz no cambia. |
| LSP | `Paciente` y `PersonalSalud` se usan como `Persona` en `DirectorioContactos`. |
| ISP | `LectorRegistros` y `EscritorRegistros` son interfaces separadas. |
| DIP | `CentroSalud` recibe el lector y el escritor por constructor; `main.py` decide usar TXT. |

Los diagramas están en `docs/uml/`.

> Prototipo académico. Usar solo datos ficticios.
