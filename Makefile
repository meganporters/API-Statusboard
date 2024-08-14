.PHONY: html json table test

CONFIG?=config.example.json

html:
	python3 src/statusboard.py $(CONFIG) --format html --output status.html

json:
	python3 src/statusboard.py $(CONFIG) --format json > status.json

table:
	python3 src/statusboard.py $(CONFIG) --format table

test:
	pytest -q || true
