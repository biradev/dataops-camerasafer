"""
Création et validation d'une suite d'expectations (GX 1.8.0)
Compatible avec la nouvelle API Python (sans CLI)
Usage: 
  - Directement: python -m gx.expectations.products_suite
  - Via Prefect: Appelé par validations/validate_products.py
"""
import great_expectations as gx
import sys
from pathlib import Path

# Ajouter le projet au path pour importer config
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.database import get_database_connection_string
from config.settings import settings


def create_products_expectations(context=None):
    """
    Crée et configure les expectations pour la table dim_products
    
    Args:
        context: Contexte Great Expectations (optionnel, sera créé si None)
        
    Returns:
        validator: Validator GX configuré avec les expectations
    """
    # Créer ou utiliser le contexte fourni
    if context is None:
        context = gx.get_context(mode="file")
    
    print("🔍 Configuration de la datasource...")
    
    # Connexion à la base de données
    connection_str = get_database_connection_string()
    
    # Définir la datasource SQL
    datasource = context.data_sources.add_or_update_sql(
        name=settings.GX_DATASOURCE_NAME,
        connection_string=connection_str
    )
    
    # Créer le data asset
    data_asset = datasource.add_table_asset(
        name=settings.GX_DATA_ASSET_NAME,
        table_name=settings.DB_TABLE_PRODUCTS,
        schema_name=settings.DB_SCHEMA
    )
    
    # Construire la requête de batch
    batch_request = data_asset.build_batch_request()
    
    # Créer le validator
    validator = context.get_validator(batch_request=batch_request)
    
    print("📋 Création des expectations...")
    
    # --- Expectations de base (NOT NULL) ---
    validator.expect_column_values_to_not_be_null(
        column="product_id",
        meta={"description": "L'ID produit ne peut pas être null"}
    )
    
    validator.expect_column_values_to_not_be_null(
        column="name",
        meta={"description": "Le nom du produit ne peut pas être null"}
    )
    
    validator.expect_column_values_to_not_be_null(
        column="price",
        meta={"description": "Le prix ne peut pas être null"}
    )
    
    # --- Expectations d'unicité ---
    validator.expect_column_values_to_be_unique(
        column="product_id",
        meta={"description": "Chaque product_id doit être unique"}
    )
    
    # --- Expectations de plage de valeurs ---
    validator.expect_column_values_to_be_between(
        column="price",
        min_value=0,
        max_value=5000,
        meta={"description": "Le prix doit être entre 0 et 5000"}
    )
    
    # --- Expectations de cardinalité ---
    validator.expect_table_row_count_to_be_between(
        min_value=10,
        max_value=1000000,
        meta={"description": "La table doit contenir entre 10 et 1M de lignes"}
    )
    
    suite = validator.get_expectation_suite()
    print(f"✅ {len(suite.expectations)} expectations créées")


    
    return validator


def create_suite():
    """
    Version standalone : crée et exécute immédiatement la validation
    Compatible avec votre code actuel
    
    Returns:
        ValidationResult: Résultat de la validation
    """
    # Créer le contexte
    context = gx.get_context(mode="file")
    
    # Créer le validator avec les expectations
    validator = create_products_expectations(context)
    
    print("\n🔍 Exécution de la validation...")
    
    # Exécuter la validation
    results = validator.validate()
    
    # Afficher les résultats
    print(f"\n✅ Résultats : {results.statistics['successful_expectations']} réussis / {results.statistics['evaluated_expectations']} totaux")
    print("🎯 Statut global :", "✅ SUCCÈS" if results.success else "⚠️  ÉCHEC")
    
    # Afficher les échecs si présents
    if not results.success:
        print("\n⚠️  Expectations échouées:")
        for result in results.results:
            if not result.success:
                print(f"   - {result.expectation_config.kwargs.get('column', 'table')}: {result.expectation_config.expectation_type}")
    
    return results


if __name__ == "__main__":
    try:
        create_suite()
        print("\n🎉 Suite exécutée avec succès !")
        print("🎯 Prochaine étape : python -m gx.validations.validate_products")
    except Exception as e:
        print(f"❌ Erreur : {e}")
        import traceback
        traceback.print_exc()
        raise