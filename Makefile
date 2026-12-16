UV      := uv
PYTHON  := $(UV) run python
CONFIG  ?= config.json

MYPY_FLAGS := --warn-return-any --warn-unused-ignores \
	--ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

.DEFAULT_GOAL := help

PACKAGE := dist/pac-man-linux

.PHONY: help install run debug clean fclean re lint lint-strict test hooks \
	build

help:
	@echo "make install      Create .venv and install dependencies (uv)"
	@echo "make run          Run the game with $(CONFIG)"
	@echo "make debug        Run the game under pdb"
	@echo "make lint         flake8 + mypy (required flags)"
	@echo "make lint-strict  flake8 + mypy --strict"
	@echo "make test         Run the test suite"
	@echo "make build        Build the executable and $(PACKAGE).zip"
	@echo "make clean        Remove caches"
	@echo "make fclean       clean + remove .venv"

install: hooks
	@command -v $(UV) >/dev/null 2>&1 || { \
		echo "uv is not installed: https://docs.astral.sh/uv/"; exit 1; }
	$(UV) sync

run:
	$(PYTHON) pac-man.py $(CONFIG)

debug:
	$(PYTHON) -m pdb pac-man.py $(CONFIG)

lint:
	$(UV) run flake8 .
	$(UV) run mypy . $(MYPY_FLAGS)

lint-strict:
	$(UV) run flake8 .
	$(UV) run mypy . --strict

test:
	$(UV) run pytest

# One executable for Linux, the system of the school, rebuilt from scratch.
# The zip holds the executable, the default config, the in-package
# instructions and the itch.io manifest, all at its top level, where the
# itch app looks.
PACKAGE_FILES := pac-man config.json README.txt .itch.toml

build:
	rm -rf build dist
	$(UV) run pyinstaller --clean --noconfirm pac-man.spec
	mkdir -p $(PACKAGE)
	cp dist/pac-man config.json packaging/README.txt packaging/.itch.toml \
		$(PACKAGE)/
	cd $(PACKAGE) && $(PYTHON) -m zipfile -c ../pac-man-linux.zip \
		$(PACKAGE_FILES)

# Versioned git hooks (.githooks/). Skipped outside a git checkout.
hooks:
	@if [ -d .git ]; then git config core.hooksPath .githooks; fi

clean:
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	rm -rf .mypy_cache .pytest_cache build dist *.egg-info

fclean: clean
	rm -rf .venv

re: fclean install
