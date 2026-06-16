install:
	python -m pip install -r requirements.txt

train:
	python scripts/train_model.py

run:
	uvicorn app.main:app --reload

test:
	pytest -q

lint:
	ruff check .
