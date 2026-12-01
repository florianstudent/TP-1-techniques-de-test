"""Tests d'intégration de l'API REST Flask du service de triangulation.

Vérifie les codes de statut HTTP, les formats de réponses JSON et les cas
d'erreur des points d'entrée de l'API.
"""

from unittest.mock import patch

import pytest

import app as app_module
from geometry import Point, PointSet


@pytest.fixture(autouse=True)
def reset_point_sets_db():
    """Réinitialise le stockage en mémoire avant et après chaque test.

    Garantit qu'aucun jeu de points ne fuit d'un test à l'autre dans
    point_sets_db.
    """
    app_module.point_sets_db.clear()
    yield
    app_module.point_sets_db.clear()


@pytest.mark.parametrize(
    "point_set_id",
    [
        "123e4567-e89b-12d3-a456-426614174000",
        "223e4567-e89b-12d3-a456-426614174001",
        "323e4567-e89b-12d3-a456-426614174002",
    ],
)
def test_triangulation_api_valid_request(client, point_set_id):
    """Test 1 : Test d'une requête valide avec un PointSetID existant.

    Vérifie l'envoi d'une réponse 200 contenant les triangles au format JSON
    attendu lorsque le PointSet est présent dans point_sets_db.
    """
    app_module.point_sets_db[point_set_id] = PointSet(
        id=point_set_id,
        points=[
            Point(x=0.0, y=0.0),
            Point(x=1.0, y=0.0),
            Point(x=0.5, y=1.0),
        ],
    )

    response = client.get(f"/pointsets/{point_set_id}/triangulate")

    assert response.status_code == 200
    assert response.content_type == "application/json"
    data = response.get_json()
    assert data["id"] == point_set_id
    assert "triangles" in data
    assert len(data["triangles"]) >= 1


@pytest.mark.parametrize(
    "invalid_id",
    [
        "not-a-uuid",
        "12345",
        "xyz-abc-def-ghi",
    ],
)
def test_triangulation_api_invalid_format(client, invalid_id):
    """Test 2 : Test d'un PointSetID absent ou au format non reconnu.

    Vérifie l'envoi d'une réponse 404 contenant une clé error lorsque
    l'identifiant ne correspond à aucun PointSet enregistré.
    """
    response = client.get(f"/pointsets/{invalid_id}/triangulate")

    assert response.status_code == 404
    data = response.get_json()
    assert "error" in data


@pytest.mark.parametrize(
    "missing_id",
    [
        "00000000-0000-0000-0000-000000000000",
        "11111111-1111-1111-1111-111111111111",
        "22222222-2222-2222-2222-222222222222",
    ],
)
def test_triangulation_api_not_found(client, missing_id):
    """Test 3 : Test d'un PointSetID inexistant.

    Vérifie l'envoi d'une réponse 404 contenant une clé error si le PointSetID
    n'existe pas dans point_sets_db.
    """
    response = client.get(f"/pointsets/{missing_id}/triangulate")

    assert response.status_code == 404
    data = response.get_json()
    assert "error" in data


@pytest.mark.parametrize(
    "point_set_id",
    [
        "123e4567-e89b-12d3-a456-426614174020",
        "123e4567-e89b-12d3-a456-426614174021",
        "123e4567-e89b-12d3-a456-426614174022",
    ],
)
@patch("app.compute_triangulation")
def test_triangulation_api_computation_error(mock_compute, client, point_set_id):
    """Test 4 : Test d'une erreur d'exécution lors du calcul de triangulation.

    Vérifie l'envoi d'une réponse 500 contenant une clé error lorsqu'une
    erreur survient pendant l'appel à compute_triangulation.
    """
    app_module.point_sets_db[point_set_id] = PointSet(
        id=point_set_id,
        points=[
            Point(x=0.0, y=0.0),
            Point(x=1.0, y=0.0),
            Point(x=0.5, y=1.0),
        ],
    )
    mock_compute.side_effect = ConnectionError("Manager offline")

    response = client.get(f"/pointsets/{point_set_id}/triangulate")

    assert response.status_code == 500
    data = response.get_json()
    assert "error" in data


