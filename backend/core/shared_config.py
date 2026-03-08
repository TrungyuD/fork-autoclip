"""
Configuration file - manages API keys, file paths and other configuration
Supports new configuration management system and backward compatibility
"""
import os
import json
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, field
from pydantic import BaseModel, validator
from enum import Enum

# Video category enumeration
class VideoCategory(str, Enum):
    DEFAULT = "default"
    KNOWLEDGE = "knowledge"
    BUSINESS = "business"
    OPINION = "opinion"
    EXPERIENCE = "experience"
    SPEECH = "speech"
    CONTENT_REVIEW = "content_review"
    ENTERTAINMENT = "entertainment"

# Video category configuration
VIDEO_CATEGORIES_CONFIG = {
    VideoCategory.DEFAULT: {
        "name": "Default",
        "description": "General video content, suitable for most scenarios",
        "icon": "🎬",
        "color": "#4facfe"
    },
    VideoCategory.KNOWLEDGE: {
        "name": "Knowledge/Science",
        "description": "Educational, science, technology sharing and other knowledge content",
        "icon": "📚",
        "color": "#52c41a"
    },
    VideoCategory.BUSINESS: {
        "name": "Business/Finance",
        "description": "Business analysis, financial news, investment and finance, etc.",
        "icon": "💼",
        "color": "#faad14"
    },
    VideoCategory.OPINION: {
        "name": "Opinion/Commentary",
        "description": "Opinion expression, commentary analysis, debate discussion, etc.",
        "icon": "💭",
        "color": "#722ed1"
    },
    VideoCategory.EXPERIENCE: {
        "name": "Experience Sharing",
        "description": "Life experience, skill sharing, practical tips, etc.",
        "icon": "🌟",
        "color": "#13c2c2"
    },
    VideoCategory.SPEECH: {
        "name": "Speech/Talk Show",
        "description": "Speeches, talk shows, interviews and other oral expression content",
        "icon": "🎤",
        "color": "#eb2f96"
    },
    VideoCategory.CONTENT_REVIEW: {
        "name": "Content Review",
        "description": "Film/TV reviews, game commentary, work analysis, etc.",
        "icon": "🎭",
        "color": "#f5222d"
    },
    VideoCategory.ENTERTAINMENT: {
        "name": "Entertainment",
        "description": "Entertainment shows, variety, performances and other light content",
        "icon": "🎪",
        "color": "#fa8c16"
    }
}

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent.parent

# Input file paths
INPUT_DIR = PROJECT_ROOT / "input"
INPUT_VIDEO = INPUT_DIR / "input.mp4"
INPUT_SRT = INPUT_DIR / "input.srt"
INPUT_TXT = INPUT_DIR / "input.txt"

# Output directories
OUTPUT_DIR = PROJECT_ROOT / "data" / "output"
CLIPS_DIR = OUTPUT_DIR / "clips"
COLLECTIONS_DIR = OUTPUT_DIR / "collections"
METADATA_DIR = OUTPUT_DIR / "metadata"

# Prompt file paths
PROMPT_DIR = Path(__file__).parent.parent / "prompt"
PROMPT_FILES = {
    "outline": PROMPT_DIR / "outline.txt",
    "timeline": PROMPT_DIR / "timeline.txt",
    "recommendation": PROMPT_DIR / "recommendation.txt",
    "title": PROMPT_DIR / "title_generation.txt",
    "clustering": PROMPT_DIR / "topic_clustering.txt",
    "collection_title": PROMPT_DIR / "collection_title.txt"
}

# API configuration
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")
MODEL_NAME = "qwen-plus"  # Tongyi Qianwen model name

# Speech recognition configuration
SPEECH_RECOGNITION_METHOD = os.getenv("SPEECH_RECOGNITION_METHOD", "whisper_local")
SPEECH_RECOGNITION_LANGUAGE = os.getenv("SPEECH_RECOGNITION_LANGUAGE", "auto")
SPEECH_RECOGNITION_MODEL = os.getenv("SPEECH_RECOGNITION_MODEL", "base")
SPEECH_RECOGNITION_TIMEOUT = int(os.getenv("SPEECH_RECOGNITION_TIMEOUT", "1000"))

