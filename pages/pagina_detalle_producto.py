"""
Page Object de la ficha individual de un producto.
Autor: Leonardo Carnero - Comision 26221
"""
from selenium.webdriver.common.by import By

from pages.pagina_base import PaginaBase


class PaginaDetalleProducto(PaginaBase):
    """Modela la pantalla /inventory-item.html con la info detallada de un articulo."""

    NOMBRE_DETALLE = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    PRECIO_DETALLE = (By.CSS_SELECTOR, "[data-test='inventory-item-price']")
    DESCRIPCION_DETALLE = (By.CSS_SELECTOR, "[data-test='inventory-item-desc']")
    BOTON_AGREGAR = (By.CSS_SELECTOR, "[data-test='add-to-cart'], button[id^='add-to-cart']")
    BOTON_QUITAR = (By.CSS_SELECTOR, "[data-test='remove'], button[id^='remove']")
    BOTON_VOLVER = (By.ID, "back-to-products")

    def obtener_nombre(self) -> str:
        return self.obtener_texto(self.NOMBRE_DETALLE)

    def obtener_precio(self) -> float:
        texto_precio = self.obtener_texto(self.PRECIO_DETALLE)
        return float(texto_precio.replace("$", "").strip())

    def obtener_descripcion(self) -> str:
        return self.obtener_texto(self.DESCRIPCION_DETALLE)

    def agregar_al_carrito(self) -> None:
        """Agrega el producto que estamos mirando desde su ficha."""
        self.log.info("Agregando producto desde la ficha de detalle")
        self.hacer_clic(self.BOTON_AGREGAR)

    def quitar_del_carrito(self) -> None:
        """Quita el producto desde su ficha de detalle."""
        self.log.info("Quitando producto desde la ficha de detalle")
        self.hacer_clic(self.BOTON_QUITAR)

    def volver_al_catalogo(self) -> None:
        """Aprieta 'Back to products' para regresar a la lista completa."""
        self.log.info("Volviendo al catalogo principal")
        self.hacer_clic(self.BOTON_VOLVER)
        self.esperar_url_contiene("inventory.html")