def test_create_point_set_invalid_payload(client):
    """Test 5 : Test de création d'un PointSet avec un corps invalide ou incomplet.

    Vérifie qu'une requête POST /pointsets sans données, sans 'id' ou sans
    'points' retourne une réponse 400 contenant une clé error.
    """
    response_empty = client.post("/pointsets", json={})
    assert response_empty.status_code == 400
    assert "error" in response_empty.get_json()

    response_missing_points = client.post("/pointsets", json={"id": "ps_missing"})
    assert response_missing_points.status_code == 400
    assert "error" in response_missing_points.get_json()


def test_create_point_set_invalid_points_format(client):
    """Test 6 : Test de création d'un PointSet avec des points mal formés.

    Vérifie qu'une requête POST /pointsets dont les points n'ont pas les
    coordonnées 'x' et 'y' attendues retourne une réponse 400.
    """
    response_missing_y = client.post(
        "/pointsets",
        json={"id": "ps_bad_point", "points": [{"x": 1.0}]},
    )
    assert response_missing_y.status_code == 400
    assert "error" in response_missing_y.get_json()

    response_bad_type = client.post(
        "/pointsets",
        json={"id": "ps_bad_type", "points": "not_a_list"},
    )
    assert response_bad_type.status_code == 400
    assert "error" in response_bad_type.get_json()


def test_create_and_get_point_set_success(client):
    """Test 7 : Test d'enregistrement et de consultation d'un PointSet valide.

    Vérifie qu'un POST /pointsets valide retourne 201 et qu'un GET /pointsets/<id>
    suivant retourne 200 avec l'identifiant et les points enregistrés.
    """
    payload = {
        "id": "ps_valid_01",
        "points": [
            {"x": 0.0, "y": 0.0},
            {"x": 1.0, "y": 0.0},
            {"x": 0.0, "y": 1.0},
        ],
    }

    create_resp = client.post("/pointsets", json=payload)
    assert create_resp.status_code == 201
    assert "ps_valid_01" in create_resp.get_json()["message"]

    get_resp = client.get("/pointsets/ps_valid_01")
    assert get_resp.status_code == 200
    data = get_resp.get_json()
    assert data["id"] == "ps_valid_01"
    assert data["points"] == payload["points"]


def test_get_point_set_not_found(client):
    """Test 8 : Test de consultation d'un PointSet inexistant.

    Vérifie qu'un GET /pointsets/<id> sur un identifiant absent de
    point_sets_db retourne une réponse 404 contenant une clé error.
    """
    response = client.get("/pointsets/ps_unknown")
    assert response.status_code == 404
    assert "error" in response.get_json()


@pytest.mark.parametrize(
    "invalid_point",
    [
        42,
        "abc",
        None,
        (1.0,),
        {"x": 1.0, "y": 2.0},
    ],
)
def test_api_triangulate_invalid_point_format_returns_500(client, invalid_point):
    """Test 9 : Test d'un appel API avec un point au format invalide.

    Vérifie que l'endpoint GET /pointsets/<id>/triangulate renvoie une réponse 500
    avec un message d'erreur explicite lorsqu'un point du PointSet n'est ni un
    Point, ni un tuple ou une liste de deux coordonnées.
    """
    ps_id = "123e4567-e89b-12d3-a456-426614174030"
    app_module.point_sets_db[ps_id] = PointSet(
        id=ps_id,
        points=[Point(x=0.0, y=0.0), Point(x=1.0, y=0.0), invalid_point],
    )

    response = client.get(f"/pointsets/{ps_id}/triangulate")

    assert response.status_code == 500
    data = response.get_json()
    assert "Format de point invalide" in data["error"]
