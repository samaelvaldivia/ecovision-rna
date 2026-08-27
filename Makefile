.PHONY: install run test lint train verify

install:
	python -m pip install -r requirements.txt

run:
	streamlit run app.py

test:
	pytest

lint:
	ruff check .

train:
	python training/train_mobilenetv2.py

verify:
	python scripts/check_project.py

