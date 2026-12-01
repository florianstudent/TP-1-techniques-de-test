.PHONY: install test test-file lint format coverage doc clean

install:
	pip install -r requirements.txt
	pip install -r dev_requirements.txt

test:
    # Doit exclure le fichier de tests de qualité, sinon cela crée une boucle infinie
	pytest -v --ignore=tests/tests_qualite.py

test-script-tests_unitaires:
	pytest -v tests/tests_unitaires.py

test-script-tests_conversion_binaire:
	pytest -v tests/tests_conversion_binaire.py

test-script-tests_communication_triangulator_point_set_manager:
	pytest -v tests/tests_communication_triangulator_point_set_manager.py

test-script-tests_api_triangulator:
	pytest -v tests/tests_api_triangulator.py

test-script-tests_performance:
	pytest -v tests/tests_performance.py

test-script-tests_qualite:
	pytest -v tests/tests_qualite.py

lint:
	ruff check .

format:
	ruff format .

coverage:
    # Doit exclure le fichier de tests de qualité, sinon cela crée une boucle infinie
	coverage run -m pytest --ignore=tests/tests_qualite.py
	coverage report -m

doc:
	PYTHONPATH=src pdoc3 --html --output-dir docs app geometry serialization

clean:
	rm -rf .pytest_cache .ruff_cache htmlcov .coverage
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
