"""
ProgressSnapshotService
ManagementRedisSnapshotStorageandReplay
"""

import json
import logging
from typing import Dict, Any, Optional
from datetime import datetime
import redis.asyncio as redis
from ..core.config import get_redis_url

logger = logging.getLogger(__name__)

class ProgressSnapshotService:
    """ProgressSnapshotService"""
    
    def __init__(self):
        self.redis_url = get_redis_url()
        self.redis_client: Optional[redis.Redis] = None
        self._connected = False
    
    async def connect(self):
        """ConnectionRedis"""
        if self._connected:
            return
        
        try:
            self.redis_client = redis.from_url(self.redis_url, decode_responses=True)
            await self.redis_client.ping()
            self._connected = True
            logger.info("ProgressSnapshotServiceAlreadyConnectionRedis")
        except Exception as e:
            logger.error(f"ConnectionRedisFailed: {e}")
            self._connected = False
    
    async def disconnect(self):
        """DisconnectedRedisConnection"""
        if self.redis_client:
            await self.redis_client.aclose()
            self.redis_client = None
        self._connected = False
        logger.info("ProgressSnapshotServiceAlreadyDisconnectedRedis")
    
    def _get_snapshot_key(self, channel: str) -> str:
        """GetSnapshotKeyName"""
        return f"progress:last:{channel}"
    
    async def save_snapshot(self, channel: str, payload: dict) -> bool:
        """
        SaveProgressSnapshot
        
        Args:
            channel: ChannelName
            payload: Message payload
            
        Returns:
            WhetherSaveSuccess
        """
        if not self._connected:
            await self.connect()
        
        if not self.redis_client:
            return False
        
        try:
            snapshot_key = self._get_snapshot_key(channel)
            
            # AddTimestamp
            payload_with_ts = {
                **payload,
                "snapshot_timestamp": datetime.utcnow().isoformat()
            }
            
            # SavetoRedis Hash
            await self.redis_client.hset(snapshot_key, mapping=payload_with_ts)
            
            # Set expiration time (24 hours)
            await self.redis_client.expire(snapshot_key, 86400)
            
            logger.debug(f"SnapshotAlreadySave: {channel} -> {snapshot_key}")
            return True
            
        except Exception as e:
            logger.error(f"SaveSnapshotFailed: {e}")
            return False
    
    async def get_snapshot(self, channel: str) -> Optional[dict]:
        """
        GetProgressSnapshot
        
        Args:
            channel: ChannelName
            
        Returns:
            SnapshotDataOrNone
        """
        if not self._connected:
            await self.connect()
        
        if not self.redis_client:
            return None
        
        try:
            snapshot_key = self._get_snapshot_key(channel)
            snapshot_data = await self.redis_client.hgetall(snapshot_key)
            
            if snapshot_data:
                logger.debug(f"SnapshotAlreadyGet: {channel} -> {snapshot_data}")
                return snapshot_data
            else:
                logger.debug(f"Snapshotdoes not exist: {channel}")
                return None
                
        except Exception as e:
            logger.error(f"GetSnapshotFailed: {e}")
            return None
    
    async def delete_snapshot(self, channel: str) -> bool:
        """
        DeleteProgressSnapshot
        
        Args:
            channel: ChannelName
            
        Returns:
            WhetherDeleteSuccess
        """
        if not self._connected:
            await self.connect()
        
        if not self.redis_client:
            return False
        
        try:
            snapshot_key = self._get_snapshot_key(channel)
            result = await self.redis_client.delete(snapshot_key)
            
            if result:
                logger.debug(f"SnapshotAlreadyDelete: {channel}")
            else:
                logger.debug(f"Snapshot does not exist, no need to delete: {channel}")
            
            return bool(result)
            
        except Exception as e:
            logger.error(f"DeleteSnapshotFailed: {e}")
            return False
    
    async def cleanup_expired_snapshots(self) -> int:
        """
        CleanupExpired'sSnapshot
        
        Returns:
            Cleanup'sSnapshotCount
        """
        if not self._connected:
            await self.connect()
        
        if not self.redis_client:
            return 0
        
        try:
            # FindAllSnapshotKey
            pattern = "progress:last:*"
            keys = await self.redis_client.keys(pattern)
            
            cleaned_count = 0
            for key in keys:
                # CheckingWhetherExpired
                ttl = await self.redis_client.ttl(key)
                if ttl == -1:  # NoSettingsExpiredTime
                    await self.redis_client.expire(key, 86400)  # Set 24-hour expiration
                elif ttl == -2:  # Keydoes not exist
                    cleaned_count += 1
            
            if cleaned_count > 0:
                logger.info(f"Cleanup {cleaned_count} ExpiredSnapshot")
            
            return cleaned_count
            
        except Exception as e:
            logger.error(f"CleanupExpiredSnapshotFailed: {e}")
            return 0

# GlobalSnapshotServiceInstance
snapshot_service = ProgressSnapshotService()
