"""
Page Object de la pantalla del carrito de compras (/cart.html).
Autor: Leonardo Carnero - Comision 26221
"""
from selenium.webdriver.common.by import By

from pages.pagina_base import PaginaBase


class PaginaCarrito(PaginaBase):
    """Permite revisar los articulos elegidos, sacar alguno o pasar al checkout."""

    TITULO_CARRITO = (By.CLASS_NAME, "title")
    ITEMS_CARRITO = (By.CLASS_NAME, "cart_item")
    NOMBRES_ITEMS = (By.CLASS_NAME, "inventory_item_name")
    PRECIOS_ITEMS = (By.CLASS_NAME, "inventory_item_price")
    BOTON_SEGUIR_COMPRANDO = (By.ID, "continue-shopping")
    BOTON_CHECKOUT = (By.ID, "checkout")

    def esta_cargada(self) -> bool:
        return "cart.html" in self.url_actual and self.esta_visible(self.TITULO_CARRITO)

    def obtener_nombres_en_carrito(self) -> list[str]:
        return [elem.text.strip() for elem in self.obtener_elementos(self.NOMBRES_ITEMS)]

    def obtener_precios_en_carrito(self) -> list[float]:
        return [
            float(elem.text.replace("$", "").strip())
            for elem in self.obtener_elementos(self.PRECIOS_ITEMS)
        ]

    def cantidad_items(self) -> int:
        return len(self.obtener_elementos(self.ITEMS_CARRITO))

    def quitar_producto(self, slug_producto: str) -> None:
        """Elimina un producto directamente desde adentro del carrito."""
        self.log.info("Quitando producto del carrito: %s", slug_producto)
        self.hacer_clic((By.ID, f"remove-{slug_producto}"))

    def seguir_comprando(self) -> None:
        """Vuelve al catalogo con el boton Continue Shopping."""
        self.log.info("Haciendo clic en Continue Shopping")
        self.hacer_clic(self.BOTON_SEGUIR_COMPRANDO)
        self.esperar_url_contiene("inventory.html")

    def avanzar_a_checkout(self) -> None:
        """Arranca el proceso de pago hacia el Paso 1 del checkout."""
        self.log.info("Pasando al formulario de checkout")
        self.hacer_clic(self.BOTON_CHECKOUT)
        self.esperar_url_contiene("checkout-step-one.html")
