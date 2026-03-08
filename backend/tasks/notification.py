"""
Notification Tasks
"""

import os
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from celery import shared_task
from ..core.celery_app import celery_app
from datetime import datetime
from ..core.database import SessionLocal
from ..models.task import Task, TaskStatus
from ..services.websocket_notification_service import WebSocketNotificationService

logger = logging.getLogger(__name__)


@shared_task(bind=True, name='backend.tasks.notification.send_processing_notification')
def send_processing_notification(self, project_id: str, task_id: str, message: str, notification_type: str = 'info') -> Dict[str, Any]:
    """
    Send a processing notification.

    Args:
        project_id: Project ID
        task_id: Task ID
        message: Notification message
        notification_type: Notification type (info, warning, error, success)

    Returns:
        Notification result
    """
    logger.info(f"Sending processing notification: {project_id}, {task_id}, {notification_type}")

    try:
        db = SessionLocal()

        try:
            # This can be integrated with a real notification system
            # e.g. WebSocket, email, SMS, etc.

            # Notification send simulation
            notification_data = {
                'project_id': project_id,
                'task_id': task_id,
                'message': message,
                'type': notification_type,
                'timestamp': datetime.utcnow().isoformat()
            }

            logger.info(f"Notification sent: {notification_data}")

            return {
                'success': True,
                'project_id': project_id,
                'task_id': task_id,
                'notification': notification_data,
                'message': 'Notification sent successfully'
            }

        finally:
            db.close()

    except Exception as e:
        logger.error(f"Notification send failed: {project_id}, {task_id}, Error: {e}")
        raise


@shared_task(bind=True, name='backend.tasks.notification.send_error_notification')
def send_error_notification(self, project_id: str, task_id: str, error_message: str, error_details: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Send an error notification.

    Args:
        project_id: Project ID
        task_id: Task ID
        error_message: Error message
        error_details: Error details

    Returns:
        Notification result
    """
    logger.error(f"Sending error notification: {project_id}, {task_id}, {error_message}")

    try:
        db = SessionLocal()

        try:
            # Send error notification
            notification_data = {
                'project_id': project_id,
                'task_id': task_id,
                'type': 'error',
                'message': error_message,
                'details': error_details,
                'timestamp': datetime.utcnow().isoformat()
            }

            logger.error(f"Error notification sent: {notification_data}")

            return {
                'success': True,
                'project_id': project_id,
                'task_id': task_id,
                'notification': notification_data,
                'message': 'Error notification sent successfully'
            }

        finally:
            db.close()

    except Exception as e:
        logger.error(f"Error notification send failed: {project_id}, {task_id}, Error: {e}")
        raise


@shared_task(bind=True, name='backend.tasks.notification.send_completion_notification')
def send_completion_notification(self, project_id: str, task_id: str, result: Dict[str, Any]) -> Dict[str, Any]:
    """
    Send a completion notification.

    Args:
        project_id: Project ID
        task_id: Task ID
        result: Processing result

    Returns:
        Notification result
    """
    logger.info(f"Sending completion notification: {project_id}, {task_id}")

    try:
        db = SessionLocal()

        try:
            # Send completion notification
            notification_data = {
                'project_id': project_id,
                'task_id': task_id,
                'type': 'success',
                'message': 'Processing complete',
                'result': result,
                'timestamp': datetime.utcnow().isoformat()
            }

            logger.info(f"Completion notification sent: {notification_data}")

            return {
                'success': True,
                'project_id': project_id,
                'task_id': task_id,
                'notification': notification_data,
                'message': 'Completion notification sent successfully'
            }

        finally:
            db.close()

    except Exception as e:
        logger.error(f"Completion notification send failed: {project_id}, {task_id}, Error: {e}")
        raise
