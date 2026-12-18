.PHONY: setup install build publish-test publish

setup: venv/bin/python
	./venv/bin/python -m pip --version >/dev/null 2>&1 || ./venv/bin/python -m ensurepip --upgrade

venv/bin/python:
	python3 -m venv venv

install: setup
	./venv/bin/python -m pip install --upgrade twine build

build:
	rm -rf -- build dist src/bemi_sqlalchemy.egg-info
	./venv/bin/python -m build
	./venv/bin/python -m twine check dist/*

publish-test: build
	./venv/bin/python -m twine upload --repository testpypi dist/*

publish: build
	./venv/bin/python -m twine upload dist/*
