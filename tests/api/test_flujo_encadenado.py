"""
Pruebas de API: Encadenamiento de peticiones dependientes entre si.
Autor: Leonardo Carnero - Comision 26221

Aca demostramos flujos reales donde el dato que devuelve una peticion
se usa directamente para armar y validar la siguiente llamada HTTP.
"""
import pytest


@pytest.mark.api
@pytest.mark.encadenado
def test_flujo_encadenado_usuario_posts_y_comentarios(cliente_api):
    """
    Flujo encadenado en 4 pasos:
    1) Buscamos el usuario 1 y sacamos su id y nombre.
    2) Consultamos los posts filtrando por ese userId.
    3) Con el id del primer post del usuario, traemos sus comentarios.
    4) Creamos una nueva publicacion asociada a ese mismo userId.
    """
    # Paso 1: obtener usuario base
    resp_usuario = cliente_api.get("/users/1")
    assert resp_usuario.status_code == 200
    usuario = resp_usuario.json()
    id_usuario = usuario["id"]
    assert id_usuario == 1
    assert "@" in usuario["email"]

    # Paso 2: listar publicaciones filtradas por ese usuario
    resp_posts = cliente_api.get("/posts", params={"userId": id_usuario})
    assert resp_posts.status_code == 200
    posts_usuario = resp_posts.json()
    assert len(posts_usuario) > 0, "El usuario deberia tener al menos una publicacion"
    assert all(p["userId"] == id_usuario for p in posts_usuario)

    primer_post_id = posts_usuario[0]["id"]

    # Paso 3: pedir los comentarios del primer post que encontramos recien
    resp_comentarios = cliente_api.get(f"/posts/{primer_post_id}/comments")
    assert resp_comentarios.status_code == 200
    comentarios = resp_comentarios.json()
    assert len(comentarios) > 0
    assert all(c["postId"] == primer_post_id for c in comentarios)
    assert all("@" in c["email"] for c in comentarios)

    # Paso 4: crear un nuevo post usando el id_usuario que obtuvimos en el paso 1
    nuevo_post = {
        "title": f"Post encadenado de {usuario['name']}",
        "body": "Generado dinamicamente en la suite de Leonardo Carnero (Comision 26221).",
        "userId": id_usuario,
    }
    resp_creacion = cliente_api.post("/posts", payload=nuevo_post)
    assert resp_creacion.status_code == 201
    creado = resp_creacion.json()
    assert creado["userId"] == id_usuario
    assert creado["title"] == nuevo_post["title"]
    assert "id" in creado


@pytest.mark.api
@pytest.mark.encadenado
def test_flujo_encadenado_ciclo_de_vida_publicacion(cliente_api):
    """
    Encadena creacion -> verificacion de comportamiento mock -> actualizacion -> borrado:
    1) POST /posts crea el recurso (JSONPlaceholder devuelve id 101 sin persistirlo en disco).
    2) Comprobamos que GET /posts/{nuevo_id} devuelva 404 (comportamiento esperado de la API mock).
    3) Encadenamos PATCH y DELETE sobre un recurso persistido del mismo usuario.
    """
    # Paso 1: crear recurso
    payload_inicial = {
        "title": "Ciclo de vida REST - Leonardo Carnero",
        "body": "Probando encadenamiento de alta, modificacion y baja.",
        "userId": 1,
    }
    resp_post = cliente_api.post("/posts", payload=payload_inicial)
    assert resp_post.status_code == 201
    nuevo_id = resp_post.json()["id"]
    assert isinstance(nuevo_id, int) and nuevo_id > 100

    # Paso 2: JSONPlaceholder simula el alta pero no persiste el id 101 en su base
    resp_consulta_mock = cliente_api.get(f"/posts/{nuevo_id}")
    assert resp_consulta_mock.status_code == 404

    # Paso 3: tomamos un post existente del mismo usuario, lo actualizamos y lo borramos
    resp_lista = cliente_api.get("/posts", params={"userId": payload_inicial["userId"]})
    assert resp_lista.status_code == 200
    id_existente = resp_lista.json()[0]["id"]

    resp_patch = cliente_api.patch(
        f"/posts/{id_existente}",
        payload={"title": "Titulo ajustado en flujo encadenado"},
    )
    assert resp_patch.status_code == 200
    assert resp_patch.json()["title"] == "Titulo ajustado en flujo encadenado"

    resp_delete = cliente_api.delete(f"/posts/{id_existente}")
    assert resp_delete.status_code == 200
    assert resp_delete.json() == {}
