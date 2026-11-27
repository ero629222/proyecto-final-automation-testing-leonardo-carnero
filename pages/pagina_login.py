"""
Page Object de la pantalla de Login en SauceDemo.
Autor: Leonardo Carnero - Comision 26221
"""
from selenium.webdriver.common.by import By

from config.entorno import URL_SAUCEDEMO
from pages.pagina_base import PaginaBase


class PaginaLogin(PaginaBase):
    """Modela el formulario de acceso inicial de Swag Labs."""

    CAMPO_USUARIO = (By.ID, "user-name")
    CAMPO_CLAVE = (By.ID, "password")
    BOTON_INGRESAR = (By.ID, "login-button")
    MENSAJE_ERROR = (By.CSS_SELECTOR, "[data-test='error']")
    LOGO_LOGIN = (By.CLASS_NAME, "login_logo")

    def abrir(self) -> "PaginaLogin":
        """Carga la pantalla principal de login."""
        self.abrir_url(URL_SAUCEDEMO)
        self.esperar_visible(self.BOTON_INGRESAR)
        return self

    def iniciar_sesion(self, usuario: str, clave: str) -> None:
        """Completa usuario y contrasena y aprieta el boton Login."""
        self.log.info("Intentando iniciar sesion con el usuario: '%s'", usuario or "(vacio)")
        self.escribir_texto(self.CAMPO_USUARIO, usuario)
        self.escribir_texto(self.CAMPO_CLAVE, clave)
        self.hacer_clic(self.BOTON_INGRESAR)

    def obtener_mensaje_error(self) -> str:
        """Devuelve el cartel rojo de error que muestra SauceDemo cuando algo sale mal."""
        texto_error = self.obtener_texto(self.MENSAJE_ERROR)
        self.log.info("Cartel de error en login: %s", texto_error)
        return texto_error

    def boton_login_visible(self) -> bool:
        """Confirma si seguimos o volvimos a la pantalla de ingreso."""
        return self.esta_visible(self.BOTON_INGRESAR)
