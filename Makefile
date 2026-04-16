WARNINGS = --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

run:
	@python3 pathfinding.py map.txt

debug:
	@python3 -m pdb pathfinding.py map.txt

install:
	-@pip install -r requirements.txt
	-poetry install

lint:
	-@flake8 .
	-@python3 -m mypy . ${WARNINGS}

clean:
	-@rm -rf .mypy_cache
	-@rm -rf __pycache__