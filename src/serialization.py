"""Sérialisation et désérialisation binaire des ensembles de points et triangles.

Gère la conversion binaire des structures `PointSet` et des maillages de
triangles pour l'échange et le stockage des données.
"""

import struct

from geometry import Point, PointSet, Triangle


def serialize_point_set(point_set: PointSet):
    """Sérialise un objet PointSet en binaire."""
    points = point_set.points

    count = len(points)
    # 4 octets pour le nombre de points (unsigned int 'I'), puis 16 octets par
    # point (deux doubles 'dd')
    buffer = struct.pack("I", count)
    for p in points:
        if hasattr(p, "x") and hasattr(p, "y"):
            x, y = float(p.x), float(p.y)
        elif isinstance(p, (tuple, list)) and len(p) >= 2:
            x, y = float(p[0]), float(p[1])
        else:
            raise ValueError(f"Point invalide : {p}")
        buffer += struct.pack("dd", x, y)
    return buffer


def deserialize_point_set(binary_data):
    """Désérialise des données binaires en un objet PointSet et un compteur.

    Retourne un tuple (PointSet, count).
    Lève struct.error si les données sont invalides ou incomplètes.
    """
    if not isinstance(binary_data, bytes) or len(binary_data) < 4:
        raise struct.error("Données binaires trop courtes pour lire l'en-tête.")

    count = struct.unpack("I", binary_data[:4])[0]
    expected_size = 4 + count * 16

    if len(binary_data) < expected_size:
        raise struct.error(
            "Données binaires incomplètes par rapport au nombre de points annoncé."
        )

    points = []
    offset = 4
    for _ in range(count):
        x, y = struct.unpack_from("dd", binary_data, offset)
        points.append(Point(x, y))
        offset += 16

    # On retourne un objet PointSet conforme aux assertions des tests
    point_set_obj = PointSet(id="deserialized_set", points=points)
    return point_set_obj, count


def serialize_triangles(point_set: PointSet, triangles: Triangle):
    """Sérialise un ensemble de sommets et une liste de triangles en binaire."""
    verts = point_set.points

    v_count = len(verts)
    t_count = len(triangles)

    # 1 - Sérialisation des sommets
    buffer = struct.pack("I", v_count)
    for v in verts:
        if hasattr(v, "x") and hasattr(v, "y"):
            x, y = float(v.x), float(v.y)
        elif isinstance(v, (tuple, list)) and len(v) >= 2:
            x, y = float(v[0]), float(v[1])
        else:
            raise ValueError(f"Sommet invalide : {v}")
        buffer += struct.pack("dd", x, y)

    # 2 - Sérialisation des triangles
    buffer += struct.pack("I", t_count)
    for t in triangles:
        if len(t) != 3:
            raise ValueError("Un triangle doit comporter exactement 3 indices.")
        buffer += struct.pack("III", int(t[0]), int(t[1]), int(t[2]))

    return buffer


def deserialize_triangles(binary_data):
    """Désérialise des données binaires en (PointSet, triangles, v_count, t_count).

    Lève struct.error si les données sont incomplètes.
    """
    if not isinstance(binary_data, bytes) or len(binary_data) < 4:
        raise struct.error("Données binaires trop courtes.")

    offset = 0
    v_count = struct.unpack_from("I", binary_data, offset)[0]
    offset += 4

    vertices = []
    for _ in range(v_count):
        if offset + 16 > len(binary_data):
            raise struct.error("Données binaires incomplètes pour les sommets.")
        x, y = struct.unpack_from("dd", binary_data, offset)
        vertices.append(Point(x, y))
        offset += 16

    if offset + 4 > len(binary_data):
        raise struct.error("Données binaires incomplètes pour le nombre de triangles.")
    t_count = struct.unpack_from("I", binary_data, offset)[0]
    offset += 4

    triangles = []
    for _ in range(t_count):
        if offset + 12 > len(binary_data):
            raise struct.error("Données binaires incomplètes pour les triangles.")
        i1, i2, i3 = struct.unpack_from("III", binary_data, offset)
        triangles.append((i1, i2, i3))
        offset += 12

    point_set_obj = PointSet(id="deserialized_tri_set", points=vertices)
    return point_set_obj, triangles, v_count, t_count
