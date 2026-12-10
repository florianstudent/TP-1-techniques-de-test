"""Tests de qualité et de conformité du code source.

Vérifie le respect des conventions de style, de structure ou de qualité
définies pour le projet.
"""

import os
import shutil
import subprocess
from pathlib import Path

import pytest


def _run_cmd(args: list[str]) -> subprocess.CompletedProcess[str]:
    """Exécuter une commande externe avec src dans PYTHONPATH.

    Retourne l'objet CompletedProcess pour vérifier le code de retour et
    diagnostiquer facilement les erreurs éventuelles.
    """
    env = {**os.environ, "PYTHONPATH": "src"}
    return subprocess.run(args, capture_output=True, text=True, env=env, check=False)


def test_all_tests_execution():
    """Test 1 : Vérification de l'exécution des tests du projet.

    Vérifie que les tests unitaires, d'API, de communication et de
    performance s'exécutent correctement sans relancer ce fichier.
    """
    result = _run_cmd(["pytest", "--ignore=tests/tests_qualite.py"])
    assert result.returncode == 0, f"{result.stdout}\n{result.stderr}"


def test_code_coverage():
    """Test 2 : Vérification de la couverture de code.

    Vérifie que la couverture obtenue avec coverage est suffisante
    (>= 85 %, norme de SonarCube) sur les modules sources du projet.
    """
    Path(".coverage").unlink(missing_ok=True)
    cov_result = _run_cmd(
        [
            "coverage",
            "run",
            "--source=src",
            "-m",
            "pytest",
            "--ignore=tests/tests_qualite.py",
        ]
    )
    assert cov_result.returncode == 0, f"{cov_result.stdout}\n{cov_result.stderr}"

    report_result = _run_cmd(["coverage", "report", "-m", "--fail-under=85"])
    assert report_result.returncode == 0, (
        f"{report_result.stdout}\n{report_result.stderr}"
    )


def test_code_quality_linting():
    """Test 3 : Vérification du linting avec Ruff.

    Vérifie que le projet respecte les règles définies avec ruff
    et qu'aucune erreur de linting n'est détectée.
    """
    result = _run_cmd(["ruff", "check", "."])
    assert result.returncode == 0, f"{result.stdout}\n{result.stderr}"


def test_code_quality_formatting():
    """Test 4 : Vérification du formatage avec Ruff.

    Vérifie que tous les fichiers sont correctement formatés selon ruff format
    sans modifier les fichiers sur le disque.
    """
    result = _run_cmd(["ruff", "format", "--check", "."])
    assert result.returncode == 0, f"{result.stdout}\n{result.stderr}"


def test_documentation_generation():
    """Test 5 : Vérification de la génération de la documentation.

    Vérifie que la documentation HTML du projet peut être générée
    correctement avec pdoc3 pour les modules principaux.
    """
    docs_dir = Path("docs")
    shutil.rmtree(docs_dir, ignore_errors=True)

    result = _run_cmd(
        [
            "pdoc3",
            "--html",
            "--force",
            "--output-dir",
            str(docs_dir),
            "app",
            "geometry",
            "serialization",
        ]
    )
    assert result.returncode == 0, f"{result.stdout}\n{result.stderr}"
    assert docs_dir.exists()


@pytest.mark.parametrize(
    "make_target",
    [
        "test",
        "unit_test",
        "perf_test",
        "format",
        "clean",
        "coverage",
        "doc",
    ],
)
def test_make_commands(make_target, monkeypatch):
    """Test 6 : Vérification des commandes make du projet.

    Vérifie que les cibles make clés (scripts de tests, lint et documentation)
    s'exécutent sans erreur sans provoquer de récursion sur tests_qualite.py.
    """
    if make_target == "doc":
        shutil.rmtree(Path("docs"), ignore_errors=True)

    current_pythonpath = os.environ.get("PYTHONPATH", "")
    expected_pythonpath = (
        f"src{os.pathsep}{current_pythonpath}" if current_pythonpath else "src"
    )
    monkeypatch.setenv("PYTHONPATH", expected_pythonpath)

    result = _run_cmd(["make", make_target])
    assert result.returncode == 0, (
        f"Échec de la cible make '{make_target}' (code {result.returncode}).\n"
        f"STDOUT:\n{result.stdout}\n"
        f"STDERR:\n{result.stderr}"
    )
