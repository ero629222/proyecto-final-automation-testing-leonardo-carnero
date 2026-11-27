"""
Gestion de capturas de pantalla automaticas ante fallos.
Autor: Leonardo Carnero - Comision 26221
"""
import base64
import re
from datetime import datetime
from pathlib import Path

from config.entorno import CARPETA_CAPTURAS


def limpiar_nombre_archivo(texto: str) -> str:
    """Saca caracteres raros del nombre del test para que Windows no se queje al guardar."""
    return re.sub(r"[^a-zA-Z0-9_-]+", "_", texto).strip("_")


def guardar_captura_fallo(driver, nombre_test: str) -> Path:
    """
    Saca una foto de la pantalla actual del navegador cuando un test falla.
    El archivo queda guardado con fecha, hora y el nombre del test para ubicarlo rapido.
    """
    CARPETA_CAPTURAS.mkdir(parents=True, exist_ok=True)
    marca_tiempo = datetime.now().strftime("%Y%m%d_%H%M%S")
    nombre_seguro = limpiar_nombre_archivo(nombre_test)
    ruta_captura = CARPETA_CAPTURAS / f"{marca_tiempo}_FALLO_{nombre_seguro}.png"

    driver.save_screenshot(str(ruta_captura))
    return ruta_captura


def convertir_imagen_a_base64(ruta_imagen: Path) -> str:
    """Convierte el PNG en base64 para incrustarlo adentro del reporte HTML autocontenido."""
    with ruta_imagen.open("rb") as archivo:
        return base64.b64encode(archivo.read()).decode("utf-8")
