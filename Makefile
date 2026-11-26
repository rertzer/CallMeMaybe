INSTALL_DIR_UV = /tmp/uv/


export UV_CACHE_DIR=$(INSTALL_DIR_UV)cache
export UV_TOOL_DIR=$(INSTALL_DIR_UV)tools
export UV_TOOL_BIN_DIR=$(INSTALL_DIR_UV)bin


install:
	uv sync	 
	@echo "Call Me Maybe Installed" 

run:
	@uv run python -m src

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
	echo $(INSTALL_DIR_UV)cache
	env | grep UV_CACHE_DIR

