"""
TaskProgress updateService
Provides real-time progress update functionality
"""

import asyncio
import logging
from typing import Dict, Any, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from ..core.database import SessionLocal
from ..models.task import Task, TaskStatus
from ..core.websocket_manager import manager as websocket_manager

logger = logging.getLogger(__name__)

class ProgressUpdateService:
    """TaskProgress updateService"""
    
    def __init__(self):
        self.active_tasks: Dict[str, Dict[str, Any]] = {}
    
    async def update_task_progress(
        self, 
        task_id: str, 
        progress: float, 
        current_step: str = None,
        step_details: str = None
    ):
        """UpdateTaskProgress"""
        try:
            # UpdateDatabaseinTaskProgress
            db = SessionLocal()
            try:
                task = db.query(Task).filter(Task.id == task_id).first()
                if task:
                    task.progress = progress
                    if current_step:
                        task.current_step = current_step
                    task.updated_at = datetime.utcnow()
                    db.commit()
                    
                    # Record to active tasks
                    self.active_tasks[task_id] = {
                        'progress': progress,
                        'current_step': current_step,
                        'step_details': step_details,
                        'updated_at': datetime.utcnow()
                    }
                    
                    logger.info(f"Task {task_id} Progress update: {progress}% - {current_step}")
                    
                    # throughWebSocketSendProgress update
                    await self.broadcast_progress_update(task)
                else:
                    logger.warning(f"Task {task_id} does not exist")
            finally:
                db.close()
                
        except Exception as e:
            logger.error(f"UpdateTaskProgressFailed: {e}")
    
    async def broadcast_progress_update(self, task: Task):
        """Broadcast progress update to frontend"""
        try:
            # BuildProgress updateMessage
            progress_message = {
                'type': 'task_progress_update',
                'task_id': task.id,
                'project_id': task.project_id,
                'progress': task.progress,
                'current_step': task.current_step,
                'status': task.status,
                'updated_at': task.updated_at.isoformat() if task.updated_at else None
            }
            
            # Send to all connected clients
            await websocket_manager.broadcast(progress_message)
            logger.debug(f"Progress update broadcast: {progress_message}")
            
        except Exception as e:
            logger.error(f"Broadcast progress update failed: {e}")
    
    async def start_progress_monitoring(self, task_id: str):
        """StartingMonitorTaskProgress"""
        try:
            db = SessionLocal()
            try:
                task = db.query(Task).filter(Task.id == task_id).first()
                if task:
                    # Mark task as running
                    task.status = TaskStatus.RUNNING
                    task.started_at = datetime.utcnow()
                    db.commit()

                    # Add to active tasks list
                    self.active_tasks[task_id] = {
                        'progress': 0.0,
                        'current_step': 'Initializing',
                        'step_details': 'Starting processingTask',
                        'started_at': datetime.utcnow(),
                        'updated_at': datetime.utcnow()
                    }
                    
                    logger.info(f"StartingMonitorTaskProgress: {task_id}")
                    
                    # SendTaskStartingNotification
                    await self.broadcast_progress_update(task)
                    
            finally:
                db.close()
                
        except Exception as e:
            logger.error(f"StartingProgressMonitorFailed: {e}")
    
    async def complete_task(self, task_id: str, result: Dict[str, Any] = None, error: str = None):
        """CompletedTask"""
        try:
            db = SessionLocal()
            try:
                task = db.query(Task).filter(Task.id == task_id).first()
                if task:
                    if error:
                        task.status = TaskStatus.FAILED
                        task.error_message = error
                    else:
                        task.status = TaskStatus.COMPLETED
                        task.progress = 100.0
                        task.current_step = 'Completed'
                    
                    task.completed_at = datetime.utcnow()
                    task.updated_at = datetime.utcnow()
                    db.commit()
                    
                    # Remove from active tasks list
                    if task_id in self.active_tasks:
                        del self.active_tasks[task_id]
                    
                    logger.info(f"TaskCompleted: {task_id}, Status: {task.status}")
                    
                    # SendTaskCompletedNotification
                    await self.broadcast_progress_update(task)
                    
            finally:
                db.close()
                
        except Exception as e:
            logger.error(f"CompletedTaskFailed: {e}")
    
    def get_task_progress(self, task_id: str) -> Optional[Dict[str, Any]]:
        """GetTaskProgress"""
        return self.active_tasks.get(task_id)
    
    def get_all_active_tasks(self) -> Dict[str, Dict[str, Any]]:
        """Get all active tasks"""
        return self.active_tasks.copy()

# GlobalInstance
progress_update_service = ProgressUpdateService()
