"""
Simplified Pipeline Adapter - Integrated with the new Progress System
"""

import logging
from typing import Dict, Any, Optional, Callable
from pathlib import Path

from backend.services.simple_progress import emit_progress, clear_progress
from backend.pipeline.step1_outline import run_step1_outline
from backend.pipeline.step2_timeline import run_step2_timeline
from backend.pipeline.step3_scoring import run_step3_scoring
from backend.pipeline.step4_title import run_step4_title
from backend.pipeline.step5_clustering import run_step5_clustering
from backend.pipeline.step6_video import run_step6_video

logger = logging.getLogger(__name__)


class SimplePipelineAdapter:
    """Simplified Pipeline Adapter using the fixed-phase progress system"""

    def __init__(self, project_id: str, task_id: str):
        self.project_id = project_id
        self.task_id = task_id

    async def _generate_subtitle_automatically(self, video_path: str, metadata_dir: Path) -> Path:
        """
        Automatically generate a subtitle file for the given video.

        Args:
            video_path: Path to the video file
            metadata_dir: Directory for metadata output

        Returns:
            Path to the generated SRT file, or None if generation failed
        """
        try:
            logger.info(f"Starting automatic subtitle generation for video: {video_path}")

            # Update progress
            from backend.services.simple_progress import emit_progress
            emit_progress(self.project_id, "SUBTITLE", "Generating subtitles with AI...", subpercent=25)

            # Try using bcut-asr
            try:
                from backend.utils.speech_recognizer import generate_subtitle_for_video
                from pathlib import Path

                video_file_path = Path(video_path)
                if not video_file_path.exists():
                    logger.error(f"Video file does not exist: {video_path}")
                    return None

                # Use bcut-asr to generate subtitles
                logger.info("Trying bcut-asr for subtitle generation")
                output_path = metadata_dir / f"{video_file_path.stem}.srt"
                srt_path = generate_subtitle_for_video(
                    video_file_path,
                    output_path=output_path,
                    method="auto",
                    model="base",
                    language="auto"
                )

                if srt_path and srt_path.exists():
                    logger.info(f"bcut-asr subtitle generation succeeded: {srt_path}")
                    emit_progress(self.project_id, "SUBTITLE", "AI subtitle generation complete", subpercent=40)
                    return srt_path
                else:
                    logger.warning("bcut-asr subtitle generation failed")

            except Exception as e:
                logger.warning(f"bcut-asr subtitle generation failed: {e}")

            # If bcut-asr failed, try Whisper local model
            try:
                logger.info("Trying Whisper local model for subtitle generation")
                output_path = metadata_dir / f"{Path(video_path).stem}.srt"
                srt_path = generate_subtitle_for_video(
                    Path(video_path),
                    output_path=output_path,
                    method="whisper_local",
                    model="base",
                    language="auto"
                )

                if srt_path and srt_path.exists():
                    logger.info(f"Whisper subtitle generation succeeded: {srt_path}")
                    emit_progress(self.project_id, "SUBTITLE", "AI subtitle generation complete", subpercent=40)
                    return srt_path
                else:
                    logger.warning("Whisper subtitle generation failed")

            except Exception as e:
                logger.warning(f"Whisper subtitle generation failed: {e}")

            logger.error("All ASR methods failed")
            return None

        except Exception as e:
            logger.error(f"Error during automatic subtitle generation: {e}")
            return None

    async def process_project_sync(self, input_video_path: str, input_srt_path: str) -> Dict[str, Any]:
        """
        Synchronously process a project using the simplified progress system.

        Args:
            input_video_path: Path to the input video
            input_srt_path: Path to the input SRT file

        Returns:
            Processing result dictionary
        """
        logger.info(f"Starting project processing: {self.project_id}")

        try:
            # Clear previous progress data
            clear_progress(self.project_id)

            # Create required directory structure using the correct path
            from backend.core.path_utils import get_project_directory
            project_dir = get_project_directory(self.project_id)
            metadata_dir = project_dir / "metadata"
            output_dir = project_dir / "output"
            metadata_dir.mkdir(parents=True, exist_ok=True)
            output_dir.mkdir(parents=True, exist_ok=True)
            # Project-specific output subdirectories
            clips_output_dir = output_dir / "clips"
            collections_output_dir = output_dir / "collections"
            clips_output_dir.mkdir(parents=True, exist_ok=True)
            collections_output_dir.mkdir(parents=True, exist_ok=True)

            # Phase 1: Material Preparation
            emit_progress(self.project_id, "INGEST", "Material preparation complete")

            # Phase 2: Subtitle Processing
            emit_progress(self.project_id, "SUBTITLE", "Starting subtitle processing")

            # Step 1: Outline Extraction
            logger.info("Executing Step 1: Outline Extraction")
            if input_srt_path and Path(input_srt_path).exists():
                logger.info(f"Using existing SRT file: {input_srt_path}")
                outlines = run_step1_outline(Path(input_srt_path), metadata_dir=metadata_dir)
            else:
                logger.warning("No SRT file provided, attempting automatic subtitle generation")
                # Try automatic subtitle generation
                srt_path = await self._generate_subtitle_automatically(input_video_path, metadata_dir)
                if srt_path and srt_path.exists():
                    logger.info(f"Automatic subtitle generation succeeded: {srt_path}")
                    outlines = run_step1_outline(srt_path, metadata_dir=metadata_dir)
                else:
                    logger.warning("Automatic subtitle generation failed, creating empty outline")
                    # Create an empty outline file
                    outlines = []
                    outline_file = metadata_dir / "step1_outline.json"
                    import json
                    with open(outline_file, 'w', encoding='utf-8') as f:
                        json.dump(outlines, f, ensure_ascii=False, indent=2)
            emit_progress(self.project_id, "SUBTITLE", "Subtitle processing complete", subpercent=50)

            # Phase 3: Content Analysis
            emit_progress(self.project_id, "ANALYZE", "Starting content analysis")

            # Step 2: Timeline Extraction
            logger.info("Executing Step 2: Timeline Extraction")
            if outlines:  # Only execute subsequent steps when outline data exists
                timeline_data = run_step2_timeline(
                    metadata_dir / "step1_outline.json",
                    metadata_dir=metadata_dir
                )
                emit_progress(self.project_id, "ANALYZE", "Timeline extraction complete", subpercent=50)

                # Step 3: Content Scoring
                logger.info("Executing Step 3: Content Scoring")
                scored_clips = run_step3_scoring(
                    metadata_dir / "step2_timeline.json",
                    metadata_dir=metadata_dir
                )
                emit_progress(self.project_id, "ANALYZE", "Content analysis complete", subpercent=100)
            else:
                logger.warning("No outline data, skipping timeline extraction and content scoring")
                # Create empty timeline and score files
                timeline_file = metadata_dir / "step2_timeline.json"
                scored_file = metadata_dir / "step3_high_score_clips.json"
                import json
                with open(timeline_file, 'w', encoding='utf-8') as f:
                    json.dump([], f, ensure_ascii=False, indent=2)
                with open(scored_file, 'w', encoding='utf-8') as f:
                    json.dump([], f, ensure_ascii=False, indent=2)
                # Initialize empty variables
                timeline_data = []
                scored_clips = []
                emit_progress(self.project_id, "ANALYZE", "Content analysis complete", subpercent=100)

            # Phase 4: Segment Location
            emit_progress(self.project_id, "HIGHLIGHT", "Starting segment location")

            # Step 4: Title Generation
            logger.info("Executing Step 4: Title Generation")
            if outlines:  # Only execute subsequent steps when outline data exists
                titled_clips = run_step4_title(
                    metadata_dir / "step3_high_score_clips.json",
                    metadata_dir=str(metadata_dir)
                )
                emit_progress(self.project_id, "HIGHLIGHT", "Title generation complete", subpercent=40)

                # Step 5: Topic Clustering
                logger.info("Executing Step 5: Topic Clustering")
                collections = run_step5_clustering(
                    metadata_dir / "step4_titles.json",
                    metadata_dir=str(metadata_dir)
                )
                emit_progress(self.project_id, "HIGHLIGHT", "Segment location complete", subpercent=100)

                # Phase 5: Video Export
                emit_progress(self.project_id, "EXPORT", "Starting video export")

                # Step 6: Video Cutting
                logger.info("Executing Step 6: Video Cutting")
                video_result = run_step6_video(
                    metadata_dir / "step4_titles.json",
                    metadata_dir / "step5_collections.json",
                    input_video_path,
                    output_dir=output_dir,
                    clips_dir=str(clips_output_dir),
                    collections_dir=str(collections_output_dir),
                    metadata_dir=str(metadata_dir)
                )
            else:
                logger.warning("No outline data, skipping title generation, topic clustering, and video cutting")
                # Create empty title and collection files
                titles_file = metadata_dir / "step4_titles.json"
                collections_file = metadata_dir / "step5_collections.json"
                import json
                with open(titles_file, 'w', encoding='utf-8') as f:
                    json.dump([], f, ensure_ascii=False, indent=2)
                with open(collections_file, 'w', encoding='utf-8') as f:
                    json.dump([], f, ensure_ascii=False, indent=2)
                # Initialize empty variables
                titled_clips = []
                collections = []
                emit_progress(self.project_id, "HIGHLIGHT", "Segment location complete", subpercent=100)
                emit_progress(self.project_id, "EXPORT", "Starting video export")
                video_result = {"status": "skipped", "message": "No content to process"}
            emit_progress(self.project_id, "EXPORT", "Video export complete", subpercent=100)

            # Phase 6: Processing Complete
            emit_progress(self.project_id, "DONE", "Processing complete")

            # Automatically sync data to the database
            try:
                from backend.services.data_sync_service import DataSyncService
                from backend.core.database import SessionLocal

                db = SessionLocal()
                try:
                    sync_service = DataSyncService(db)
                    sync_result = sync_service.sync_project_from_filesystem(self.project_id, project_dir)
                    if sync_result.get("success"):
                        logger.info(f"Project {self.project_id} data sync succeeded: {sync_result}")
                    else:
                        logger.error(f"Project {self.project_id} data sync failed: {sync_result}")
                finally:
                    db.close()
            except Exception as e:
                logger.error(f"Data sync failed: {e}")

            logger.info(f"Project processing complete: {self.project_id}")
            return {
                "status": "succeeded",
                "project_id": self.project_id,
                "task_id": self.task_id,
                "result": {
                    "outlines": outlines,
                    "timeline": timeline_data,
                    "scored_clips": scored_clips,
                    "titled_clips": titled_clips,
                    "collections": collections,
                    "video_result": video_result
                }
            }

        except Exception as e:
            error_msg = f"Pipeline processing failed: {str(e)}"
            logger.error(error_msg)

            # Send failed status
            emit_progress(self.project_id, "DONE", f"Processing failed: {error_msg}")

            return {
                "status": "failed",
                "project_id": self.project_id,
                "task_id": self.task_id,
                "error": error_msg
            }


def create_simple_pipeline_adapter(project_id: str, task_id: str) -> SimplePipelineAdapter:
    """Create a simplified pipeline adapter instance"""
    return SimplePipelineAdapter(project_id, task_id)
