# Proyecto Final – Framework de Automatización de Pruebas QA

Framework integral de automatización de pruebas desarrollado en **Python** para el Trabajo Final Integrador de **Automatización QA (Comisión 26221)**. Combina pruebas de **interfaz web (UI)** sobre [SauceDemo](https://www.saucedemo.com/) aplicando el patrón **Page Object Model (POM)** y pruebas de **API REST** sobre [JSONPlaceholder](https://jsonplaceholder.typicode.com/), con datos externos en CSV/JSON, reportes HTML autocontenidos, capturas automáticas ante fallos, logging detallado e integración continua con **GitHub Actions**.

- **Autor:** Leonardo Carnero
- **Comisión:** 26221
- **Repositorio sugerido:** `proyecto-final-automation-testing-leonardo-carnero`

---

## 1. Propósito del Proyecto

Este framework evoluciona el trabajo iniciado en la pre-entrega sobre SauceDemo para construir una arquitectura profesional, escalable y mantenible que permite:

- **Validar flujos completos de usuario (UI)** en Chrome visible (con una pausa visual suave de `0.4s` en local para poder ver la carga de cada pantalla sin perder velocidad).
- **Separar completamente** la lógica de interacción con el DOM (`pages/`) de las aserciones y casos de prueba (`tests/`).
- **Ejecutar pruebas dirigidas por datos (Data-Driven Testing)** leyendo escenarios positivos y negativos desde archivos externos `.csv` y `.json`.
- **Probar endpoints REST (API)** cubriendo operaciones `GET`, `POST`, `PUT`, `PATCH`, `DELETE`, validaciones de error `404` y encadenamiento de peticiones dependientes.
- **Generar evidencias claras** tras cada corrida: reporte visual HTML autocontenido, log cronológico paso a paso y screenshots automáticos incrustados en el reporte cuando una prueba de UI falla.

---

## 2. Tecnologías Utilizadas

| Tecnología | Uso en el proyecto |
| :--- | :--- |
| **Python 3.10+** | Lenguaje principal del framework |
| **Pytest 8+** | Motor de ejecución, fixtures, parametrización y marcadores |
| **pytest-html 4+** | Generación de reportes HTML autocontenidos con capturas embebidas |
| **Selenium WebDriver 4+** | Automatización de navegador Chrome (con Selenium Manager integrado) |
| **Requests** | Cliente HTTP para pruebas de API REST |
| **Git & GitHub** | Control de versiones con ramas por funcionalidad y Conventional Commits |
| **GitHub Actions** | Pipeline CI/CD para ejecutar la suite en modo headless y archivar reportes |

---

## 3. Estructura del Proyecto

```text
proyecto-final-automation-testing-leonardo-carnero/
├── .github/
│   └── workflows/
│       └── ci_pruebas.yml              # Pipeline de CI/CD en GitHub Actions
├── config/
│   ├── __init__.py
│   └── entorno.py                      # URLs, timeouts, pausa visual y rutas
├── datos/
│   ├── credenciales_login.csv          # Usuarios válidos, bloqueados y casos negativos (CSV)
│   ├── compras_checkout.json           # Datos de compra, productos y formularios inválidos (JSON)
│   └── publicaciones_api.json          # Payloads y parámetros para pruebas de API (JSON)
├── pages/                              # Patrón Page Object Model (POM)
│   ├── __init__.py
│   ├── pagina_base.py                  # Esperas explícitas (WebDriverWait), clics y pausa visual
│   ├── pagina_login.py                 # Pantalla de autenticación
│   ├── pagina_catalogo.py              # Inventario, ordenamiento, menú lateral y logout
│   ├── pagina_detalle_producto.py      # Ficha individual de cada producto
│   ├── pagina_carrito.py               # Gestión del carrito de compras
│   └── pagina_checkout.py              # Flujo completo de checkout (Paso 1, 2 y confirmación)
├── tests/
│   ├── ui/
│   │   ├── test_autenticacion.py       # Login CSV (7 casos), logout y acceso bloqueado sin login
│   │   ├── test_catalogo_y_detalle.py  # Elementos UI, 4 ordenamientos y ficha de producto
│   │   ├── test_carrito.py             # Altas múltiples, bajas desde catálogo/carrito y continuar
│   │   └── test_proceso_compra.py      # E2E compra + totales, cancelación y negativos JSON
│   └── api/
│       ├── test_publicaciones.py       # GET, POST, PUT, PATCH, DELETE y errores 404
│       └── test_flujo_encadenado.py    # Flujos encadenados usuario -> posts -> comentarios -> CRUD
├── utils/
│   ├── capturas.py                     # Guardado de screenshots con timestamp y conversión base64
│   ├── cliente_api.py                  # Cliente HTTP sobre requests.Session con logging
│   ├── lector_datos.py                 # Lectores de archivos CSV y JSON
│   └── registro_log.py                 # Configuración centralizada de logging
├── reports/
│   ├── screenshots/                    # Capturas automáticas ante fallos (PNG)
│   ├── reporte_final.html              # Reporte HTML generado en cada ejecución
│   └── ejecucion.log                   # Log detallado de pasos y respuestas
├── conftest.py                         # Fixtures (navegador, sesion_iniciada, cliente_api) y hooks
├── pytest.ini                          # Configuración de Pytest, marcadores y reporte HTML
├── requirements.txt                    # Dependencias de Python
└── README.md                           # Documentación del proyecto
```

---

## 4. Instalación de Dependencias

> **Requisito previo:** Tener instalado **Python 3.10 o superior** y **Google Chrome**. Selenium 4 incluye *Selenium Manager*, que descarga y empareja automáticamente el ChromeDriver correcto sin pasos manuales.

### En Windows (VS Code – Terminal CMD)

```cmd
git clone https://github.com/ero629222/proyecto-final-automation-testing-leonardo-carnero.git
cd proyecto-final-automation-testing-leonardo-carnero
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### En Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### En Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 5. Cómo Ejecutar las Pruebas

Con el entorno virtual activado, se puede ejecutar toda la suite o filtrar por marcadores:

```cmd
:: Ejecutar TODA la suite (UI + API) en Chrome visible
pytest

:: Ejecutar solo pruebas de UI (SauceDemo)
pytest -m ui

:: Ejecutar solo pruebas de API (JSONPlaceholder)
pytest -m api

:: Ejecutar pruebas rápidas de humo (Smoke)
pytest -m smoke

:: Ejecutar pruebas de regresión
pytest -m regression

:: Ejecutar solo escenarios negativos (UI + API)
pytest -m negativo

:: Ejecutar flujos encadenados de API
pytest -m encadenado
```

### Velocidad y visualización del navegador

- **Modo por defecto (local):** Chrome se abre maximizado y visible, aplicando una mini pausa visual fija de `0.4` segundos en acciones clave (`PAUSA_VISUAL=0.4`) para observar claramente la carga de cada página manteniendo una ejecución ágil.
- **Modo sin ventana (Headless / CI):** Ideal para servidores o ejecuciones ultra rápidas:

```cmd
:: En CMD (Windows)
set HEADLESS=true && pytest

:: En PowerShell (Windows)
$env:HEADLESS="true"; pytest

:: En Linux / macOS
HEADLESS=true pytest
```

---

## 6. Cobertura de Casos de Prueba

### Pruebas de UI (SauceDemo – 24 ejecuciones parametrizadas)

| Archivo | Casos cubiertos | Datos / Marcadores |
| :--- | :--- | :--- |
| `test_autenticacion.py` | Login con 7 combinaciones (2 válidos, usuario bloqueado, credenciales inexistentes, clave vacía, usuario vacío, ambos vacíos), cierre de sesión desde menú hamburguesa y bloqueo al acceder directo a `/inventory.html` sin sesión. | `datos/credenciales_login.csv` · `ui`, `smoke`, `regression`, `negativo` |
| `test_catalogo_y_detalle.py` | Validación completa de elementos del catálogo y primer producto, los 4 criterios de ordenamiento (precio asc/desc, nombre A-Z y Z-A) y navegación a ficha de detalle agregando al carrito. | `datos/compras_checkout.json` · `ui`, `smoke`, `regression` |
| `test_carrito.py` | Carga de múltiples productos con control de badge y precios, eliminación desde catálogo y desde carrito hasta vaciarlo, y retorno con `Continue Shopping` conservando ítems. | `datos/compras_checkout.json` · `ui`, `smoke`, `regression` |
| `test_proceso_compra.py` | Flujo E2E completo (carrito -> datos de envío -> validación matemática `subtotal + impuesto == total` -> confirmación), cancelación de checkout y 4 escenarios negativos con campos obligatorios faltantes. | `datos/compras_checkout.json` · `ui`, `smoke`, `regression`, `negativo` |

### Pruebas de API (JSONPlaceholder – 13 ejecuciones)

| Archivo | Casos cubiertos | Datos / Marcadores |
| :--- | :--- | :--- |
| `test_publicaciones.py` | `GET /posts` (listado completo + esquema y headers), `GET /posts/{id}` (3 casos parametrizados), `GET /posts/999999` (`404`), `POST /posts` (2 payloads desde JSON -> `201`), `PUT /posts/1`, `PATCH /posts/1`, `DELETE /posts/1` y endpoint inexistente (`404`). | `datos/publicaciones_api.json` · `api`, `smoke`, `regression`, `negativo` |
| `test_flujo_encadenado.py` | Flujo encadenado 1 (`GET /users/1` -> `GET /posts?userId=1` -> `GET /posts/{id}/comments` -> `POST /posts` con ese `userId`) y Flujo encadenado 2 (ciclo `POST` -> comprobación `404` del mock -> `PATCH` -> `DELETE`). | `api`, `encadenado` |

---

## 7. Cómo Interpretar los Reportes Generados

Después de cada ejecución, toda la evidencia queda organizada en la carpeta `reports/`:

1. **Reporte HTML (`reports/reporte_final.html`)**:
   - Abrilo en el navegador (en CMD: `start reports\reporte_final.html`).
   - En la parte superior muestra la metadata del proyecto (**Autor: Leonardo Carnero**, **Comisión: 26221**, modo de navegador) y el resumen numérico de pruebas **Passed / Failed / Skipped / Errors** junto con el tiempo total.
   - En la tabla inferior se puede filtrar por estado y desplegar cada caso para ver su duración, el log capturado y —si una prueba de UI falló— la **captura de pantalla incrustada directamente dentro del HTML**.
2. **Registro detallado (`reports/ejecucion.log`)**:
   - Archivo cronológico con fecha/hora, nivel (`INFO`/`ERROR`), módulo (clase Page Object, `ClienteAPI` o `conftest`) y cada paso ejecutado (URLs visitadas, acciones sobre botones, códigos HTTP y tiempos de respuesta en milisegundos).
3. **Capturas de pantalla ante fallos (`reports/screenshots/`)**:
   - Si un test de UI falla, el hook `pytest_runtest_makereport` guarda automáticamente un archivo con formato `YYYYMMDD_HHMMSS_FALLO_<nombre_del_test>.png`.

---

## 8. Integración Continua (GitHub Actions) y Flujo Git

- Cada `push` o `Pull Request` hacia `main` dispara automáticamente el workflow [ci_pruebas.yml](.github/workflows/ci_pruebas.yml), que corre la suite completa en Ubuntu + Chrome Headless y sube la carpeta `reports/` como artefacto descargable (`reportes-qa-leonardo-carnero`).
- El proyecto fue construido siguiendo un flujo ordenado de ramas por funcionalidad (`feat/base-y-config`, `feat/pom-y-pruebas-ui`, `feat/pruebas-api`, `feat/ci-y-documentacion`) integradas a `main` mediante merges explícitos y mensajes bajo el estándar **Conventional Commits**.

---

## Autor

**Leonardo Carnero**  
Curso: Automatización de Testing QA – **Comisión 26221**
