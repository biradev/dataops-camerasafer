"""
Script pour déployer tous les flows Prefect
"""
from pathlib import Path
import sys

# Ajouter le projet au PYTHONPATH
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from flows.validate_products import validate_products_flow
from prefect.deployments import Deployment
from datetime import timedelta


def deploy_validation_flow():
    """Déploie le flow de validation des produits"""
    deployment = Deployment.build_from_flow(
        flow=validate_products_flow,
        name="validate-products",
        work_pool_name="default",
        tags=["validation", "products", "great-expectations"],
        description="Validation automatique des produits CameraSafer",
        version="1.0.0",
        path=str(project_root),
        # Optionnel : planification
        # schedule={"interval": timedelta(hours=6)},
    )
    
    deployment_id = deployment.apply()
    print(f"✅ Deployment 'validate-products' créé : {deployment_id}")
    return deployment_id


def deploy_all():
    """Déploie tous les flows"""
    print("=" * 70)
    print("🚀 Déploiement de tous les flows")
    print("=" * 70)
    
    # Déployer le flow de validation
    deploy_validation_flow()
    
    # Ajouter d'autres flows ici
    # deploy_orders_flow()
    # deploy_pipeline_flow()
    
    print("=" * 70)
    print("✅ Tous les deployments créés avec succès!")
    print("=" * 70)
    print("\n▶️  Pour exécuter:")
    print("   prefect deployment run 'camerasafer_data_validation/validate-products'")
    print("=" * 70)


if __name__ == "__main__":
    deploy_all()