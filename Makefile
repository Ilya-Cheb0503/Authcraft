
    .PHONY: run dev lint fmt test migrate heads seed

    run:
	uvicorn app.main:app --reload --port 8000

    dev:
	poetry run uvicorn app.main:app --reload --port 8000

    lint:
	ruff check .

    fmt:
	ruff check . --fix

    test:
	pytest -q

    migrate:
	alembic upgrade head

    heads:
	alembic heads

    seed:
	python -m app.seed
