.PHONY: build

setup:
	virtualenv venv

install:
	source ./venv/bin/activate && \
	pip install --upgrade twine && \
	pip install --upgrade build

build:
	rm -rf -- build dist src/pgstack_sqlalchemy.egg-info
	./venv/bin/python -m build
	./venv/bin/python -m twine check dist/*

publish-test:
	source ./venv/bin/activate && \
	python -m twine upload --repository testpypi dist/*

publish:
	source ./venv/bin/activate && \
	python -m twine upload dist/*
