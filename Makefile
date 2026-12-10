.PHONY: install test unit_test perf_test lint format coverage doc clean \
	test-script-tests_unitaires test-script-tests_conversion_binaire \
	test-script-tests_communication_triangulator_point_set_manager \
	test-script-tests_api_triangulator test-script-tests_performance \
	test-script-tests_qualite

install:
	pip install -r requirements.txt
	pip install -r dev_requirements.txt

# Lance tous les tests, y compris les tests de performance. On exclut
# tests_qualite.py pour éviter une boucle infinie (il appelle `make test`),
# et on neutralise addopts pour ne pas exclure les tests de performance.
test:
	pytest -v --ignore=tests/tests_qualite.py --override-ini=addopts=

# Exclut tests_qualite.py pour éviter une boucle infinie (il appelle make test)
# et les tests de performance, qui disposent de leur propre cible perf_test.
unit_test:
	pytest -v --ignore=tests/tests_qualite.py -m "not performance"

perf_test:
	pytest -v tests/tests_performance.py -m performance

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

# Exclut tests_qualite.py (récursion) et les tests de performance (trop lents).
coverage:
	coverage run -m pytest --ignore=tests/tests_qualite.py -m "not performance"
	coverage report -m

doc:
	PYTHONPATH=src pdoc3 --html --force --output-dir docs app geometry serialization

clean:
	rm -rf .pytest_cache .ruff_cache htmlcov .coverage docs
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
