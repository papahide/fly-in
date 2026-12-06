PYTHON = python3
UV = uv
EXEC = __main__.py
RM = rm -rf
FLAKE = flake8 .
MYPY_OPT = --warn-return-any \
			--warn-unused-ignores \
			--ignore-missing-imports \
			--disallow-untyped-defs \
			--check-untyped-defs

.PHONY: install run debug clean fclean oclean lint lint-strict

install:
	$(UV) sync

run:
	$(UV) run $(PYTHON) $(EXEC)

debug:
	$(UV) run $(PYTHON) -m pdb $(EXEC)

clean:
	$(RM) .mypy_cache/
	$(RM) .pytest_cache/
	find . -name .venv -prune -o -name __pycache__ -type d -exec rm -rf {} +

fclean: clean
	$(RM) .venv/

oclean:
	$(RM) output/

lint:
	$(UV) run $(PYTHON) -m mypy . $(MYPY_OPT)
	$(UV) run $(PYTHON) -m $(FLAKE)

lint-strict:
	$(UV) run $(PYTHON) -m mypy . --strict
	$(UV) run $(PYTHON) -m $(FLAKE)
