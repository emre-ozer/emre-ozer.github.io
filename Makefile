.DEFAULT_GOAL := help
.PHONY: help build check test serve clean

PORT ?= 8000

help: ## List available commands.
	@awk -F '(:.*## )' '/^[a-z-]+:.*## / {printf "  make %-7s %s\n", $$1, $$2}' Makefile

build: ## Build and validate the site, then replace public/.
	python build.py

check: ## Build and validate a temporary copy without changing public/.
	python build.py --check

test: ## Run the automated regression tests.
	python -m unittest discover -s tests -v

serve: build ## Build and serve locally on port 8000 (override with PORT=...).
	python -m http.server $(PORT) --bind 127.0.0.1 --directory public

clean: ## Delete the generated public/ directory.
	rm -rf public
