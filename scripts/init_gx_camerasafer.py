"""
Initialisation du projet Great Expectations (GX 1.8.0)
Usage: python scripts/init_gx_camerasafer.py
⚠️ Version sécurisée : ne supprime pas les fichiers custom.
"""

import great_expectations as gx
from pathlib import Path
import shutil
import os
from datetime import datetime

def init_great_expectations_project():
    project_root = Path(__file__).parent.parent
    gx_project_dir = project_root / "gx"

    print("🚀 Initialisation de Great Expectations du projet CameraSafer")

    if gx_project_dir.exists():
        response = input(f"⚠️  {gx_project_dir} existe déjà. Réinitialiser uniquement la config interne ? (y/N): ").strip().lower()
        if response not in ['y', 'yes','Y']:
            print("❌ Annulé")
            return

        # 🛡️ Supprime uniquement les sous-dossiers de config interne, pas les scripts custom
        internal_dirs = ["checkpoints", "plugins", "uncommitted"]
        for d in internal_dirs:
            path = gx_project_dir / d
            if path.exists():
                shutil.rmtree(path)
        print("🧹 Configuration interne réinitialisée (fichiers custom préservés)")

    else:
        os.makedirs(gx_project_dir)

    # Création du contexte GX moderne (1.8+)
    context = gx.get_context(mode="file", project_root_dir=str(gx_project_dir))

    print(f"✅ Contexte initialisé dans : {gx_project_dir}")
    print(f"🕓 Date : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("\n🎯 Prochaines étapes :")
    print("   1. python -m gx.expectations.products_suite")
    print("   2. python -m gx.validations.validate_products")


if __name__ == "__main__":
    init_great_expectations_project()