# Processing parameters
CHUNK_SIZE = 5000  # Text chunk size
MIN_SCORE_THRESHOLD = 0.7  # Minimum score threshold
MAX_CLIPS_PER_COLLECTION = 5  # Maximum clips per collection

# Topic extraction control parameters
MIN_TOPIC_DURATION_MINUTES = 2  # Minimum topic duration (minutes)
MAX_TOPIC_DURATION_MINUTES = 12  # Maximum topic duration (minutes)
TARGET_TOPIC_DURATION_MINUTES = 5  # Target topic duration (minutes)
MIN_TOPICS_PER_CHUNK = 3  # Minimum topics per text chunk
MAX_TOPICS_PER_CHUNK = 8  # Maximum topics per text chunk

# Ensure output directories exist
for dir_path in [CLIPS_DIR, COLLECTIONS_DIR, METADATA_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# New configuration management system
class Settings(BaseModel):
    """System settings"""
    dashscope_api_key: Optional[str] = ""
    model_name: str = "qwen-plus"
    chunk_size: int = 5000
    min_score_threshold: float = 0.7
    max_clips_per_collection: int = 5
    max_retries: int = 3
    timeout_seconds: int = 30
    # Topic extraction control parameters
    min_topic_duration_minutes: int = 2
    max_topic_duration_minutes: int = 12
    target_topic_duration_minutes: int = 5
    min_topics_per_chunk: int = 3
    max_topics_per_chunk: int = 8
    # Speech recognition configuration
    speech_recognition_method: str = "whisper_local"
    speech_recognition_language: str = "auto"
    speech_recognition_model: str = "base"
    speech_recognition_timeout: int = 1000
    # Bilibili upload configuration (bilitool related features removed)
    # bilibili_auto_upload: bool = False
    # bilibili_default_tid: int = 21  # Default category: daily
    # bilibili_max_concurrent_uploads: int = 3
    # bilibili_upload_timeout_minutes: int = 30
    # bilibili_auto_generate_tags: bool = True
    # bilibili_tag_limit: int = 12

    @validator('min_score_threshold')
    def validate_score_threshold(cls, v):
        if not 0 <= v <= 1:
            raise ValueError('Score threshold must be between 0 and 1')
        return v

    @validator('chunk_size')
    def validate_chunk_size(cls, v):
        if v <= 0:
            raise ValueError('Chunk size must be greater than 0')
        return v

@dataclass
class APIConfig:
    """API configuration"""
    model_name: str = "qwen-plus"
    api_key: Optional[str] = None
    base_url: str = "https://dashscope.aliyuncs.com"
    max_tokens: int = 4096

@dataclass
class ProcessingConfig:
    """Processing configuration"""
    chunk_size: int = 5000
    min_score_threshold: float = 0.7
    max_clips_per_collection: int = 5
    max_retries: int = 3
    timeout_seconds: int = 30

# @dataclass
# class BilibiliConfig:
#     """Bilibili upload configuration (bilitool related features removed)"""
#     auto_upload: bool = False
#     default_tid: int = 21  # Default category: daily
#     max_concurrent_uploads: int = 3
#     upload_timeout_minutes: int = 30
#     auto_generate_tags: bool = True
#     tag_limit: int = 12

@dataclass
class PathConfig:
    """Path configuration"""
    project_root: Path = field(default_factory=lambda: PROJECT_ROOT)
    data_dir: Path = field(default_factory=lambda: PROJECT_ROOT / "data")
    uploads_dir: Path = field(default_factory=lambda: PROJECT_ROOT / "uploads")
    output_dir: Path = field(default_factory=lambda: PROJECT_ROOT / "output")
    prompt_dir: Path = field(default_factory=lambda: Path(__file__).parent.parent / "prompt")
    temp_dir: Path = field(default_factory=lambda: PROJECT_ROOT / "temp")

class ConfigManager:
    """Configuration manager"""

    def __init__(self):
        self.settings = Settings()
        self._load_settings()
        self._setup_prompt_files()

    def _load_settings(self):
        """Load settings"""
        # Load from environment variables
        if os.getenv("DASHSCOPE_API_KEY"):
            self.settings.dashscope_api_key = os.getenv("DASHSCOPE_API_KEY")

        # Load from configuration file
        config_file = PROJECT_ROOT / "data" / "settings.json"
        if config_file.exists():
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
                    for key, value in config_data.items():
                        if hasattr(self.settings, key):
                            setattr(self.settings, key, value)
            except Exception as e:
                print(f"Failed to load configuration file: {e}")

    def _setup_prompt_files(self):
        """Set up prompt files"""
        self.prompt_files = PROMPT_FILES.copy()

        # Ensure prompt directory exists
        PROMPT_DIR.mkdir(exist_ok=True)

        # Create default prompt files
        default_prompts = {
            "outline.txt": "Please analyze the following video content and extract main topics and structure:\n\n{content}",
            "timeline.txt": "Please locate specific time ranges for the following topics:\n\n{content}",
            "recommendation.txt": "Please evaluate the quality and recommendation score of the following content:\n\n{content}",
            "title_generation.txt": "Please generate an attractive title for the following content:\n\n{content}",
            "topic_clustering.txt": "Please group the following topics by theme:\n\n{content}"
        }

        for filename, content in default_prompts.items():
            file_path = PROMPT_DIR / filename
            if not file_path.exists():
                try:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(content)
                except Exception as e:
                    print(f"Failed to create prompt file {filename}: {e}")

    def get_api_config(self) -> APIConfig:
        """Get API configuration"""
        return APIConfig(
            model_name=self.settings.model_name,
            api_key=self.settings.dashscope_api_key
        )

    def get_processing_config(self) -> ProcessingConfig:
        """Get processing configuration"""
        return ProcessingConfig(
            chunk_size=self.settings.chunk_size,
            min_score_threshold=self.settings.min_score_threshold,
            max_clips_per_collection=self.settings.max_clips_per_collection,
            max_retries=self.settings.max_retries,
            timeout_seconds=self.settings.timeout_seconds
        )

    def get_path_config(self) -> PathConfig:
        """Get path configuration"""
        return PathConfig()

    # def get_bilibili_config(self) -> BilibiliConfig:
    #     """Get Bilibili upload configuration (bilitool related features removed)"""
    #     return BilibiliConfig(...)

    def ensure_project_directories(self, project_id: str):
        """Ensure project directory structure exists"""
        paths = self.get_project_paths(project_id)

        for path in paths.values():
            if isinstance(path, Path):
                path.mkdir(parents=True, exist_ok=True)

    def get_project_paths(self, project_id: str) -> Dict[str, Path]:
        """Get project path configuration"""
        data_dir = self.get_path_config().data_dir
        projects_dir = data_dir / "projects"
        project_base = projects_dir / project_id

        return {
            "project_base": project_base,
            "input_dir": project_base / "raw",  # Changed to raw directory
            "output_dir": project_base / "output",
            "clips_dir": project_base / "output" / "clips",
            "collections_dir": project_base / "output" / "collections",
            "metadata_dir": project_base / "output" / "metadata",
            "logs_dir": project_base / "logs",
            "temp_dir": project_base / "temp"
        }

    def update_api_key(self, api_key: str):
        """Update API key"""
        self.settings.dashscope_api_key = api_key
        os.environ["DASHSCOPE_API_KEY"] = api_key

        # Save to configuration file
        self._save_settings()

    def update_settings(self, **kwargs):
        """Update settings"""
        for key, value in kwargs.items():
            if hasattr(self.settings, key):
                setattr(self.settings, key, value)

        self._save_settings()

    def _save_settings(self):
        """Save settings to file"""
        config_file = PROJECT_ROOT / "data" / "settings.json"
        config_file.parent.mkdir(exist_ok=True)

        try:
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings.dict(), f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Failed to save configuration file: {e}")

    def export_config(self) -> Dict[str, Any]:
        """Export configuration"""
        return {
            "api_config": {
                "model_name": self.settings.model_name,
                "api_key": self.settings.dashscope_api_key[:8] + "..." if self.settings.dashscope_api_key else None
            },
            "processing_config": {
                "chunk_size": self.settings.chunk_size,
                "min_score_threshold": self.settings.min_score_threshold,
                "max_clips_per_collection": self.settings.max_clips_per_collection,
                "max_retries": self.settings.max_retries,
                "timeout_seconds": self.settings.timeout_seconds
            },
            # "bilibili_config": {...},  # bilitool related features removed
            "paths": {
                "project_root": str(self.get_path_config().project_root),
                "data_dir": str(self.get_path_config().data_dir),
                "uploads_dir": str(self.get_path_config().uploads_dir),
                "output_dir": str(self.get_path_config().output_dir),
                "prompt_dir": str(self.get_path_config().prompt_dir)
            }
        }

# Get prompt files based on video category
def get_prompt_files(video_category: str = VideoCategory.DEFAULT) -> Dict[str, Path]:
    """
    Get corresponding prompt file paths based on video category
    Falls back to default prompt files if category-specific files don't exist
    """
    category_prompt_dir = PROMPT_DIR / video_category
    default_prompt_files = PROMPT_FILES.copy()

    # If category directory exists, try using category-specific prompt files
    if category_prompt_dir.exists():
        category_prompt_files = {}
        for key, default_path in default_prompt_files.items():
            category_file = category_prompt_dir / default_path.name
            if category_file.exists():
                category_prompt_files[key] = category_file
            else:
                # Fall back to default file
                category_prompt_files[key] = default_path
        return category_prompt_files

    # If category directory doesn't exist, return default prompt files
    return default_prompt_files

# Create global configuration manager instance
config_manager = ConfigManager()

def get_legacy_config() -> Dict[str, Any]:
    """Get backward-compatible configuration"""
    return {
        'PROJECT_ROOT': PROJECT_ROOT,
        'INPUT_DIR': INPUT_DIR,
        'INPUT_VIDEO': INPUT_VIDEO,
        'INPUT_SRT': INPUT_SRT,
        'INPUT_TXT': INPUT_TXT,
        'OUTPUT_DIR': OUTPUT_DIR,
        'CLIPS_DIR': CLIPS_DIR,
        'COLLECTIONS_DIR': COLLECTIONS_DIR,
        'METADATA_DIR': METADATA_DIR,
        'PROMPT_DIR': PROMPT_DIR,
        'PROMPT_FILES': PROMPT_FILES,
        'DASHSCOPE_API_KEY': DASHSCOPE_API_KEY,
        'MODEL_NAME': MODEL_NAME,
        'CHUNK_SIZE': CHUNK_SIZE,
        'MIN_SCORE_THRESHOLD': MIN_SCORE_THRESHOLD,
        'MAX_CLIPS_PER_COLLECTION': MAX_CLIPS_PER_COLLECTION,
        'MIN_TOPIC_DURATION_MINUTES': MIN_TOPIC_DURATION_MINUTES,
        'MAX_TOPIC_DURATION_MINUTES': MAX_TOPIC_DURATION_MINUTES,
        'TARGET_TOPIC_DURATION_MINUTES': TARGET_TOPIC_DURATION_MINUTES,
        'MIN_TOPICS_PER_CHUNK': MIN_TOPICS_PER_CHUNK,
        'MAX_TOPICS_PER_CHUNK': MAX_TOPICS_PER_CHUNK
    }
