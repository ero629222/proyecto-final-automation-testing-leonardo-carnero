"""
Configuracion centralizada del framework de automatizacion.
Autor: Leonardo Carnero - Comision 26221

Aca juntamos todas las constantes, URLs, rutas de carpetas y parametros
de ejecucion para no tener valores sueltos por todo el proyecto.
"""
import os
from pathlib import Path

# Datos del autor para los reportes y logs
AUTOR = "Leonardo Carnero"
COMISION = "26221"
NOMBRE_PROYECTO = "Framework QA Automation - Entrega Final"

# Rutas principales calculadas desde la raiz del proyecto
RAIZ_PROYECTO = Path(__file__).resolve().parent.parent
CARPETA_DATOS = RAIZ_PROYECTO / "datos"
CARPETA_REPORTES = RAIZ_PROYECTO / "reports"
CARPETA_CAPTURAS = CARPETA_REPORTES / "screenshots"
ARCHIVO_LOG = CARPETA_REPORTES / "ejecucion.log"

# URLs de los entornos que vamos a probar
URL_SAUCEDEMO = "https://www.saucedemo.com/"
URL_API_BASE = "https://jsonplaceholder.typicode.com"

# Credenciales por defecto de SauceDemo para las pruebas que arrancan ya logueadas
USUARIO_ESTANDAR = "standard_user"
CLAVE_ESTANDAR = "secret_sauce"

# Tiempos maximos de espera (en segundos)
TIMEOUT_ELEMENTO = 10
TIMEOUT_API = 15

# Por defecto abrimos Chrome visible para poder ver como carga y navega cada pantalla.
# Si corremos en GitHub Actions o seteamos HEADLESS=true, corre sin ventana.
MODO_HEADLESS = os.getenv("HEADLESS", "false").strip().lower() in ("true", "1", "si", "yes")

# Mini pausa visual fija (~0.4s) en local para distinguir cada carga de pantalla
# sin volver lentas las pruebas. En modo headless (CI) se apaga sola para volar.
_pausa_por_defecto = "0.0" if MODO_HEADLESS else "0.4"
PAUSA_VISUAL = float(os.getenv("PAUSA_VISUAL", _pausa_por_defecto))
