"""
Pruebas de UI: Flujo End-to-End de compra (Checkout) y validaciones negativas.
Autor: Leonardo Carnero - Comision 26221
"""
import pytest

from pages.pagina_carrito import PaginaCarrito
from pages.pagina_catalogo import PaginaCatalogo
from pages.pagina_checkout import PaginaCheckout
from utils.lector_datos import cargar_json

DATOS_COMPRAS = cargar_json("compras_checkout.json")
COMPRADOR_OK = DATOS_COMPRAS["comprador_valido"]
PRODUCTOS = DATOS_COMPRAS["productos_destacados"]
CASOS_INVALIDOS = DATOS_COMPRAS["formularios_invalidos"]


def _preparar_carrito_y_entrar_checkout(driver, slugs: list[str]) -> PaginaCheckout:
    """Helper para sumar productos, pasar por el carrito y dejar parado el test en Paso 1."""
    catalogo = PaginaCatalogo(driver)
    for slug in slugs:
        catalogo.agregar_producto(slug)
    catalogo.ir_al_carrito()
    PaginaCarrito(driver).avanzar_a_checkout()
    return PaginaCheckout(driver)


@pytest.mark.ui
@pytest.mark.smoke
def test_compra_completa_end_to_end(sesion_iniciada):
    """
    Flujo completo de compra: agrega 2 productos, carga datos de Leonardo Carnero,
    chequea que la suma de subtotal + impuestos cierre exacta y finaliza el pedido.
    """
    elegidos = PRODUCTOS[:2]
    checkout = _preparar_carrito_y_entrar_checkout(
        sesion_iniciada, [p["slug"] for p in elegidos]
    )

    checkout.completar_datos_envio(
        COMPRADOR_OK["nombre"],
        COMPRADOR_OK["apellido"],
        COMPRADOR_OK["codigo_postal"],
    )

    # Chequeamos que la cuenta del resumen cierre al centavo
    resumen = checkout.obtener_resumen_importes()
    subtotal_esperado = round(sum(p["precio"] for p in elegidos), 2)
    assert resumen["subtotal"] == subtotal_esperado, (
        f"Subtotal esperado ${subtotal_esperado}, pero mostro ${resumen['subtotal']}"
    )
    assert round(resumen["subtotal"] + resumen["impuesto"], 2) == resumen["total"], (
        f"La suma subtotal + impuesto no da el total mostrado: {resumen}"
    )

    checkout.confirmar_compra()
    assert checkout.obtener_titulo_confirmacion() == "Thank you for your order!"
    assert "dispatched" in checkout.obtener_texto_confirmacion().lower()


@pytest.mark.ui
@pytest.mark.regression
def test_cancelar_checkout_vuelve_al_carrito(sesion_iniciada):
    """Si el usuario se arrepiente en el Paso 1 y cancela, vuelve al carrito con su producto intacto."""
    producto = PRODUCTOS[0]
    checkout = _preparar_carrito_y_entrar_checkout(sesion_iniciada, [producto["slug"]])
    checkout.cancelar_checkout()

    carrito = PaginaCarrito(sesion_iniciada)
    assert carrito.esta_cargada()
    assert producto["nombre"] in carrito.obtener_nombres_en_carrito()


@pytest.mark.ui
@pytest.mark.negativo
@pytest.mark.parametrize(
    "caso",
    CASOS_INVALIDOS,
    ids=[c["id"] for c in CASOS_INVALIDOS],
)
def test_checkout_campos_obligatorios_faltantes(sesion_iniciada, caso):
    """
    Escenarios negativos parametrizados desde JSON: deja vacio nombre, apellido,
    codigo postal o todo junto y confirma que SauceDemo frene con el aviso correcto.
    """
    checkout = _preparar_carrito_y_entrar_checkout(sesion_iniciada, [PRODUCTOS[0]["slug"]])
    checkout.completar_datos_envio(
        caso["nombre"],
        caso["apellido"],
        caso["codigo_postal"],
    )

    mensaje_real = checkout.obtener_mensaje_error()
    assert caso["mensaje_esperado"] in mensaje_real, (
        f"Esperabamos '{caso['mensaje_esperado']}' y aparecio '{mensaje_real}'"
    )
