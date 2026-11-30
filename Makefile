install:
	command -v uv > /dev/null 2>&1 || python3 -m pipx install uv
	uv sync

run:
	uv run python3 a_maze_ing.py config.txt

debug:
	uv run python3 -m pdb a_maze_ing.py config.txt

lint:
	uv run flake8 .
	uv run mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs \
	--check-untyped-defs

lint-strict:
	uv run flake8 .
	uv run mypy . --strict

clean:
	find . -path ./.venv -prune -o -type d \
		\( -name __pycache__ -o -name .mypy_cache \
		-o -name .pytest_cache -o -name .ruff_cache \
		-o -name '*.egg-info' \) -exec rm -rf {} +
	rm -rf build dist

build:
	uv build mazegen_pkg --out-dir .

fix:
	uvx ruff format --line-length 79 mazegen_pkg
	uvx ruff check --fix --select E,W,F mazegen_pkg

check:
	python3 maze_analyzer.py output_maze.txt

.PHONY: install run clean lint lint-strict fix debug check
.SILENT: install run clean lint lint-strict fix debug check
