"""
Periodic Task Scheduler
Configures and manages periodically executed maintenance tasks
"""

import logging
from celery import Celery
from celery.schedules import crontab

from ..core.celery_app import celery_app

logger = logging.getLogger(__name__)


# Configure periodic tasks
@celery_app.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    """Configure periodic tasks"""

    # Run data cleanup every day at 2:00 AM
    sender.add_periodic_task(
        crontab(hour=2, minute=0),
        cleanup_expired_data.s(days=30),
        name='daily_data_cleanup'
    )

    # Run data consistency check every hour
    sender.add_periodic_task(
        crontab(minute=0),
        check_data_consistency.s(),
        name='hourly_consistency_check'
    )

    # Run orphaned data cleanup every Sunday at 3:00 AM
    sender.add_periodic_task(
        crontab(hour=3, minute=0, day_of_week=0),
        cleanup_orphaned_data.s(),
        name='weekly_orphaned_cleanup'
    )

    # Run system health check every day at 1:00 AM
    sender.add_periodic_task(
        crontab(hour=1, minute=0),
        health_check.s(),
        name='daily_health_check'
    )

    logger.info("Periodic tasks configured")


def get_scheduled_tasks() -> dict:
    """Get all configured periodic tasks"""
    return {
        'daily_data_cleanup': {
            'schedule': 'Daily at 2:00 AM',
            'task': 'cleanup_expired_data',
            'description': 'Clean up expired data (retain 30 days)'
        },
        'hourly_consistency_check': {
            'schedule': 'Every hour',
            'task': 'check_data_consistency',
            'description': 'Check data consistency'
        },
        'weekly_orphaned_cleanup': {
            'schedule': 'Every Sunday at 3:00 AM',
            'task': 'cleanup_orphaned_data',
            'description': 'Clean up orphaned data'
        },
        'daily_health_check': {
            'schedule': 'Daily at 1:00 AM',
            'task': 'health_check',
            'description': 'System health check'
        }
    }


def enable_scheduled_tasks():
    """Enable periodic tasks"""
    try:
        # Logic for enabling periodic tasks can be added here
        logger.info("Periodic tasks enabled")
        return True
    except Exception as e:
        logger.error(f"Failed to enable periodic tasks: {e}")
        return False


def disable_scheduled_tasks():
    """Disable periodic tasks"""
    try:
        # Logic for disabling periodic tasks can be added here
        logger.info("Periodic tasks disabled")
        return True
    except Exception as e:
        logger.error(f"Failed to disable periodic tasks: {e}")
        return False
