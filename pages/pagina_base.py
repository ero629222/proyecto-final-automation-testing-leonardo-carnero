"""
Clase base del patron Page Object Model (POM).
Autor: Leonardo Carnero - Comision 26221

Todas las paginas heredan de aca para no andar repitiendo esperas explicitas,
clics, escritura ni la mini pausa visual en cada archivo.
"""
import time

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config.entorno import PAUSA_VISUAL, TIMEOUT_ELEMENTO
from utils.registro_log import obtener_logger


class PaginaBase:
    """Encapsula las acciones comunes de Selenium con esperas explicitas."""

    def __init__(self, driver, timeout: int = TIMEOUT_ELEMENTO):
        self.driver = driver
        self.timeout = timeout
        self.espera = WebDriverWait(driver, timeout)
        self.log = obtener_logger(self.__class__.__name__)

    def pausa_visual(self, segundos: float | None = None) -> None:
        """
        Hace una mini pausa fija (~0.4s en local) para que se llegue a ver bien
        la carga de cada pantalla en el browser sin hacer eternas las pruebas.
        En modo headless (CI) vale 0 y no frena nada.
        """
        demora = PAUSA_VISUAL if segundos is None else segundos
        if demora > 0:
            time.sleep(demora)

    def abrir_url(self, url: str) -> None:
        """Navega a una URL y frena un cachito para ver la pagina cargada."""
        self.log.info("Abriendo direccion: %s", url)
        self.driver.get(url)
        self.pausa_visual()

    def esperar_visible(self, localizador: tuple[str, str], timeout: int | None = None):
        """Espera de forma explicita a que el elemento este dibujado en pantalla."""
        espera = self.espera if timeout is None else WebDriverWait(self.driver, timeout)
        return espera.until(EC.visibility_of_element_located(localizador))

    def esperar_clickable(self, localizador: tuple[str, str], timeout: int | None = None):
        """Espera a que el elemento este visible y listo para recibir clic."""
        espera = self.espera if timeout is None else WebDriverWait(self.driver, timeout)
        return espera.until(EC.element_to_be_clickable(localizador))

    def esperar_url_contiene(self, fragmento: str, timeout: int | None = None) -> bool:
        """Valida que la URL del navegador ya cambio al destino que esperamos."""
        espera = self.espera if timeout is None else WebDriverWait(self.driver, timeout)
        return espera.until(EC.url_contains(fragmento))

    def hacer_clic(self, localizador: tuple[str, str], con_pausa: bool = True) -> None:
        """Espera que el boton o enlace sea clickeable y hace clic."""
        elemento = self.esperar_clickable(localizador)
        elemento.click()
        if con_pausa:
            self.pausa_visual()

    def hacer_clic_js(self, localizador: tuple[str, str], con_pausa: bool = True) -> None:
        """
        Clic mediante JavaScript util para menus animados de React (como la barra lateral)
        donde a veces la animacion intercepta el clic comun.
        """
        elemento = self.esperar_clickable(localizador)
        self.driver.execute_script("arguments[0].click();", elemento)
        if con_pausa:
            self.pausa_visual()

    def escribir_texto(self, localizador: tuple[str, str], texto: str) -> None:
        """Limpia el campo y escribe con teclado real para que React tome bien el cambio."""
        campo = self.esperar_visible(localizador)
        campo.clear()
        if texto:
            campo.send_keys(texto)

    def obtener_texto(self, localizador: tuple[str, str]) -> str:
        """Devuelve el texto limpio de un elemento visible."""
        return self.esperar_visible(localizador).text.strip()

    def obtener_elementos(self, localizador: tuple[str, str]) -> list:
        """Devuelve todos los elementos que coinciden con el localizador."""
        return self.driver.find_elements(*localizador)

    def esta_visible(self, localizador: tuple[str, str], timeout: int = 3) -> bool:
        """Chequea si un elemento aparece en pantalla sin romper el test si no esta."""
        try:
            self.esperar_visible(localizador, timeout=timeout)
            return True
        except TimeoutException:
            return False

    @property
    def url_actual(self) -> str:
        return self.driver.current_url
