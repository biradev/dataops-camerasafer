"""
Tâches de notifications pour les flows Prefect
"""
import sys
from pathlib import Path

# Ajouter le projet au PYTHONPATH
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from prefect import task, get_run_logger
from datetime import datetime
from typing import Optional
import json
import requests
from config.settings import settings


@task(
    name="send-slack-alert",
    description="Envoie une notification Slack en cas d'échec de validation",
    retries=2,
    retry_delay_seconds=30
)
def send_slack_alert(
    results,
    flow_name: str = "Data Validation",
    environment: str = None,
    additional_context: dict = None
):
    """
    Envoie une alerte Slack formatée
    
    Args:
        results: Résultat de la validation GX
        flow_name: Nom du flow qui a échoué
        environment: Environnement (dev, staging, prod)
        additional_context: Contexte additionnel à inclure
    
    Returns:
        bool: True si envoyé avec succès, False sinon
    """
    logger = get_run_logger()
    
    # Vérifier si Slack est configuré
    if not settings.SLACK_WEBHOOK_URL:
        logger.warning("⚠️  SLACK_WEBHOOK_URL non configuré, notification ignorée")
        return False
    
    environment = environment or settings.ENVIRONMENT
    
    # Extraire les statistiques
    success = results.success
    stats = results.statistics if hasattr(results, 'statistics') else {}
    
    evaluated = stats.get('evaluated_expectations', 0)
    successful = stats.get('successful_expectations', 0)
    failed = stats.get('unsuccessful_expectations', 0)
    success_rate = (successful / evaluated * 100) if evaluated > 0 else 0
    
    # Couleur du message selon le statut
    color = "#36a64f" if success else "#ff0000"  # Vert si succès, rouge si échec
    status_emoji = "✅" if success else "❌"
    status_text = "SUCCÈS" if success else "ÉCHEC"
    
    # Construire la liste des expectations échouées
    failed_expectations = []
    if not success and hasattr(results, 'results'):
        for result in results.results:
            if not result.success:
                expectation_type = result.expectation_config.expectation_type
                column = result.expectation_config.kwargs.get('column', 'table')
                failed_expectations.append(f"• `{column}`: {expectation_type}")
    
    failed_text = "\n".join(failed_expectations[:5])  # Limiter à 5 pour ne pas surcharger
    if len(failed_expectations) > 5:
        failed_text += f"\n... et {len(failed_expectations) - 5} autre(s)"
    
    # Construire le payload Slack
    payload = {
        "username": "DataOps Bot",
        "icon_emoji": ":robot_face:",
        "channel": settings.SLACK_CHANNEL,
        "attachments": [
            {
                "color": color,
                "title": f"{status_emoji} {flow_name} - {status_text}",
                "title_link": f"{settings.PREFECT_API_URL.replace('/api', '')}/runs",
                "fields": [
                    {
                        "title": "Environnement",
                        "value": environment.upper(),
                        "short": True
                    },
                    {
                        "title": "Timestamp",
                        "value": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "short": True
                    },
                    {
                        "title": "Base de données",
                        "value": f"`{settings.DB_HOST.split('.')[0]}...`",
                        "short": True
                    },
                    {
                        "title": "Table",
                        "value": f"`{settings.DB_SCHEMA}.{settings.DB_TABLE_PRODUCTS}`",
                        "short": True
                    },
                    {
                        "title": "Expectations évaluées",
                        "value": str(evaluated),
                        "short": True
                    },
                    {
                        "title": "Taux de réussite",
                        "value": f"{success_rate:.1f}%",
                        "short": True
                    }
                ],
                "footer": "CameraSafer DataOps",
                "footer_icon": "https://platform.slack-edge.com/img/default_application_icon.png",
                "ts": int(datetime.now().timestamp())
            }
        ]
    }
    
    # Ajouter les expectations échouées si applicable
    if not success and failed_text:
        payload["attachments"].append({
            "color": "#ff0000",
            "title": "Expectations échouées",
            "text": failed_text,
            "mrkdwn_in": ["text"]
        })
    
    # Ajouter le contexte additionnel si fourni
    if additional_context:
        context_text = "\n".join([f"• *{k}*: {v}" for k, v in additional_context.items()])
        payload["attachments"].append({
            "color": "#dddddd",
            "title": "Contexte additionnel",
            "text": context_text,
            "mrkdwn_in": ["text"]
        })
    
    # Envoyer la notification
    try:
        logger.info(f"📤 Envoi notification Slack vers {settings.SLACK_CHANNEL}...")
        response = requests.post(
            settings.SLACK_WEBHOOK_URL,
            json=payload,
            timeout=10
        )
        response.raise_for_status()
        
        logger.info(f"✅ Notification Slack envoyée avec succès")
        return True
        
    except requests.exceptions.RequestException as e:
        logger.error(f"❌ Erreur lors de l'envoi Slack: {e}")
        return False


@task(
    name="send-success-notification",
    description="Envoie une notification de succès (optionnelle)"
)
def send_success_notification(results, flow_name: str = "Data Validation"):
    """
    Envoie une notification de succès simplifiée
    
    Args:
        results: Résultat de la validation
        flow_name: Nom du flow
    """
    logger = get_run_logger()
    
    if not settings.SLACK_WEBHOOK_URL:
        return False
    
    # Ne notifier que si configuré pour notifier les succès
    if not getattr(settings, 'NOTIFY_ON_SUCCESS', False):
        logger.info("ℹ️  Notifications de succès désactivées")
        return False
    
    stats = results.statistics if hasattr(results, 'statistics') else {}
    evaluated = stats.get('evaluated_expectations', 0)
    
    payload = {
        "username": "DataOps Bot",
        "icon_emoji": ":white_check_mark:",
        "channel": settings.SLACK_CHANNEL,
        "text": f"✅ *{flow_name}* terminé avec succès ({evaluated} expectations validées)"
    }
    
    try:
        response = requests.post(settings.SLACK_WEBHOOK_URL, json=payload, timeout=10)
        response.raise_for_status()
        logger.info("✅ Notification de succès envoyée")
        return True
    except Exception as e:
        logger.warning(f"⚠️  Erreur notification succès: {e}")
        return False


@task(
    name="send-email-alert",
    description="Envoie une alerte par email"
)
def send_email_alert(
    results,
    flow_name: str = "Data Validation",
    recipients: list = None
):
    """
    Envoie une alerte par email (placeholder - à implémenter selon votre service email)
    
    Args:
        results: Résultat de la validation
        flow_name: Nom du flow
        recipients: Liste des destinataires
    """
    logger = get_run_logger()
    
    if not settings.EMAIL_ALERTS:
        logger.info("ℹ️  Alertes email désactivées")
        return False
    
    recipients = recipients or settings.EMAIL_RECIPIENTS
    if not recipients:
        logger.warning("⚠️  Aucun destinataire email configuré")
        return False
    
    # TODO: Implémenter l'envoi d'email selon votre service
    # Options: SendGrid, AWS SES, SMTP, etc.
    
    logger.info(f"📧 Email à implémenter pour: {', '.join(recipients)}")
    return False