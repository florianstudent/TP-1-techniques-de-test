"""Tests de performance pour la triangulation et la conversion binaire.

Mesure les temps d'exécution et les moyennes répétées selon différentes
tailles d'ensembles de points et de maillages.
"""

import math
import sys
from pathlib import Path
from time import perf_counter

import pytest

# afin de pouvoir importer les scripts contenu dans le dossier src
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from geometry import Point, PointSet, compute_triangulation
from serialization import (
    deserialize_point_set,
    deserialize_triangles,
    serialize_point_set,
    serialize_triangles,
)


def build_point_set(size: int) -> PointSet:
    """Construit un PointSet de taille donnée sur un cercle.

    Génère des points distincts et non colinéaires pour permettre une
    triangulation valide quelle que soit la taille demandée.
    """
    points = [
        Point(
            x=math.cos(2.0 * math.pi * i / max(size, 1)),
            y=math.sin(2.0 * math.pi * i / max(size, 1)),
        )
        for i in range(size)
    ]
    return PointSet(id=f"perf-ps-{size}", points=points)


def build_triangles_data(
    v_count: int, t_count: int
) -> tuple[PointSet, list[list[int]]]:
    """Construit un PointSet de sommets et une liste d'indices de triangles.

    Produit des données structurées de dimensions contrôlées pour mesurer
    la sérialisation et la désérialisation des triangles.
    """
    safe_v_count = max(v_count, 3)
    points = [
        Point(
            x=float(i % safe_v_count),
            y=float((i * 7) % safe_v_count),
        )
        for i in range(safe_v_count)
    ]
    point_set = PointSet(id=f"perf-tri-{safe_v_count}-{t_count}", points=points)
    triangles = [
        [
            i % safe_v_count,
            (i + 1) % safe_v_count,
            (i + 2) % safe_v_count,
        ]
        for i in range(t_count)
    ]
    return point_set, triangles


@pytest.mark.performance
@pytest.mark.parametrize(
    # utilisation du terme "budget", car il s'agit d'un terme utilisé en génie logiciel
    # pour les tests de performance
    "size, budget",
    [
        (10, 0.01),
        (100, 0.05),
        (1000, 0.2),
    ],
)
def test_triangulation_execution_time(size, budget):
    """Test 1 : Mesure du temps d'exécution de la triangulation.

    Vérifie le temps nécessaire pour trianguler des ensembles de points
    de tailles différentes.
    """
    point_set = build_point_set(size)
    start = perf_counter()
    compute_triangulation(point_set)
    elapsed = perf_counter() - start
    assert elapsed < budget


@pytest.mark.performance
@pytest.mark.parametrize(
    "size, budget",
    [
        (10, 0.005),
        (100, 0.02),
        (1000, 0.1),
    ],
)
def test_point_set_conversion_time(size, budget):
    """Test 2 : Mesure du temps de conversion des PointSet.

    Vérifie le temps nécessaire pour sérialiser et désérialiser des
    PointSet de tailles différentes.
    """
    point_set = build_point_set(size)
    start = perf_counter()
    binary = serialize_point_set(point_set)
    deserialize_point_set(binary)
    elapsed = perf_counter() - start
    assert elapsed < budget


@pytest.mark.performance
@pytest.mark.parametrize(
    "v_count, t_count, budget",
    [
        (10, 10, 0.005),
        (100, 150, 0.03),
        (1000, 1800, 0.15),
    ],
)
def test_triangles_conversion_time(v_count, t_count, budget):
    """Test 3 : Mesure du temps de conversion des Triangles.

    Vérifie le temps nécessaire pour sérialiser et désérialiser des Triangles
    contenant un nombre différent de sommets et de triangles.
    """
    point_set, triangles = build_triangles_data(v_count, t_count)
    start = perf_counter()
    binary = serialize_triangles(point_set, triangles)
    deserialize_triangles(binary)
    elapsed = perf_counter() - start
    assert elapsed < budget


@pytest.mark.performance
@pytest.mark.parametrize(
    "category, operation_type, size, budget",
    [
        ("faible", "triangulation", 10, 0.01),
        ("moyen", "triangulation", 100, 0.05),
        ("important", "point_set_conversion", 500, 0.05),
        ("très important", "triangles_conversion", 1000, 0.15),
    ],
)
def test_repeated_performance_measurements(category, operation_type, size, budget):
    """Test 4 : Répétition des mesures.

    Répéter les tests plusieurs fois pour chaque catégorie de volume de données
    (faible, moyen, important, très important),
    afin d'obtenir des mesures de performance représentatives.
    """
    iterations = 5
    durations = []

    for _ in range(iterations):
        if operation_type == "triangulation":
            point_set = build_point_set(size)
            start = perf_counter()
            compute_triangulation(point_set)
            durations.append(perf_counter() - start)
        elif operation_type == "point_set_conversion":
            point_set = build_point_set(size)
            start = perf_counter()
            binary = serialize_point_set(point_set)
            deserialize_point_set(binary)
            durations.append(perf_counter() - start)
        elif operation_type == "triangles_conversion":
            point_set, triangles = build_triangles_data(size, size)
            start = perf_counter()
            binary = serialize_triangles(point_set, triangles)
            deserialize_triangles(binary)
            durations.append(perf_counter() - start)

    average_duration = sum(durations) / iterations
    assert category in {"faible", "moyen", "important", "très important"}
    assert average_duration < budget
