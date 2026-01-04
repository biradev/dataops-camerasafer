"""
Logique de validation des produits avec Great Expectations
Utilise la suite d'expectations définie dans gx/expectations/products_suite.py
"""
import great_expectations as gx
from pathlib import Path
from typing import Optional
import sys

# Ajouter le chemin pour importer depuis gx/
sys.path.insert(0, str(Path(__file__).parent.parent))

from gx.expectations.products_suite import create_products_expectations
from config.settings import settings


def validate_products_data(
    checkpoint_name: Optional[str] = None,
    context_root: Optional[str] = None,
    use_checkpoint: bool = False
):
    """
    Valide les données produits avec Great Expectations
    
    Args:
        checkpoint_name: Nom du checkpoint à exécuter (si use_checkpoint=True)
        context_root: Chemin vers le contexte GX
        use_checkpoint: Si True, utilise un checkpoint existant. Sinon, crée les expectations à la volée
        
    Returns:
        CheckpointResult ou ValidationResult: Résultat de la validation
    """
    # Définir les valeurs par défaut
    if context_root is None:
        context_root = str(settings.GX_ROOT)
    
    # Charger le contexte Great Expectations
    context = gx.get_context(mode="file", project_root_dir=context_root)
    
    if use_checkpoint:
        # Méthode 1: Utiliser un checkpoint existant
        if checkpoint_name is None:
            checkpoint_name = settings.GX_CHECKPOINT_NAME
        
        print(f"🔍 Exécution du checkpoint: {checkpoint_name}")
        results = context.run_checkpoint(checkpoint_name=checkpoint_name)
    else:
        # Méthode 2: Créer et exécuter les expectations à la volée
        print("🔍 Création et exécution des expectations à la volée...")
        validator = create_products_expectations(context)
        results = validator.validate()
    
    return results


def validate_products_with_suite():
    """
    Validation utilisant directement la suite d'expectations
    Version compatible avec votre code actuel
    
    Returns:
        ValidationResult: Résultat de la validation
    """
    context = gx.get_context(mode="file", project_root_dir=str(settings.GX_ROOT))
    
    print("🔍 Création et validation avec la suite d'expectations...")
    
    # Créer le validator avec les expectations
    validator = create_products_expectations(context)
    
    # Exécuter la validation
    results = validator.validate()
    
    # Afficher les résultats
    print(f"\n✅ Résultats : {results.statistics['successful_expectations']} réussis / {results.statistics['evaluated_expectations']} totaux")
    print("🎯 Statut global :", "✅ SUCCÈS" if results.success else "⚠️  ÉCHEC")
    
    return results


# Fonction compatible avec votre ancien code
validate_products = validate_products_with_suite