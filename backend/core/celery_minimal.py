"""
Minimal Celery application configuration
Avoids all import issues, provides basic task processing functionality
"""

import os
import sys
from pathlib import Path
from celery import Celery

# Create Celery application
celery_app = Celery('autoclip')

# Basic configuration
celery_app.conf.update(
    # Serialization format
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',

    # Redis configuration
    broker_url='redis://localhost:6379/0',
    result_backend='redis://localhost:6379/0',

    # Timezone
    timezone='Asia/Shanghai',
    enable_utc=True,

    # Task configuration
    task_always_eager=False,
    task_eager_propagates=True,

    # Worker process configuration
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
    worker_disable_rate_limits=True,

    # Result configuration
    result_expires=3600,
    task_ignore_result=False,

    # Disable auto-discovery
    autodiscover_tasks=False,
)

# Manually register tasks
@celery_app.task(bind=True, name='tasks.processing.process_video_pipeline')
def process_video_pipeline(self, project_id: str, input_video_path: str, input_srt_path: str):
    """Video processing pipeline task"""
    print(f"Starting project processing: {project_id}")
    print(f"Video path: {input_video_path}")
    print(f"Subtitle path: {input_srt_path}")

    # Simulate processing
    import time
    steps = [
        "Outline Extraction",
        "Timeline Location",
        "Content Scoring",
        "Title Generation",
        "Topic Clustering",
        "Video Cutting"
    ]

    for i, step in enumerate(steps):
        progress = (i + 1) * 16  # 16% per step
        print(f"Step {i+1}/6: {step} - {progress}%")

        # Update task state
        self.update_state(
            state='PROGRESS',
            meta={
                'current': i + 1,
                'total': 6,
                'status': f'Executing: {step}',
                'progress': progress
            }
        )

        time.sleep(2)  # Simulate processing time

    print(f"Project {project_id} processing complete")
    return {
        "success": True,
        "project_id": project_id,
        "message": "Video processing complete",
        "steps": steps
    }

@celery_app.task(bind=True, name='tasks.processing.process_single_step')
def process_single_step(self, project_id: str, step: str, config: dict):
    """Single step processing task"""
    print(f"Starting step processing for project {project_id}: {step}")

    # Simulate processing
    import time
    time.sleep(3)

    print(f"Step {step} processing complete")
    return {
        "success": True,
        "project_id": project_id,
        "step": step,
        "message": f"Step {step} processing complete"
    }

# Compatibility task names
@celery_app.task(bind=True, name='backend.tasks.processing.process_video_pipeline')
def backend_process_video_pipeline(self, project_id: str, input_video_path: str, input_srt_path: str):
    """Backend video processing pipeline task (compatibility)"""
    return process_video_pipeline(self, project_id, input_video_path, input_srt_path)

@celery_app.task(bind=True, name='backend.tasks.processing.process_single_step')
def backend_process_single_step(self, project_id: str, step: str, config: dict):
    """Backend single step processing task (compatibility)"""
    return process_single_step(self, project_id, step, config)

if __name__ == '__main__':
    celery_app.start()
