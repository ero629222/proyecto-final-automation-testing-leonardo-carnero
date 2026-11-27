"""
Page Object del catalogo principal de productos (Inventario).
Autor: Leonardo Carnero - Comision 26221
"""
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from pages.pagina_base import PaginaBase


class PaginaCatalogo(PaginaBase):
    """Acciones y consultas sobre la vista /inventory.html de SauceDemo."""

    TITULO_SECCION = (By.CLASS_NAME, "title")
    LOGO_APP = (By.CLASS_NAME, "app_logo")
    BOTON_MENU = (By.ID, "react-burger-menu-btn")
    ENLACE_LOGOUT = (By.ID, "logout_sidebar_link")
    SELECTOR_ORDEN = (By.CLASS_NAME, "product_sort_container")
    TARJETAS_PRODUCTO = (By.CLASS_NAME, "inventory_item")
    NOMBRES_PRODUCTO = (By.CLASS_NAME, "inventory_item_name")
    PRECIOS_PRODUCTO = (By.CLASS_NAME, "inventory_item_price")
    ENLACE_CARRITO = (By.CLASS_NAME, "shopping_cart_link")
    INSIGNIA_CARRITO = (By.CLASS_NAME, "shopping_cart_badge")

    def esta_cargada(self) -> bool:
        """Verifica que realmente aterrizamos en el catalogo de productos."""
        return (
            "inventory.html" in self.url_actual
            and self.esta_visible(self.TITULO_SECCION)
            and self.obtener_texto(self.TITULO_SECCION).lower() == "products"
        )

    def obtener_titulo(self) -> str:
        return self.obtener_texto(self.TITULO_SECCION)

    def obtener_logo(self) -> str:
        return self.obtener_texto(self.LOGO_APP)

    def menu_y_filtro_visibles(self) -> bool:
        """Chequea que esten visibles el menu hamburguesa y el desplegable de orden."""
        return self.esta_visible(self.BOTON_MENU) and self.esta_visible(self.SELECTOR_ORDEN)

    def cantidad_productos(self) -> int:
        return len(self.obtener_elementos(self.TARJETAS_PRODUCTO))

    def obtener_nombres_productos(self) -> list[str]:
        return [elem.text.strip() for elem in self.obtener_elementos(self.NOMBRES_PRODUCTO)]

    def obtener_precios_productos(self) -> list[float]:
        """Convierte los textos '$29.99' en numeros flotantes para poder compararlos bien."""
        elementos = self.obtener_elementos(self.PRECIOS_PRODUCTO)
        return [float(elem.text.replace("$", "").strip()) for elem in elementos]

    def obtener_primer_producto(self) -> tuple[str, str]:
        """Devuelve (nombre, precio_texto) del primer producto que aparece en la grilla."""
        tarjetas = self.obtener_elementos(self.TARJETAS_PRODUCTO)
        primera = tarjetas[0]
        nombre = primera.find_element(*self.NOMBRES_PRODUCTO).text.strip()
        precio = primera.find_element(*self.PRECIOS_PRODUCTO).text.strip()
        return nombre, precio

    def ordenar_por(self, valor_opcion: str) -> None:
        """
        Cambia el orden del catalogo usando el value del <select>:
        'az' (A-Z), 'za' (Z-A), 'lohi' (menor a mayor precio), 'hilo' (mayor a menor precio).
        """
        self.log.info("Ordenando catalogo con criterio: %s", valor_opcion)
        desplegable = self.esperar_visible(self.SELECTOR_ORDEN)
        Select(desplegable).select_by_value(valor_opcion)
        self.pausa_visual()

    def agregar_producto(self, slug_producto: str) -> None:
        """Agrega al carrito el producto indicado por su identificador (ej: 'sauce-labs-backpack')."""
        self.log.info("Agregando al carrito el producto: %s", slug_producto)
        self.hacer_clic((By.ID, f"add-to-cart-{slug_producto}"))

    def quitar_producto(self, slug_producto: str) -> None:
        """Saca del carrito un producto directamente desde el boton Remove del catalogo."""
        self.log.info("Quitando del carrito desde catalogo: %s", slug_producto)
        self.hacer_clic((By.ID, f"remove-{slug_producto}"))

    def abrir_detalle_producto(self, nombre_producto: str) -> None:
        """Hace clic en el titulo de un producto para entrar a su ficha individual."""
        self.log.info("Entrando al detalle del producto: %s", nombre_producto)
        localizador = (
            By.XPATH,
            f"//div[@class='inventory_item_name ' and normalize-space()='{nombre_producto}'] | "
            f"//div[contains(@class,'inventory_item_name') and normalize-space()='{nombre_producto}']",
        )
        self.hacer_clic(localizador)
        self.esperar_url_contiene("inventory-item.html")

    def obtener_cantidad_carrito(self) -> int:
        """Devuelve el numerito del globo rojo del carrito (0 si no aparece)."""
        insignias = self.obtener_elementos(self.INSIGNIA_CARRITO)
        if not insignias:
            return 0
        return int(insignias[0].text.strip())

    def ir_al_carrito(self) -> None:
        """Entra a la pantalla del carrito de compras."""
        self.log.info("Navegando a la pantalla del carrito")
        self.hacer_clic_js(self.ENLACE_CARRITO)
        self.esperar_url_contiene("cart.html")

    def cerrar_sesion(self) -> None:
        """Despliega el menu hamburguesa y aprieta Logout para volver al login."""
        self.log.info("Cerrando sesion desde el menu lateral")
        self.hacer_clic_js(self.BOTON_MENU)
        self.hacer_clic_js(self.ENLACE_LOGOUT)
