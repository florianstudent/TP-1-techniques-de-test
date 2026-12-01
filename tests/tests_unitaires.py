"""Tests unitaires des composants géométriques et de sérialisation.

Contrôle individuellement le comportement des classes et fonctions métiers
sur des cas nominaux et aux limites.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from geometry import PointSet, compute_triangulation


@pytest.mark.parametrize(
    "raw_points",
    [
        [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)],
        [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0), (1.0, 1.0)],
        [(0.0, 0.0), (2.0, 0.0), (1.0, 1.0), (0.0, 2.0)],
    ],
)
def test_triangulation_simple_point_set(raw_points):
    """Test 1 : test de triangulation avec un ensemble de points simple.

    Vérifie que la triangulation obtenue est valide pour un ensemble de points
    permettant de former un ou plusieurs triangles.
    """
    point_set = PointSet(id="test_simple", points=raw_points)
    vertices, triangles = compute_triangulation(point_set)

    assert len(vertices) == len(point_set.points)
    assert len(triangles) >= 1
    for tri in triangles:
        assert len(tri) == 3
        for index in tri:
            assert 0 <= index < len(vertices)


@pytest.mark.parametrize(
    "raw_points",
    [
        [],
        [(0.0, 0.0)],
        [(0.0, 0.0), (1.0, 1.0)],
    ],
)
def test_triangulation_insufficient_points(raw_points):
    """Test 2 : test de triangulation avec un nombre de points insuffisant.

    Vérifie que le cas d'un ensemble contenant moins de 3 points
    lève bien une exception.
    """
    point_set = PointSet(id="test_insufficient", points=raw_points)
    with pytest.raises(ValueError):
        compute_triangulation(point_set)


@pytest.mark.parametrize(
    "raw_points",
    [
        [(0.0, 0.0), (1.0, 1.0), (2.0, 2.0)],
        [(0.0, 0.0), (0.0, 0.0), (1.0, 1.0)],
        [(1.0, 1.0), (1.0, 1.0), (1.0, 1.0)],
    ],
)
def test_triangulation_degenerate_points(raw_points):
    """Test 3 : test de triangulation avec des points dégénérés.

    Vérifie le comportement face à 3 configurations de points dégénérés
    (comme des points alignés et/ou dupliqués).
    """
    point_set = PointSet(id="test_degenerate", points=raw_points)
    with pytest.raises(ValueError):
        compute_triangulation(point_set)


@pytest.mark.parametrize(
    "raw_points",
    [
        [(0.0, 0.0), (2.0, 0.0), (1.0, 2.0), (1.0, 1.0)],
        [(0.0, 0.0), (3.0, 0.0), (0.0, 3.0), (3.0, 3.0)],
        [(0.0, 0.0), (1.0, 0.0), (0.5, 1.0)],
    ],
)
def test_triangulation_consistency(raw_points):
    """Test 4 : test de cohérence de la triangulation obtenue.

    Vérifie la cohérence des indices et la validité des Triangles
    pour 3 jeux de données.
    """
    point_set = PointSet(id="test_consistency", points=raw_points)
    vertices, triangles = compute_triangulation(point_set)

    assert vertices == point_set.points
    for tri in triangles:
        i1, i2, i3 = tri
        assert i1 != i2 and i2 != i3 and i1 != i3
        for index in tri:
            assert 0 <= index < len(point_set.points)
