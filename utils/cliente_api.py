"""
Cliente HTTP liviano basado en requests.Session para las pruebas de API.
Autor: Leonardo Carnero - Comision 26221

Centraliza la URL base, headers, timeouts y el registro en el log de cada peticion
para que los tests de API queden super limpios y faciles de leer.
"""
import requests

from config.entorno import TIMEOUT_API, URL_API_BASE
from utils.registro_log import obtener_logger


class ClienteAPI:
    """Wrapper practico sobre requests para pegarle a endpoints REST."""

    def __init__(self, url_base: str = URL_API_BASE, timeout: int = TIMEOUT_API):
        self.url_base = url_base.rstrip("/")
        self.timeout = timeout
        self.sesion = requests.Session()
        self.sesion.headers.update(
            {
                "Accept": "application/json",
                "Content-Type": "application/json; charset=UTF-8",
            }
        )
        self.log = obtener_logger("ClienteAPI")

    def _enviar(self, metodo: str, ruta: str, **kwargs) -> requests.Response:
        """Arma la URL completa, dispara el request y loguea status y demora."""
        url = f"{self.url_base}/{ruta.lstrip('/')}"
        self.log.info("API -> %s %s", metodo.upper(), url)
        respuesta = self.sesion.request(metodo, url, timeout=self.timeout, **kwargs)
        ms = respuesta.elapsed.total_seconds() * 1000
        self.log.info("API <- Status %s (%.0f ms)", respuesta.status_code, ms)
        return respuesta

    def get(self, ruta: str, params: dict | None = None) -> requests.Response:
        return self._enviar("GET", ruta, params=params)

    def post(self, ruta: str, payload: dict) -> requests.Response:
        return self._enviar("POST", ruta, json=payload)

    def put(self, ruta: str, payload: dict) -> requests.Response:
        return self._enviar("PUT", ruta, json=payload)

    def patch(self, ruta: str, payload: dict) -> requests.Response:
        return self._enviar("PATCH", ruta, json=payload)

    def delete(self, ruta: str) -> requests.Response:
        return self._enviar("DELETE", ruta)

    def cerrar(self) -> None:
        self.sesion.close()
