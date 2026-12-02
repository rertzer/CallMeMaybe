INSTALL_DIR_UV = /$(HOME)/goinfre/uv/

export UV_CACHE_DIR=$(INSTALL_DIR_UV)cache
export UV_TOOL_DIR=$(INSTALL_DIR_UV)tools
export UV_TOOL_BIN_DIR=$(INSTALL_DIR_UV)bin

install:
	uv sync	 
	@echo "Call Me Maybe Installed" 

run:
	@uv run python -m src $(ARGS)

debug:
	uv run python -m pdb -m src

clean:
	rm -rf llm_sdk/__pycache__
	rm -rf src/__pycache__
	# rm -rf .mypy_cache
	
lint:
	flake8 src/ 
	mypy  src/ \
		--warn-return-any \
		--warn-unused-ignores \
		--ignore-missing-imports \
		--disallow-untyped-defs \
		--check-untyped-defs

lint-strict:
	flake8 src/ 
	mypy  src/ --strict

test:
	uv add pydantic

titi:
	uv run python src/titi.py
