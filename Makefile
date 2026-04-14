run:
	@python3 pathfinding.py map.txt

debug:
	@python3 -m pdb pathfinding.py map.txt

install:
	-@pip install flake8
	-@pip install mypy

lint:
	-@flake8 *.py
	-@python3 -m mypy *.py --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

clean:
	-@rm -rf .mypy_cache
	-@rm -rf __pycache__