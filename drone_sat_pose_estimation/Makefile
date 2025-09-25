.PHONY: env pre-commit lint format test ingest vo fusion evaluate clean

ENV_MANAGER ?= poetry

env:
	@if [ "$(ENV_MANAGER)" = "poetry" ]; then \
		poetry install --with dev; \
	else \
		conda env update -f environment.yml --prune; \
	fi

pre-commit:
	poetry run pre-commit run --all-files

lint:
	poetry run ruff check src tests scripts

format:
	poetry run ruff format src tests scripts

format-black:
	poetry run black src tests scripts

test:
	poetry run pytest -q

ingest:
	poetry run python scripts/10_ingest_csv.py --csv data/raw/drone/telemetry.csv --out data/processed/telemetry.parquet

vo:
	poetry run python scripts/40_run_vo.py --frames data/raw/drone/images --out data/interim/vo.npz

fusion:
	poetry run python scripts/50_run_fusion_ekf.py --tele data/processed/telemetry.parquet --vo data/interim/vo.npz --cfg configs/fusion_ekf.yaml --out outputs/ekf_trajectory.geojson

evaluate:
	poetry run python scripts/60_evaluate.py --traj outputs/ekf_trajectory.geojson --gt data/processed/gt.geojson

clean:
	rm -rf data/interim/* outputs/*
