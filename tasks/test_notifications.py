# Créez le fichier de test

import sys
from pathlib import Path

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from tasks.notifications import send_slack_alert
from datetime import datetime

# Mock d'un résultat d'échec
class MockResult:
    success = False
    statistics = {
        'evaluated_expectations': 6,
        'successful_expectations': 4,
        'unsuccessful_expectations': 2
    }
    
    class MockExpectationResult:
        success = False
        expectation_config = type('obj', (object,), {
            'expectation_type': 'expect_column_values_to_not_be_null',
            'kwargs': {'column': 'product_id'}
        })
    
    results = [MockExpectationResult(), MockExpectationResult()]

# Envoyer le test
print("📤 Envoi d'une notification de test vers Slack...")
result = MockResult()

try:
    success = send_slack_alert(
        results=result,
        flow_name="Test Validation",
        environment="development",
        additional_context={
            "Test": "Ceci est un test de notification",
            "Timestamp": datetime.now().isoformat()
        }
    )
    
    if success:
        print("✅ Test envoyé avec succès ! Vérifiez votre canal Slack.")
    else:
        print("⚠️  L'envoi a échoué. Vérifiez votre SLACK_WEBHOOK_URL dans .env")
        
except Exception as e:
    print(f"❌ Erreur: {e}")
    import traceback
    traceback.print_exc()
