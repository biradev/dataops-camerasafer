"""
Validation des données produits avec Great Expectations
Usage: python -m gx.validations.validate_products
"""

from gx.expectations.products_suite import create_suite
import json
from pathlib import Path
from datetime import datetime


def validate_products():
    """Valide les données et génère un rapport JSON."""
    print("🔍 Validation de la qualité des données - Produits\n")

    results = create_suite()

    print("\n📊 RÉSULTATS DE LA VALIDATION")
    success_count = results.statistics.get("successful_expectations", 0)
    total_count = results.statistics.get("evaluated_expectations", 0)
    success_rate = (success_count / total_count * 100) if total_count > 0 else 0

    print(f"✓ Expectations réussies : {success_count}/{total_count} ({success_rate:.1f}%)")
    print("🎯 Statut global :", "✅ SUCCÈS" if results.success else "⚠️  ÉCHEC")

    # --- Sauvegarde des rapports ---
    report_dir = Path(__file__).parent.parent / "reports"
    report_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_file = report_dir / f"validation_report_{timestamp}.json"

    with open(report_file, "w", encoding="utf-8") as f:
        json.dump(results.to_json_dict(), f, indent=2, ensure_ascii=False)

    latest_report = report_dir / "latest_validation.json"
    with open(latest_report, "w", encoding="utf-8") as f:
        json.dump(results.to_json_dict(), f, indent=2, ensure_ascii=False)

    print(f"💾 Rapport sauvegardé : {report_file}")
    print(f"💾 Dernier rapport : {latest_report}")

    return results


if __name__ == "__main__":
    try:
        results = validate_products()
        if not results.success:
            exit(1)
    except Exception as e:
        print(f"❌ Erreur : {e}")
        raise
