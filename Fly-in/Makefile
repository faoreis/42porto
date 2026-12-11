PYTHON		?= python3
VENV		:= venv
BIN			:= $(VENV)/bin
PYTHON_VENV	:= $(BIN)/python3
PIP         := $(BIN)/pip3

SRC_DIR		:= src
MAIN		:= main.py
MAP		    ?=
ARGS		?=

MYPY_FLAGS	:= --warn-return-any --warn-unused-ignores \
			   --ignore-missing-imports --disallow-untyped-defs \
			   --check-untyped-defs

.PHONY: all venv install run debug clean lint lint-strict help

all: install run

# Create a virtual environment if it doesn't exist
venv:
	@if [ ! -d "$(VENV)" ]; then \
		echo "Creating venv..."; \
		$(PYTHON) -m venv $(VENV); \
	else \
		echo "Venv already exists"; \
	fi
	@echo "To activate, Run the command: source $(BIN)/activate"

# Install project dependencies
install: venv
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt

# Execute the main script
run:
	cd $(SRC_DIR) && ../$(PYTHON_VENV) $(MAIN) $(MAP) $(ARGS)

# Run the main script in debug mode (pdb)
debug:
	cd $(SRC_DIR) && ../$(PYTHON_VENV) -m pdb $(MAIN) $(MAP) $(ARGS)

# Remove temporary files and caches
clean:
	find . -type d -name "__pycache__" -not -path "./$(VENV)/*" \
		-exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -not -path "./$(VENV)/*" \
		-exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache

# Mandatory lint: flake8 + mypy with required flags
lint:
	$(BIN)/flake8 .
	$(BIN)/mypy . $(MYPY_FLAGS)

# Optional stricter lint
lint-strict:
	$(BIN)/flake8 .
	$(BIN)/mypy . --strict

help:
	@echo "install      create venv and install dependencies"
	@echo "run          run the program (MAP=path, ARGS=--visual)"
	@echo "debug        run under pdb"
	@echo "clean        remove caches"
	@echo "lint         flake8 + mypy (required flags)"
	@echo "lint-strict  flake8 + mypy --strict"
	@echo "test         run the unit tests"