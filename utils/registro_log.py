"""
Sistema de logging del framework.
Autor: Leonardo Carnero - Comision 26221

Guarda cada paso importante en reports/ejecucion.log para que, si algo falla,
podamos rastrear al toque que paso sin andar adivinando.
"""
import logging
from config.entorno import ARCHIVO_LOG, CARPETA_REPORTES

_FORMATO_LOG = "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s"
_FORMATO_FECHA = "%Y-%m-%d %H:%M:%S"


def obtener_logger(nombre: str) -> logging.Logger:
    """Devuelve un logger listo para escribir en archivo y mostrar por consola."""
    CARPETA_REPORTES.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(nombre)
    logger.setLevel(logging.INFO)

    # Evitamos agregar handlers repetidos si varios modulos piden el mismo logger
    if not any(isinstance(h, logging.FileHandler) for h in logger.handlers):
        manejador_archivo = logging.FileHandler(ARCHIVO_LOG, mode="a", encoding="utf-8")
        manejador_archivo.setLevel(logging.INFO)
        manejador_archivo.setFormatter(logging.Formatter(_FORMATO_LOG, datefmt=_FORMATO_FECHA))
        logger.addHandler(manejador_archivo)

    return logger
