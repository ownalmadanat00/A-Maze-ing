
PYTHON = python3
CONFIG = config.txt

.PHONY: install run debug clean lint lint-strict package

install:
	$(PYTHON) -m pip install --upgrade build flake8 mypy types-setuptools

run:
	$(PYTHON) a_maze_ing.py $(CONFIG)

debug:
	$(PYTHON) -m pdb a_maze_ing.py $(CONFIG)

clean:
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	rm -rf .mypy_cache .pytest_cache build dist *.egg-info
	rm -f maze.txt

lint:
	flake8 .
	mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	flake8 .
	mypy . --strict

package:
	$(PYTHON) -m build
	cp dist/mazegen-*.tar.gz mazegen.tar.gz
