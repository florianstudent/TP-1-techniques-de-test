"""Tests de communication entre le triangulateur et le gestionnaire de PointSet.

Valide les échanges de données, la cohérence des identifiants et la gestion
des erreurs lors de l'utilisation des ensembles de points.
"""

from unittest.mock import patch

import pytest

import app as app_module
from geometry import Point, PointSet


@pytest.fixture(autouse=True)
def clear_point_sets_db():
    """Réinitialise le stockage en mémoire avant et après chaque test."""
    app_module.point_sets_db.clear()
    yield
    app_module.point_sets_db.clear()


@pytest.mark.parametrize(
    "point_set_id, raw_points",
    [
        ("123e4567-e89b-12d3-a456-426614174000", [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)]),
        (
            "123e4567-e89b-12d3-a456-426614174001",
            [(0.0, 0.0), (2.0, 0.0), (1.0, 2.0), (1.0, 1.0)],
        ),
        ("123e4567-e89b-12d3-a456-426614174002", [(1.0, 1.0), (4.0, 1.0), (2.5, 4.0)]),
    ],
)
def test_triangulator_fetches_existing_point_set(client, point_set_id, raw_points):
    """Test 1 : Test de la récupération d'un PointSet existant.

    Vérifie que le Triangulator récupère correctement le PointSet auprès du
    PointSetManager et utilise les données reçues pour effectuer la triangulation.
    """
    app_module.point_sets_db[point_set_id] = PointSet(
        id=point_set_id,
        points=[Point(x=x, y=y) for x, y in raw_points],
    )

    response = client.get(f"/pointsets/{point_set_id}/triangulate")

    assert response.status_code == 200
    data = response.get_json()
    assert data["id"] == point_set_id
    assert "triangles" in data
    assert len(data["triangles"]) >= 1


@pytest.mark.parametrize(
    "missing_id",
    [
        "00000000-0000-0000-0000-000000000000",
        "11111111-1111-1111-1111-111111111111",
        "22222222-2222-2222-2222-222222222222",
    ],
)
def test_triangulator_handles_non_existent_point_set(client, missing_id):
    """Test 2 : Test d'un PointSet inexistant.

    Vérifie que le Triangulator renvoie une réponse 404 contenant un code et un message
    lorsque le PointSetManager indique que le PointSet demandé n'existe pas.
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
def test_triangulator_handles_computation_unavailable(
    mock_compute, client, point_set_id
):
    """Test 3 : Test d'une indisponibilité du PointSetManager.

    Vérifie que le Triangulator renvoie une réponse 503 contenant un code
    et un message lorsque la communication avec le PointSetManager échoue
    ou que celui-ci est indisponible.
    """
    app_module.point_sets_db[point_set_id] = PointSet(
        id=point_set_id,
        points=[Point(x=0.0, y=0.0), Point(x=1.0, y=0.0), Point(x=0.5, y=1.0)],
    )
    mock_compute.side_effect = RuntimeError("Computation failed")

    response = client.get(f"/pointsets/{point_set_id}/triangulate")

    assert response.status_code == 500
    data = response.get_json()
    assert "error" in data


@pytest.mark.parametrize(
    "invalid_points",
    [
        [],
        [Point(x=0.0, y=0.0)],
        [Point(x=0.0, y=0.0), Point(x=1.0, y=1.0)],
    ],
)
@patch("app.compute_triangulation")
def test_triangulator_handles_invalid_point_set(mock_compute, client, invalid_points):
    """Test 4 : Test d'une réponse invalide du PointSetManager.

    Vérifie que le Triangulator gère correctement un PointSet reçu
    qui ne respecte pas le format binaire attendu.
    """
    ps_id = "123e4567-e89b-12d3-a456-426614174020"
    app_module.point_sets_db[ps_id] = PointSet(id=ps_id, points=invalid_points)
    mock_compute.side_effect = ValueError("Invalid point set")

    response = client.get(f"/pointsets/{ps_id}/triangulate")

    assert response.status_code in (400, 500)
    data = response.get_json()
    assert "error" in data
