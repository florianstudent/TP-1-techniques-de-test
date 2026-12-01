.PHONY: install test test-file lint format coverage doc clean

install:
	pip install -r requirements.txt
	pip install -r dev_requirements.txt

test:
	pytest -v

test-script1:
	pytest -v tests/tests_unitaires.py

test-script2:
	pytest -v tests/tests_qualite.py

test-script3:
	pytest -v tests/tests_performance.py

test-script4:
	pytest -v tests/tests_conversion_binaire.py

test-script5:
	pytest -v tests/tests_communication_triangulator_point_set_manager.py

test-script6:
	pytest -v tests/tests_api_triangulator.py

lint:
	ruff check .

format:
	ruff format .

coverage:
	coverage run -m pytest
	coverage report -m

doc:
	PYTHONPATH=src pdoc3 --html --output-dir docs app geometry serialization

clean:
	rm -rf .pytest_cache .ruff_cache htmlcov .coverage
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
