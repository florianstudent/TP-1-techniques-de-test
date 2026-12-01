"""API REST Flask pour la gestion des PointSet et le calcul de triangulation.

Expose les routes HTTP permettant d'enregistrer, consulter et trianguler des
ensembles de points stockés en mémoire dans `point_sets_db`.
"""

from flask import Flask, abort, jsonify, request

from geometry import Point, PointSet, compute_triangulation

app = Flask(__name__)

# Stockage en mémoire des jeux de points (dictionnaire ID -> PointSet)
point_sets_db = {}


@app.route("/pointsets", methods=["POST"])
def create_point_set():
    """Crée ou met à jour un ensemble de points à partir d'un corps JSON."""
    data = request.get_json()
    if not data or "id" not in data or "points" not in data:
        abort(400, description="Données invalides : 'id' et 'points' requis.")

    ps_id = data["id"]
    try:
        points = [Point(x=p["x"], y=p["y"]) for p in data["points"]]
    except (KeyError, TypeError):
        abort(
            400,
            description=(
                "Format des points invalide",
                "(chaque point doit avoir 'x' et 'y').",
            ),
        )

    point_sets_db[ps_id] = PointSet(id=ps_id, points=points)
    return jsonify({"message": f"PointSet '{ps_id}' enregistré avec succès."}), 201


@app.route("/pointsets/<ps_id>", methods=["GET"])
def get_point_set(ps_id: str):
    """Récupère un ensemble de points par son identifiant."""
    if ps_id not in point_sets_db:
        abort(404, description=f"PointSet '{ps_id}' non trouvé.")

    ps = point_sets_db[ps_id]
    return jsonify({"id": ps.id, "points": [{"x": p.x, "y": p.y} for p in ps.points]})


@app.route("/pointsets/<ps_id>/triangulate", methods=["GET"])
def triangulate_point_set(ps_id: str):
    """Calcule et retourne la triangulation pour un ensemble de points donné."""
    if ps_id not in point_sets_db:
        abort(404, description=f"PointSet '{ps_id}' non trouvé.")

    ps = point_sets_db[ps_id]
    try:
        result = compute_triangulation(ps)
        triangles = (
            result[1] if isinstance(result, tuple) and len(result) == 2 else result
        )
        formatted_triangles = [
            {
                "v1": int(t.v1),
                "v2": int(t.v2),
                "v3": int(t.v3),
            }
            if hasattr(t, "v1")
            else {
                "v1": int(t[0]),
                "v2": int(t[1]),
                "v3": int(t[2]),
            }
            for t in triangles
        ]
    except Exception as e:
        abort(500, description=f"Erreur lors du calcul de la triangulation : {str(e)}")

    return jsonify(
        {
            "id": ps.id,
            "triangles": formatted_triangles,
        }
    )


@app.errorhandler(400)
def bad_request(error):
    """Gère les erreurs 400 (Bad Request)."""
    return jsonify({"error": str(error.description)}), 400


@app.errorhandler(404)
def not_found(error):
    """Gère les erreurs 404 (Not Found)."""
    return jsonify({"error": str(error.description)}), 404


@app.errorhandler(500)
def internal_error(error):
    """Gère les erreurs 500 (Internal Server Error)."""
    return jsonify({"error": str(error.description)}), 500


if __name__ == "__main__":
    app.run(debug=True)
