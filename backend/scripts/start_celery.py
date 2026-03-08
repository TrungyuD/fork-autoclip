#!/usr/bin/env python3
"""
Start Celery Worker Script
"""

import sys
import os
from pathlib import Path

# Add project root directory to Python path
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

def start_celery_worker():
    """Start the Celery worker"""
    # Set environment variables
    os.environ.setdefault('PYTHONPATH', str(project_root))

    # Build Celery startup command
    cmd_args = [
        'celery',
        '-A', 'backend.core.celery_app',
        'worker',
        '--loglevel=info',
        '--concurrency=2',
        '-Q', 'default,processing,maintenance',
        '--hostname=worker@%h'
    ]

    print("Starting Celery worker...")
    print(f"Command: {' '.join(cmd_args)}")

    # Use os.execvp to replace the current process
    os.execvp('celery', cmd_args)

def start_celery_beat():
    """Start the Celery beat scheduler"""
    cmd_args = [
        'celery',
        '-A', 'backend.core.celery_app',
        'beat',
        '--loglevel=info',
        '--scheduler', 'celery.beat:PersistentScheduler'
    ]

    print("Starting Celery beat scheduler...")
    print(f"Command: {' '.join(cmd_args)}")

    os.execvp('celery', cmd_args)

def main():
    """Main function"""
    if len(sys.argv) > 1 and sys.argv[1] == 'beat':
        start_celery_beat()
    else:
        start_celery_worker()

if __name__ == "__main__":
    main()
