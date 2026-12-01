"""Fixtures Pytest partagées pour les tests du projet.

Fournit les objets, jeux de données et clients de test réutilisables à
travers les différentes suites de tests.
"""

import sys
from pathlib import Path

import pytest

# Ajout du dossier src au chemin d'importation
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

# Importe ton application Flask (adapte le nom du module si nécessaire,
# ex: de app import app)
from app import app


@pytest.fixture
def client():
    """Fournit un client de test pour simuler des requêtes HTTP sur l'API."""
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client
