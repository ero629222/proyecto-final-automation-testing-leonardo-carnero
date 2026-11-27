"""
Utilidades para leer archivos externos de datos de prueba (CSV y JSON).
Autor: Leonardo Carnero - Comision 26221
"""
import csv
import json
from typing import Any

from config.entorno import CARPETA_DATOS


def cargar_csv(nombre_archivo: str) -> list[dict[str, str]]:
    """Lee un archivo CSV de la carpeta datos/ y devuelve una lista de diccionarios."""
    ruta = CARPETA_DATOS / nombre_archivo
    if not ruta.exists():
        raise FileNotFoundError(f"Che, no se encontro el archivo CSV de datos: {ruta}")

    # Usamos utf-8-sig por si el CSV viene guardado con BOM desde Excel
    with ruta.open(mode="r", encoding="utf-8-sig", newline="") as archivo:
        return list(csv.DictReader(archivo))


def cargar_json(nombre_archivo: str) -> Any:
    """Lee un archivo JSON de la carpeta datos/ y devuelve la estructura ya parseada."""
    ruta = CARPETA_DATOS / nombre_archivo
    if not ruta.exists():
        raise FileNotFoundError(f"Che, no se encontro el archivo JSON de datos: {ruta}")

    with ruta.open(mode="r", encoding="utf-8") as archivo:
        return json.load(archivo)
