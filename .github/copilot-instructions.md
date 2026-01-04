## Copilot / AI agent instructions for CameraSafer DataOps

Purpose: short, focused guidance so an AI coding agent can be immediately productive in this repo.

- Quick overview:
  - **What:** ETL/validation project using Prefect flows (`flows/`), Prefect tasks (`tasks/`), Great Expectations instrumentation (`gx/`), and a dbt project (`dbt_camerasafer/`). See [flows/validate_products.py](flows/validate_products.py).
  - **Where data lives:** local repo `data/` subtree (raw/staging/processed) and PostgreSQL configured in [config/settings.py](config/settings.py).

- Quick start (local development):
  - Create a venv and install deps: `pip install -r requirements.txt`.
  - Provide secrets via an `.env` file at the repo root (the project uses Pydantic `Settings` which reads `.env`). Do NOT commit `.env`.
  - Run a quick validation run: `python flows/validate_products.py` (this calls the `camerasafer_data_validation` Prefect flow directly).
  - Run tests: `pytest -q` (there are unit tests under `tests/`, e.g. `tests/test_notifications.py`).

- Important files and what they mean:
  - [config/settings.py](config/settings.py): single source of truth for paths, DB credentials, Prefect and GX defaults. It instantiates `settings` and creates the `data/` and `logs/` dirs on import — import side-effects matter.
  - [config/database.py](config/database.py): builds the SQLAlchemy/GX connection string; GX and tasks use this when connecting to Postgres.
  - [gx/great_expectations.yml](gx/great_expectations.yml): GX data context configuration. Sensitive substitution variables reference `uncommitted/config_variables.yml`.
  - [tasks/gx_tasks.py](tasks/gx_tasks.py): Prefect tasks that run validations, write logs and JSON reports to `gx/reports/` and `logs/validation_run.log`.
  - [flows/validate_products.py](flows/validate_products.py): Prefect flow orchestrating validation -> report -> notifications. Use this to reproduce main behavior.
  - [dbt_camerasafer/](dbt_camerasafer/): dbt project used by the pipeline — run dbt in that directory when making model changes.

- Conventions and patterns to follow (observed in code):
  - Modules often insert the repo root into `sys.path` to allow imports from project root (see top of `flows/*.py` and `tasks/*.py`). Always run from the repository root to keep imports predictable.
  - Configuration is centralized in `settings` (Pydantic). Prefer adding new config keys there and reading from `settings` rather than sprinkling os.environ calls.
  - Strings/log messages are in French and logs include emojis; follow the same tone for new log messages or CLI output.
  - Prefect usage: flows and tasks use `prefect.flow`/`prefect.task`, `get_run_logger()`, and explicit retry parameters. Keep task signatures compatible with Prefect serialization (avoid complex non-serializable objects in return values).
  - Great Expectations: project uses a committed `gx/` context and expects `uncommitted/config_variables.yml` for runtime secrets. Validation results are written to `gx/reports/` and `gx/uncommitted/validations/`.

- Integration/ops notes an agent must know:
  - DB credentials currently appear in `config/settings.py` (move to `.env`/`uncommitted/config_variables.yml` for production). Changing DB settings affects `config/database.py` and `gx/great_expectations.yml` (both build connection strings).
  - Prefect orchestration uses local defaults in `settings` (`PREFECT_API_URL`, `PREFECT_WORK_POOL`). For cluster/remote deployment, update `settings` or pass env vars.
  - dbt lives in `dbt_camerasafer/`; run dbt commands from that folder (e.g., `dbt run --profiles-dir .` after installing dbt deps).

- Files/results to inspect during debugging:
  - Validation run log: `logs/validation_run.log` (appended by `tasks/gx_tasks.log_validation_results`).
  - Latest validation report: `gx/reports/latest_validation.json` and timestamped `validation_report_*.json` (produced by `generate_json_report`).
  - Great Expectations artifacts: `gx/expectations/`, `gx/uncommitted/validations/`, and `gx/checkpoints/`.

- Safety / secret handling:
  - Do not commit DB passwords or SMTP credentials. Use `.env` or `uncommitted/config_variables.yml` for GX substitutions.

- Example change workflow for a small task (fix a task, run validations locally):
  1. Edit `tasks/gx_tasks.py` or `validations/validate_products.py`.
  2. Run unit tests: `pytest tests/test_notifications.py -q` (or `pytest -q`).
  3. Run a local validation to verify end-to-end: `python flows/validate_products.py`.

If anything in these instructions is unclear or you'd like additional examples (Prefect deployment steps, dbt run examples, or how to update GX checkpoints), tell me which area to expand and I will iterate.
