"""
Tâches Prefect pour Great Expectations
"""
import sys
from pathlib import Path

# Ajouter le projet au PYTHONPATH
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from prefect import task, get_run_logger
from datetime import datetime
from validations.validate_products import validate_products_data
from config.settings import settings


@task(
    retries=2,
    retry_delay_seconds=60,
    name="run-gx-validation",
    description="Exécute la validation Great Expectations"
)
def run_gx_validation(
    checkpoint_name: str = None,
    context_root: str = None,
    use_checkpoint: bool = False
):
    """
    Exécute une validation Great Expectations
    
    Args:
        checkpoint_name: Nom du checkpoint GX à exécuter (si use_checkpoint=True)
        context_root: Chemin vers le contexte GX
        use_checkpoint: Si True, utilise un checkpoint. Sinon, crée les expectations à la volée
        
    Returns:
        CheckpointResult/ValidationResult: Résultat de la validation
        
    Raises:
        ValueError: Si la validation échoue
    """
    logger = get_run_logger()
    logger.info("🚀 Début validation Great Expectations")
    
    try:
        # Exécuter la validation
        results = validate_products_data(
            checkpoint_name=checkpoint_name,
            context_root=context_root,
            use_checkpoint=use_checkpoint
        )
        
        # Logger les résultats
        success = results.success
        logger.info(f"{'✅' if success else '⚠️ '} Validation {'réussie' if success else 'échouée'}")
        
        # Logger les statistiques si disponibles
        if hasattr(results, 'statistics'):
            stats = results.statistics
            logger.info("📊 Statistiques de validation:")
            logger.info(f"   - Expectations évaluées: {stats.get('evaluated_expectations', 0)}")
            logger.info(f"   - Expectations réussies: {stats.get('successful_expectations', 0)}")
            logger.info(f"   - Expectations échouées: {stats.get('unsuccessful_expectations', 0)}")
            
            # Afficher les échecs détaillés
            if not success and hasattr(results, 'results'):
                logger.warning("⚠️  Détails des échecs:")
                for result in results.results:
                    if not result.success:
                        expectation_type = result.expectation_config.expectation_type
                        column = result.expectation_config.kwargs.get('column', 'table')
                        logger.warning(f"   - {column}: {expectation_type}")
        
        # Logger dans fichier
        log_validation_results(results)
        
        # Lever une erreur si la validation échoue
        if not success:
            raise ValueError(
                f"La validation Great Expectations a échoué. "
                f"{stats.get('unsuccessful_expectations', 0)} expectation(s) ont échoué."
            )
        
        return results
        
    except Exception as e:
        logger.error(f"❌ Erreur lors de la validation: {e}")
        raise


@task(
    name="log-validation-results",
    description="Enregistre les résultats de validation dans un fichier"
)
def log_validation_results(results):
    """
    Enregistre les résultats de validation dans un fichier de log
    
    Args:
        results: Résultat de la validation GX
    """
    logger = get_run_logger()
    
    # Créer le dossier logs si nécessaire
    log_dir = settings.LOGS_DIR
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / "validation_run.log"
    
    # Écrire le résultat
    with open(log_file, "a", encoding="utf-8") as f:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        status = "SUCCESS" if results.success else "FAILED"
        
        # Statistiques si disponibles
        stats_str = ""
        if hasattr(results, 'statistics'):
            stats = results.statistics
            evaluated = stats.get('evaluated_expectations', 0)
            successful = stats.get('successful_expectations', 0)
            failed = stats.get('unsuccessful_expectations', 0)
            stats_str = f" | Evaluated: {evaluated} | Success: {successful} | Failed: {failed}"
        
        f.write(f"{timestamp} | Status: {status}{stats_str}\n")
    
    logger.info(f"📝 Log écrit dans: {log_file}")


@task(
    name="generate-json-report",
    description="Génère un rapport JSON de validation"
)
def generate_json_report(results):
    """
    Génère un rapport JSON de la validation
    
    Args:
        results: Résultat de la validation GX
    """
    import json
    
    logger = get_run_logger()
    
    # Créer le dossier reports si nécessaire
    report_dir = settings.PROJECT_ROOT / "gx" / "reports"
    report_dir.mkdir(exist_ok=True, parents=True)
    
    # Statistiques
    if hasattr(results, 'statistics'):
        stats = results.statistics
        success_count = stats.get("successful_expectations", 0)
        total_count = stats.get("evaluated_expectations", 0)
        success_rate = (success_count / total_count * 100) if total_count > 0 else 0
        
        logger.info("📊 RÉSULTATS DE LA VALIDATION")
        logger.info(f"✓ Expectations réussies: {success_count}/{total_count} ({success_rate:.1f}%)")
    
    # Générer le rapport avec timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_file = report_dir / f"validation_report_{timestamp}.json"
    
    with open(report_file, "w", encoding="utf-8") as f:
        json.dump(results.to_json_dict(), f, indent=2, ensure_ascii=False)
    
    # Générer le rapport "latest"
    latest_report = report_dir / "latest_validation.json"
    with open(latest_report, "w", encoding="utf-8") as f:
        json.dump(results.to_json_dict(), f, indent=2, ensure_ascii=False)
    
    logger.info(f"💾 Rapport sauvegardé: {report_file}")
    logger.info(f"💾 Dernier rapport: {latest_report}")
    
    return str(report_file)