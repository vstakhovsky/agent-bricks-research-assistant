.PHONY: install ui test

install:
	pip install -U pip
	pip install -r requirements.txt

ui:
	streamlit run app/app.py

test:
	pytest -q
