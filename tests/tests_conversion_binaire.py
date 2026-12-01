"""Tests de conversion binaire pour les PointSet et les triangles.

Vérifie l'aller-retour de sérialisation et désérialisation ainsi que la
validation des formats binaires entrants.
"""

import struct
import sys
from pathlib import Path

import pytest

# afin de pouvoir importer les scripts contenu dans le dossier src
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from geometry import Point, PointSet
from serialization import (
    deserialize_point_set,
    deserialize_triangles,
    serialize_point_set,
    serialize_triangles,
)


@pytest.mark.parametrize(
    "raw_points",
    [
        [(0.0, 0.0)],
        [(1.0, 2.0), (3.0, 4.0), (5.0, 6.0)],
        [(0.5, 1.5), (-2.0, 3.0), (4.1, -5.2), (0.0, 0.0), (10.0, 10.0)],
    ],
)
def test_point_set_serialization_deserialization(raw_points):
    """Test 1 : Test de la sérialisation et désérialisation des PointSet.

    Vérifie le nombre de points, les coordonnées et le respect du format binaire
    défini par l'API.
    """
    point_set = PointSet(id="test_set", points=[Point(p[0], p[1]) for p in raw_points])
    binary_data = serialize_point_set(point_set)
    recovered_point_set, count = deserialize_point_set(binary_data)

    assert count == len(raw_points)
    assert len(recovered_point_set.points) == len(raw_points)
    for i, p in enumerate(recovered_point_set.points):
        assert p.x == raw_points[i][0]
        assert p.y == raw_points[i][1]


@pytest.mark.parametrize(
    "invalid_data",
    [
        b"\x00\x00\x00",
        b"\x02\x00\x00\x00\x00\x00\x00\x00",
        b"invalid_binary_stream_payload",
    ],
)
def test_invalid_point_set_binary_data(invalid_data):
    """Test 2 : Test de données binaires invalides ou incohérentes.

    Vérifie que des données ne respectant pas le format attendu ne soient
    pas interprétées comme un PointSet valide.
    """
    with pytest.raises((ValueError, struct.error)):
        deserialize_point_set(invalid_data)


@pytest.mark.parametrize(
    "vertices_raw, triangles",
    [
        ([(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)], [(0, 1, 2)]),
        ([(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)], [(0, 1, 2), (0, 2, 3)]),
        ([(0.0, 0.0), (2.0, 0.0), (1.0, 2.0)], []),
    ],
)
def test_triangles_serialization_deserialization(vertices_raw, triangles):
    """Test 3 : Test de la sérialisation et désérialisation des Triangles.

    Vérifie le nombre de sommets, le nombre de Triangles
    et les trois indices de chaque Triangle.
    """
    point_set = PointSet(
        id="test_tri", points=[Point(p[0], p[1]) for p in vertices_raw]
    )
    binary_data = serialize_triangles(point_set, triangles)
    rec_point_set, rec_triangles, v_count, t_count = deserialize_triangles(binary_data)

    assert v_count == len(vertices_raw)
    assert t_count == len(triangles)
    assert rec_triangles == triangles


@pytest.mark.parametrize(
    "data_structure, is_triangles",
    [
        ([(0.0, 0.0), (1.0, 1.0)], False),
        ([(2.0, 3.0), (4.0, 5.0), (6.0, 7.0)], False),
        (([(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)], [(0, 1, 2)]), True),
    ],
)
def test_binary_round_trip_conversion(data_structure, is_triangles):
    """Test 4 : Test d'une conversion aller-retour.

    Vérifie qu'une sérialisation suivie d'une désérialisation (un aller-retour)
    conserve intégralement les données initiales.
    """
    if not is_triangles:
        point_set = PointSet(
            id="test_rt", points=[Point(p[0], p[1]) for p in data_structure]
        )
        binary = serialize_point_set(point_set)
        recovered_point_set, _ = deserialize_point_set(binary)
        rec_coords = [(p.x, p.y) for p in recovered_point_set.points]
        assert rec_coords == data_structure
    else:
        vertices_raw, triangles = data_structure
        point_set = PointSet(
            id="test_rt_tri", points=[Point(p[0], p[1]) for p in vertices_raw]
        )
        binary = serialize_triangles(point_set, triangles)
        rec_point_set, rec_t, _, _ = deserialize_triangles(binary)
        rec_v = [(p.x, p.y) for p in rec_point_set.points]
        assert rec_v == vertices_raw
        assert rec_t == triangles


@pytest.mark.parametrize(
    "vertices_raw, triangles",
    [
        ([], []),
        ([(0.0, 0.0), (1.0, 1.0), (2.0, 2.0)], []),
        ([], [(0, 1, 2)]),
    ],
)
def test_binary_edge_cases(vertices_raw, triangles):
    """Test 5 : Test de cas limites.

    Vérifie le comportement avec des données ne contenant
    aucun sommet et/ou aucun triangle.
    """
    point_set = PointSet(
        id="test_edge", points=[Point(p[0], p[1]) for p in vertices_raw]
    )
    binary_data = serialize_triangles(point_set, triangles)
    rec_point_set, rec_triangles, v_count, t_count = deserialize_triangles(binary_data)

    assert v_count == len(vertices_raw)
    assert t_count == len(triangles)
    assert len(rec_point_set.points) == len(vertices_raw)
    assert len(rec_triangles) == len(triangles)


@pytest.mark.parametrize(
    "invalid_triangles",
    [
        [(0, 1)],
        [(0, 1, 2, 3)],
    ],
)
def test_serialize_triangles_invalid_tuple_length(invalid_triangles):
    """Test 6 : Test de sérialisation avec des triangles mal formés.

    Vérifie qu'un triangle ne comportant pas exactement 3 indices lève bien
    une exception ValueError pour différentes longueurs invalides.
    """
    point_set = PointSet(
        id="test_bad_tri",
        points=[Point(0.0, 0.0), Point(1.0, 0.0), Point(0.0, 1.0), Point(1.0, 1.0)],
    )
    with pytest.raises(ValueError, match="exactement 3 indices"):
        serialize_triangles(point_set, invalid_triangles)


@pytest.mark.parametrize(
    "truncated_data",
    [
        b"\x00\x00\x00",
        struct.pack("I", 2) + struct.pack("dd", 0.0, 0.0),
        struct.pack("I", 0) + b"\x00\x00",
        struct.pack("I", 0) + struct.pack("I", 1) + b"\x00" * 8,
    ],
)
def test_deserialize_triangles_truncated_streams(truncated_data):
    """Test 7 : Test de désérialisation avec des flux binaires tronqués.

    Vérifie que des données binaires incomplètes à différents niveaux
    (en-tête, sommets, compteur ou triangles) lèvent bien struct.error.
    """
    with pytest.raises(struct.error):
        deserialize_triangles(truncated_data)
