"""
Fixtures globales y hooks de Pytest para todo el framework.
Autor: Leonardo Carnero - Comision 26221

Aca configuramos:
- El navegador Chrome independiente por cada test de UI (con ventana visible en local).
- La sesion ya logueada para pruebas que arrancan directamente desde el catalogo.
- El cliente HTTP reutilizable para las pruebas de API.
- La captura de pantalla automatica ante fallos y su incrustacion en el reporte HTML.
- La informacion de cabecera del reporte HTML con nombre del autor y comision.
"""
import html as html_lib
from pathlib import Path

import pytest
from pytest_html import extras
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from config.entorno import (
    AUTOR,
    CLAVE_ESTANDAR,
    COMISION,
    MODO_HEADLESS,
    NOMBRE_PROYECTO,
    PAUSA_VISUAL,
    USUARIO_ESTANDAR,
)
from pages.pagina_login import PaginaLogin
from utils.capturas import convertir_imagen_a_base64, guardar_captura_fallo
from utils.cliente_api import ClienteAPI
from utils.registro_log import obtener_logger

log = obtener_logger("conftest")


def pytest_html_report_title(report):
    """Personaliza el titulo visible del reporte HTML generado por pytest-html."""
    report.title = f"{NOMBRE_PROYECTO} | {AUTOR} (Comision {COMISION})"


def pytest_html_results_table_header(cells):
    """Agrega una columna 'Descripcion' en la tabla del reporte HTML para ver que valida cada test."""
    cells.insert(2, "<th>Descripcion</th>")


def pytest_html_results_table_row(report, cells):
    """Rellena la columna 'Descripcion' con el comentario docstring del caso de prueba."""
    descripcion = html_lib.escape(getattr(report, "descripcion", ""))
    cells.insert(2, f"<td>{descripcion}</td>")


def pytest_unconfigure(config):
    """
    Parche de compatibilidad para Windows: pytest-html 4.x usa history.pushState con unescape(),
    lo que en carpetas con tildes (como 'Automatización') tira DOMException en Chrome al abrir
    el archivo local (file:///) y oculta la tabla de resultados. Aca lo envolvemos en try/catch
    para que el reporte siempre dibuje todas las filas y detalles sin errores.
    """
    ruta_html = getattr(config.option, "htmlpath", None)
    if not ruta_html:
        return
    archivo = Path(ruta_html)
    if not archivo.exists():
        return

    contenido = archivo.read_text(encoding="utf-8")
    llamada_rota = "window.history.pushState({}, null, unescape(url.href))"
    llamada_segura = "try { window.history.pushState({}, null, url.href) } catch (e) {}"
    if llamada_rota in contenido:
        archivo.write_text(contenido.replace(llamada_rota, llamada_segura), encoding="utf-8")


def pytest_configure(config):
    """Suma datos del autor y entorno a la tabla superior del reporte HTML."""
    try:
        from pytest_metadata.plugin import metadata_key

        config.stash[metadata_key]["Autor"] = AUTOR
        config.stash[metadata_key]["Comision"] = COMISION
        config.stash[metadata_key]["Modo Navegador"] = (
            "Headless (CI)" if MODO_HEADLESS else f"Chrome Visible (pausa visual {PAUSA_VISUAL}s)"
        )
    except Exception:
        # Si por algun motivo no esta pytest-metadata, seguimos sin trabar la corrida
        pass


@pytest.fixture(scope="function")
def navegador():
    """
    Abre un Chrome limpito para cada prueba de UI y lo cierra al terminar.
    Asi nos aseguramos de que si un test falla, no le ensucie la sesion al siguiente.
    """
    opciones = Options()
    if MODO_HEADLESS:
        opciones.add_argument("--headless=new")
        opciones.add_argument("--window-size=1920,1080")
    else:
        opciones.add_argument("--start-maximized")

    opciones.add_argument("--disable-notifications")
    opciones.add_argument("--no-sandbox")
    opciones.add_argument("--disable-dev-shm-usage")

    # Apagamos el gestor de contraseñas y el aviso de clave filtrada de Chrome
    # para que no aparezca ningun cartel molesto arriba de SauceDemo
    opciones.add_experimental_option(
        "prefs",
        {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "profile.password_manager_leak_detection": False,
        },
    )
    opciones.add_experimental_option("excludeSwitches", ["enable-automation"])

    log.info(
        "Levantando Chrome (headless=%s, pausa_visual=%.1fs)",
        MODO_HEADLESS,
        PAUSA_VISUAL,
    )
    driver = webdriver.Chrome(options=opciones)

    yield driver

    log.info("Cerrando instancia de Chrome")
    driver.quit()


@pytest.fixture(scope="function")
def sesion_iniciada(navegador):
    """Deja el navegador ya autenticado con standard_user en el catalogo."""
    PaginaLogin(navegador).abrir().iniciar_sesion(USUARIO_ESTANDAR, CLAVE_ESTANDAR)
    return navegador


@pytest.fixture(scope="function")
def cliente_api():
    """Entrega un cliente HTTP independiente por cada test de API y cierra la sesion al salir."""
    cliente = ClienteAPI()
    yield cliente
    cliente.cerrar()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Hook de Pytest que escucha el resultado de cada prueba:
    - Registra en el log si paso o fallo junto con su duracion.
    - Si es una prueba de UI y fallo, saca screenshot automatico y lo pega en el reporte HTML.
    """
    outcome = yield
    report = outcome.get_result()
    report.extras = getattr(report, "extras", [])

    # Guardamos una descripcion corta legible para mostrarla en la tabla del reporte HTML
    doc = getattr(item.function, "__doc__", "") or ""
    lineas_doc = [linea.strip() for linea in doc.strip().splitlines() if linea.strip()]
    report.descripcion = lineas_doc[0] if lineas_doc else item.name

    if report.when == "call":
        estado = report.outcome.upper()
        log.info("Resultado [%s] -> %s (%.2fs)", item.name, estado, report.duration)

    if report.when in ("setup", "call") and report.failed:
        driver = item.funcargs.get("navegador") or item.funcargs.get("sesion_iniciada")
        if driver is None:
            # Si es una prueba de API no hay navegador para sacar foto
            return

        ruta_foto = guardar_captura_fallo(driver, item.name)
        log.error("Fallo detectado en '%s'. Captura guardada en: %s", item.name, ruta_foto)

        imagen_b64 = convertir_imagen_a_base64(ruta_foto)
        report.extras.append(extras.image(imagen_b64, mime_type="image/png"))
