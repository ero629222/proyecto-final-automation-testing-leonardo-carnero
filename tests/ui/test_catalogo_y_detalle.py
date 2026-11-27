"""
Pruebas de UI: Catalogo de productos, filtros de ordenamiento y ficha de detalle.
Autor: Leonardo Carnero - Comision 26221
"""
import pytest

from pages.pagina_catalogo import PaginaCatalogo
from pages.pagina_detalle_producto import PaginaDetalleProducto
from utils.lector_datos import cargar_json

DATOS_COMPRAS = cargar_json("compras_checkout.json")


@pytest.mark.ui
@pytest.mark.smoke
def test_elementos_principales_catalogo(sesion_iniciada):
    """
    Valida que el catalogo cargue completo: titulo, logo, menu hamburguesa,
    selector de orden y los 6 productos con nombre y precio en dolares.
    """
    catalogo = PaginaCatalogo(sesion_iniciada)

    assert catalogo.esta_cargada(), "La pantalla de catalogo no termino de cargar"
    assert catalogo.obtener_titulo() == "Products"
    assert catalogo.obtener_logo() == "Swag Labs"
    assert catalogo.menu_y_filtro_visibles(), "Falta el menu lateral o el filtro de orden"
    assert catalogo.cantidad_productos() == 6, "SauceDemo deberia mostrar 6 productos"

    nombre, precio = catalogo.obtener_primer_producto()
    assert len(nombre) > 0, "El primer producto vino sin nombre"
    assert precio.startswith("$"), f"El precio '{precio}' no trae el signo $"


@pytest.mark.ui
@pytest.mark.regression
@pytest.mark.parametrize(
    "criterio,tipo",
    [
        ("lohi", "precio_asc"),
        ("hilo", "precio_desc"),
        ("za", "nombre_desc"),
        ("az", "nombre_asc"),
    ],
    ids=["precio_menor_a_mayor", "precio_mayor_a_menor", "nombre_Z_a_A", "nombre_A_a_Z"],
)
def test_ordenamiento_catalogo(sesion_iniciada, criterio, tipo):
    """Prueba los 4 ordenamientos del desplegable y controla que la grilla respete el orden."""
    catalogo = PaginaCatalogo(sesion_iniciada)
    catalogo.ordenar_por(criterio)

    if tipo == "precio_asc":
        precios = catalogo.obtener_precios_productos()
        assert precios == sorted(precios), f"Los precios no quedaron ascendentes: {precios}"
    elif tipo == "precio_desc":
        precios = catalogo.obtener_precios_productos()
        assert precios == sorted(precios, reverse=True), (
            f"Los precios no quedaron descendentes: {precios}"
        )
    elif tipo == "nombre_desc":
        nombres = catalogo.obtener_nombres_productos()
        assert nombres == sorted(nombres, reverse=True), (
            f"Los nombres no quedaron de Z a A: {nombres}"
        )
    else:
        nombres = catalogo.obtener_nombres_productos()
        assert nombres == sorted(nombres), f"Los nombres no quedaron de A a Z: {nombres}"


@pytest.mark.ui
@pytest.mark.regression
def test_navegacion_detalle_producto_y_agregar(sesion_iniciada):
    """
    Entra a la ficha individual de un producto, chequea nombre/precio/descripcion,
    lo suma al carrito desde ahi y vuelve al catalogo confirmando que el badge sigue en 1.
    """
    producto = DATOS_COMPRAS["productos_destacados"][0]
    catalogo = PaginaCatalogo(sesion_iniciada)
    catalogo.abrir_detalle_producto(producto["nombre"])

    detalle = PaginaDetalleProducto(sesion_iniciada)
    assert detalle.obtener_nombre() == producto["nombre"]
    assert detalle.obtener_precio() == producto["precio"]
    assert len(detalle.obtener_descripcion()) > 10, "La descripcion del producto vino vacia"

    detalle.agregar_al_carrito()
    assert catalogo.obtener_cantidad_carrito() == 1

    detalle.volver_al_catalogo()
    assert catalogo.esta_cargada()
    assert catalogo.obtener_cantidad_carrito() == 1
