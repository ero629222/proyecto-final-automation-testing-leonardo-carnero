"""
Page Object del flujo completo de Checkout (Paso 1, Paso 2 y Confirmacion).
Autor: Leonardo Carnero - Comision 26221
"""
import re

from selenium.webdriver.common.by import By

from pages.pagina_base import PaginaBase


class PaginaCheckout(PaginaBase):
    """Cubre carga de datos del comprador, resumen de importes y cierre del pedido."""

    # Paso 1: Datos personales
    CAMPO_NOMBRE = (By.ID, "first-name")
    CAMPO_APELLIDO = (By.ID, "last-name")
    CAMPO_CODIGO_POSTAL = (By.ID, "postal-code")
    BOTON_CONTINUAR = (By.ID, "continue")
    BOTON_CANCELAR = (By.ID, "cancel")
    MENSAJE_ERROR = (By.CSS_SELECTOR, "[data-test='error']")

    # Paso 2: Resumen e importes
    ETIQUETA_SUBTOTAL = (By.CLASS_NAME, "summary_subtotal_label")
    ETIQUETA_IMPUESTO = (By.CLASS_NAME, "summary_tax_label")
    ETIQUETA_TOTAL = (By.CLASS_NAME, "summary_total_label")
    BOTON_FINALIZAR = (By.ID, "finish")

    # Paso 3: Orden confirmada
    TITULO_CONFIRMACION = (By.CLASS_NAME, "complete-header")
    TEXTO_CONFIRMACION = (By.CLASS_NAME, "complete-text")
    BOTON_VOLVER_INICIO = (By.ID, "back-to-products")

    @staticmethod
    def _extraer_monto(texto: str) -> float:
        """Saca el numero decimal de etiquetas tipo 'Item total: $39.98'."""
        coincidencia = re.search(r"\$([0-9]+(?:\.[0-9]+)?)", texto)
        if not coincidencia:
            raise ValueError(f"No se pudo leer un importe valido en: '{texto}'")
        return float(coincidencia.group(1))

    def completar_datos_envio(self, nombre: str, apellido: str, codigo_postal: str) -> None:
        """Llena el formulario del Paso 1 y aprieta Continue."""
        self.log.info(
            "Cargando datos de checkout -> nombre='%s', apellido='%s', cp='%s'",
            nombre,
            apellido,
            codigo_postal,
        )
        self.escribir_texto(self.CAMPO_NOMBRE, nombre)
        self.escribir_texto(self.CAMPO_APELLIDO, apellido)
        self.escribir_texto(self.CAMPO_CODIGO_POSTAL, codigo_postal)
        self.hacer_clic(self.BOTON_CONTINUAR)

    def cancelar_checkout(self) -> None:
        """Cancela el checkout para volver a la vista anterior."""
        self.log.info("Cancelando proceso de checkout")
        self.hacer_clic(self.BOTON_CANCELAR)

    def obtener_mensaje_error(self) -> str:
        error = self.obtener_texto(self.MENSAJE_ERROR)
        self.log.info("Error de validacion en checkout: %s", error)
        return error

    def obtener_resumen_importes(self) -> dict[str, float]:
        """Lee subtotal, impuestos y total final del Paso 2 para chequear que la cuenta cierre."""
        self.esperar_url_contiene("checkout-step-two.html")
        subtotal = self._extraer_monto(self.obtener_texto(self.ETIQUETA_SUBTOTAL))
        impuesto = self._extraer_monto(self.obtener_texto(self.ETIQUETA_IMPUESTO))
        total = self._extraer_monto(self.obtener_texto(self.ETIQUETA_TOTAL))
        self.log.info(
            "Resumen de compra -> Subtotal: $%.2f | Impuesto: $%.2f | Total: $%.2f",
            subtotal,
            impuesto,
            total,
        )
        return {"subtotal": subtotal, "impuesto": impuesto, "total": total}

    def confirmar_compra(self) -> None:
        """Aprieta Finish y espera la pantalla final de orden completada."""
        self.log.info("Confirmando la compra con el boton Finish")
        self.hacer_clic(self.BOTON_FINALIZAR)
        self.esperar_url_contiene("checkout-complete.html")

    def obtener_titulo_confirmacion(self) -> str:
        return self.obtener_texto(self.TITULO_CONFIRMACION)

    def obtener_texto_confirmacion(self) -> str:
        return self.obtener_texto(self.TEXTO_CONFIRMACION)
