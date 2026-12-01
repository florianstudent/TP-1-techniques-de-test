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
        "123e4567-e89b-12d3-a456-426614174010",
        "123e4567-e89b-12d3-a456-426614174011",
        "123e4567-e89b-12d3-a456-426614174012",
    ],
)
@patch("app.compute_triangulation")
def test_triangulation_api_failure(mock_compute, client, point_set_id):
    """Test 4 : Test d'un échec de triangulation.

    Vérifie l'envoi d'une réponse 500 contenant une clé error associée si
    compute_triangulation lève une exception.
    """
    app_module.point_sets_db[point_set_id] = PointSet(
        id=point_set_id,
        points=[
            Point(x=0.0, y=0.0),
            Point(x=1.0, y=0.0),
            Point(x=0.5, y=1.0),
        ],
    )
    mock_compute.side_effect = ValueError("Algorithm failed")

    response = client.get(f"/pointsets/{point_set_id}/triangulate")

    assert response.status_code == 500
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
    """Test 5 : Test d'une erreur d'exécution lors du calcul de triangulation.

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
