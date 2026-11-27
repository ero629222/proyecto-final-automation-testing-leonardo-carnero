"""
Pruebas de API REST (CRUD + negativos) sobre JSONPlaceholder.
Autor: Leonardo Carnero - Comision 26221

Cubrimos metodos GET, POST, PUT, PATCH y DELETE validando codigos HTTP,
cabeceras, estructura JSON y casos de error 404.
"""
import pytest

from utils.lector_datos import cargar_json

DATOS_API = cargar_json("publicaciones_api.json")
CAMPOS_POST = {"userId", "id", "title", "body"}


@pytest.mark.api
@pytest.mark.smoke
def test_listar_todas_las_publicaciones(cliente_api):
    """GET /posts: valida codigo 200, tipo JSON, lista completa y esquema del primer item."""
    respuesta = cliente_api.get("/posts")

    assert respuesta.status_code == 200
    assert "application/json" in respuesta.headers.get("Content-Type", "")

    lista = respuesta.json()
    assert isinstance(lista, list)
    assert len(lista) == 100, f"Esperabamos 100 publicaciones y vinieron {len(lista)}"

    primero = lista[0]
    assert CAMPOS_POST.issubset(primero.keys())
    assert isinstance(primero["id"], int)
    assert isinstance(primero["userId"], int)
    assert isinstance(primero["title"], str) and len(primero["title"]) > 0


@pytest.mark.api
@pytest.mark.regression
@pytest.mark.parametrize(
    "consulta",
    DATOS_API["consultas_existentes"],
    ids=[f"post_{c['id']}" for c in DATOS_API["consultas_existentes"]],
)
def test_obtener_publicacion_por_id(cliente_api, consulta):
    """GET /posts/{id} parametrizado desde JSON: chequea que coincidan id y userId."""
    respuesta = cliente_api.get(f"/posts/{consulta['id']}")

    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert CAMPOS_POST.issubset(cuerpo.keys())
    assert cuerpo["id"] == consulta["id"]
    assert cuerpo["userId"] == consulta["userId"]
    assert len(cuerpo["body"].strip()) > 0


@pytest.mark.api
@pytest.mark.negativo
def test_obtener_publicacion_inexistente_devuelve_404(cliente_api):
    """Escenario negativo: pedir un ID que no existe tiene que responder 404 y objeto vacio."""
    respuesta = cliente_api.get("/posts/999999")

    assert respuesta.status_code == 404
    assert respuesta.json() == {}


@pytest.mark.api
@pytest.mark.smoke
@pytest.mark.parametrize(
    "datos_post",
    DATOS_API["nuevas_publicaciones"],
    ids=[p["id_caso"] for p in DATOS_API["nuevas_publicaciones"]],
)
def test_crear_publicacion_con_datos_json(cliente_api, datos_post):
    """POST /posts: manda payloads desde JSON externo y verifica 201 Created + campos devueltos."""
    payload = {
        "title": datos_post["title"],
        "body": datos_post["body"],
        "userId": datos_post["userId"],
    }
    respuesta = cliente_api.post("/posts", payload=payload)

    assert respuesta.status_code == 201
    creado = respuesta.json()
    assert creado["title"] == payload["title"]
    assert creado["body"] == payload["body"]
    assert creado["userId"] == payload["userId"]
    assert isinstance(creado.get("id"), int) and creado["id"] > 0


@pytest.mark.api
@pytest.mark.regression
def test_actualizar_publicacion_completa_put(cliente_api):
    """PUT /posts/1: reemplaza la publicacion entera y valida los valores nuevos."""
    payload = DATOS_API["actualizacion_put"]
    respuesta = cliente_api.put("/posts/1", payload=payload)

    assert respuesta.status_code == 200
    actualizado = respuesta.json()
    assert actualizado["id"] == payload["id"]
    assert actualizado["title"] == payload["title"]
    assert actualizado["body"] == payload["body"]
    assert actualizado["userId"] == payload["userId"]


@pytest.mark.api
@pytest.mark.regression
def test_actualizar_publicacion_parcial_patch(cliente_api):
    """PATCH /posts/1: cambia solamente el titulo sin perder el resto de los campos."""
    payload = DATOS_API["actualizacion_patch"]
    respuesta = cliente_api.patch("/posts/1", payload=payload)

    assert respuesta.status_code == 200
    parchado = respuesta.json()
    assert parchado["id"] == 1
    assert parchado["title"] == payload["title"]
    assert "body" in parchado and len(parchado["body"]) > 0


@pytest.mark.api
@pytest.mark.smoke
def test_eliminar_publicacion_delete(cliente_api):
    """DELETE /posts/1: confirma borrado exitoso con codigo 200 y cuerpo vacio."""
    respuesta = cliente_api.delete("/posts/1")

    assert respuesta.status_code == 200
    assert respuesta.json() == {}


@pytest.mark.api
@pytest.mark.negativo
def test_endpoint_inexistente_devuelve_404(cliente_api):
    """Escenario negativo: pegarle a una ruta que no existe debe responder 404 Not Found."""
    respuesta = cliente_api.get("/ruta-inexistente-comision-26221")

    assert respuesta.status_code == 404
