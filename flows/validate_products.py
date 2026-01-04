"""
Flow Prefect pour la validation des produits CameraSafer
"""
import sys
from pathlib import Path

# Ajouter le projet au PYTHONPATH
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from prefect import flow, get_run_logger
from tasks.gx_tasks import run_gx_validation, generate_json_report
from tasks.notifications import send_slack_alert, send_success_notification
from config.settings import settings


@flow(
    name="camerasafer_data_validation",
    description="Validation des données produits CameraSafer avec Great Expectations",
    log_prints=True,
    retries=1,
    retry_delay_seconds=300
)
def validate_products_flow(use_checkpoint: bool = False):
    """
    Flow principal de validation des produits
    
    Args:
        use_checkpoint: Si True, utilise un checkpoint GX existant. Sinon, crée les expectations à la volée
    
    Ce flow :
    1. Charge les données produits depuis PostgreSQL
    2. Exécute les validations Great Expectations
    3. Génère un rapport de validation
    4. Log les résultats
    
    Returns:
        CheckpointResult/ValidationResult: Résultat de la validation Great Expectations
    """
    logger = get_run_logger()
    
    logger.info("=" * 70)
    logger.info("🎯 Démarrage du flow de validation produits CameraSafer")
    logger.info(f"   Base de données: {settings.DB_HOST}")
    logger.info(f"   Table: {settings.DB_SCHEMA}.{settings.DB_TABLE_PRODUCTS}")
    logger.info(f"   Mode: {'Checkpoint' if use_checkpoint else 'Expectations dynamiques'}")
    logger.info("=" * 70)
    
    # Exécuter la validation Great Expectations
    result = run_gx_validation(
        checkpoint_name=settings.GX_CHECKPOINT_NAME if use_checkpoint else None,
        context_root=str(settings.GX_ROOT),
        use_checkpoint=use_checkpoint
    )
    
    # Générer le rapport JSON
    report_path = generate_json_report(result)
    logger.info(f"📄 Rapport JSON généré: {report_path}")
    
    logger.info("=" * 70)
    logger.info("✅ Flow de validation terminé avec succès")
    logger.info("=" * 70)
    
    return result


if __name__ == "__main__":
    # Pour tester localement
    validate_products_flow()