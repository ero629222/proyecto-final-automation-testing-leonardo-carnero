"""
Pruebas de UI: Autenticacion, cierre de sesion y control de acceso en SauceDemo.
Autor: Leonardo Carnero - Comision 26221
"""
import pytest

from config.entorno import URL_SAUCEDEMO
from pages.pagina_catalogo import PaginaCatalogo
from pages.pagina_login import PaginaLogin
from utils.lector_datos import cargar_csv

CASOS_LOGIN = cargar_csv("credenciales_login.csv")


@pytest.mark.ui
@pytest.mark.smoke
@pytest.mark.parametrize(
    "fila",
    CASOS_LOGIN,
    ids=[fila["caso"] for fila in CASOS_LOGIN],
)
def test_login_con_datos_externos(navegador, fila):
    """
    Corre el login con todos los usuarios del CSV (validos, bloqueado,
    credenciales truchas y campos vacios) y chequea que el sitio responda como debe.
    """
    login = PaginaLogin(navegador).abrir()
    login.iniciar_sesion(fila["usuario"], fila["clave"])

    if fila["resultado_esperado"] == "exito":
        catalogo = PaginaCatalogo(navegador)
        assert catalogo.esta_cargada(), (
            f"El usuario '{fila['usuario']}' deberia haber entrado al catalogo"
        )
        assert catalogo.obtener_logo() == "Swag Labs"
    else:
        error_mostrado = login.obtener_mensaje_error()
        assert fila["mensaje_error"] in error_mostrado, (
            f"Esperabamos '{fila['mensaje_error']}' pero salio: '{error_mostrado}'"
        )


@pytest.mark.ui
@pytest.mark.regression
def test_cierre_de_sesion(sesion_iniciada):
    """Entra al catalogo, abre el menu lateral, hace logout y verifica que vuelva al login."""
    catalogo = PaginaCatalogo(sesion_iniciada)
    catalogo.cerrar_sesion()

    login = PaginaLogin(sesion_iniciada)
    assert login.boton_login_visible(), "Tras cerrar sesion deberia verse el boton de Login"
    assert "inventory.html" not in sesion_iniciada.current_url, (
        "El navegador quedo en el inventario despues de hacer logout"
    )


@pytest.mark.ui
@pytest.mark.negativo
def test_acceso_directo_catalogo_sin_login(navegador):
    """
    Escenario negativo de seguridad: intentamos meternos derecho a /inventory.html
    sin loguearnos y confirmamos que SauceDemo nos rebote al login con aviso.
    """
    login = PaginaLogin(navegador)
    login.abrir_url(f"{URL_SAUCEDEMO}inventory.html")

    mensaje = login.obtener_mensaje_error()
    assert "You can only access '/inventory.html' when you are logged in" in mensaje, (
        f"No aparecio el bloqueo esperado al entrar sin sesion. Mensaje: '{mensaje}'"
    )
    assert login.boton_login_visible()
