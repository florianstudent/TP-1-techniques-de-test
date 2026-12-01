"""Structures géométriques et calcul de triangulation de Delaunay.

Définit les modèles de points et d'ensembles de points ainsi que les fonctions
de triangulation basées sur NumPy et SciPy.
"""

from dataclasses import dataclass

import numpy as np
from scipy.spatial import Delaunay


@dataclass
class Point:
    """Représente un point 2D avec ses coordonnées x et y."""

    x: float
    y: float


@dataclass
class PointSet:
    """Représente un ensemble de points identifié par un ID."""

    id: str
    points: list[Point]


@dataclass
class Triangle:
    """Représente un triangle défini par les indices de ses sommets."""

    v1: int
    v2: int
    v3: int


def compute_triangulation(point_set: PointSet):
    """Calculer la triangulation de Delaunay pour un PointSet donné.

    Retourne un tuple (points_list, triangles).
    """
    # 1 - Extraction de la liste de points (PointSet)
    points = point_set.points

    # 2 - Vérification du nombre de points
    if not points or len(points) < 3:
        raise ValueError("Nombre de points insuffisant (minimum 3 requis).")

    # 3 - Extraction et conversion des coordonnées
    coords = []
    for p in points:
        if hasattr(p, "x") and hasattr(p, "y"):
            coords.append([float(p.x), float(p.y)])
        elif isinstance(p, (tuple, list)) and len(p) >= 2:
            coords.append([float(p[0]), float(p[1])])
        else:
            raise ValueError(f"Format de point invalide : {p}")

    coords_np = np.array(coords)

    # 4 - Vérification des doublons
    if len(np.unique(coords_np, axis=0)) < len(coords_np):
        raise ValueError("Des points dupliqués sont présents.")

    # 5 - Calcul de Delaunay via SciPy
    try:
        tri = Delaunay(coords_np)
    except Exception as e:
        raise ValueError(f"Points dégénérés ou alignés : {e}") from e

    # 6 - Formatage des triangles
    triangles = [list(simplex) for simplex in tri.simplices]

    # Retourne la liste de points (et non l'objet PointSet)
    return points, triangles
