from prefect import flow, task
from gx.validations.validate_products import validate_products
from prefect import get_run_logger
from datetime import datetime
from pathlib import Path


@task(retries=2, retry_delay_seconds=60)
def run_validation():
    logger = get_run_logger()
    logger.info("🚀 Début validation GE")
    try:
        results = validate_products()
        logger.info(f"✅ Succès : {results.success}")
    except Exception as e:
        logger.error(f"❌ Erreur : {e}")
        raise

    # Correction : logs est au même niveau que gx
    # On remonte de 3 niveaux : validate_products_flow.py -> flows -> gx -> racine
    project_root = Path(__file__).parent.parent.parent
    log_dir = project_root / "logs"
    log_dir.mkdir(exist_ok=True)  # Créer le dossier s'il n'existe pas
    log_file = log_dir / "validation_run.log"
    
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now()} | Success: {results.success}\n")
    
    logger.info(f"📝 Log écrit dans : {log_file}")
    return results


@flow(name="camerasafer_data_validation", log_prints=True)
def data_validation_flow():
    result = run_validation()
    return result


if __name__ == "__main__":
    data_validation_flow()

