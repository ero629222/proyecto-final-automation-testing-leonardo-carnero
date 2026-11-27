"""
Pruebas de UI: Interaccion completa con el carrito de compras.
Autor: Leonardo Carnero - Comision 26221
"""
import pytest

from pages.pagina_carrito import PaginaCarrito
from pages.pagina_catalogo import PaginaCatalogo
from utils.lector_datos import cargar_json

DATOS_COMPRAS = cargar_json("compras_checkout.json")
PRODUCTOS = DATOS_COMPRAS["productos_destacados"]


@pytest.mark.ui
@pytest.mark.smoke
def test_agregar_multiples_productos_al_carrito(sesion_iniciada):
    """Suma varios productos del JSON, controla el badge y verifica nombres y precios en el carrito."""
    catalogo = PaginaCatalogo(sesion_iniciada)

    for prod in PRODUCTOS:
        catalogo.agregar_producto(prod["slug"])

    assert catalogo.obtener_cantidad_carrito() == len(PRODUCTOS)

    catalogo.ir_al_carrito()
    carrito = PaginaCarrito(sesion_iniciada)
    assert carrito.esta_cargada()
    assert carrito.cantidad_items() == len(PRODUCTOS)

    nombres_esperados = [p["nombre"] for p in PRODUCTOS]
    precios_esperados = [p["precio"] for p in PRODUCTOS]
    assert carrito.obtener_nombres_en_carrito() == nombres_esperados
    assert carrito.obtener_precios_en_carrito() == precios_esperados


@pytest.mark.ui
@pytest.mark.regression
def test_quitar_producto_desde_catalogo_y_carrito(sesion_iniciada):
    """
    Agrega dos articulos, saca uno desde el mismo catalogo y despues entra al carrito
    para borrar el que quedaba hasta dejarlo vacio.
    """
    catalogo = PaginaCatalogo(sesion_iniciada)
    primero = PRODUCTOS[0]
    segundo = PRODUCTOS[1]

    catalogo.agregar_producto(primero["slug"])
    catalogo.agregar_producto(segundo["slug"])
    assert catalogo.obtener_cantidad_carrito() == 2

    # Sacamos el primero sin salir del inventario
    catalogo.quitar_producto(primero["slug"])
    assert catalogo.obtener_cantidad_carrito() == 1

    # Ahora entramos al carrito y sacamos el segundo
    catalogo.ir_al_carrito()
    carrito = PaginaCarrito(sesion_iniciada)
    assert carrito.obtener_nombres_en_carrito() == [segundo["nombre"]]

    carrito.quitar_producto(segundo["slug"])
    assert carrito.cantidad_items() == 0
    assert catalogo.obtener_cantidad_carrito() == 0


@pytest.mark.ui
@pytest.mark.regression
def test_boton_seguir_comprando_conserva_carrito(sesion_iniciada):
    """Verifica que apretar 'Continue Shopping' vuelva al catalogo sin perder lo cargado."""
    catalogo = PaginaCatalogo(sesion_iniciada)
    producto = PRODUCTOS[0]

    catalogo.agregar_producto(producto["slug"])
    catalogo.ir_al_carrito()

    carrito = PaginaCarrito(sesion_iniciada)
    carrito.seguir_comprando()

    assert catalogo.esta_cargada()
    assert catalogo.obtener_cantidad_carrito() == 1
