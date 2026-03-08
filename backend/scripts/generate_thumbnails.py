#!/usr/bin/env python3
"""
Generate thumbnails for all projects
"""

import sys
from pathlib import Path

# Add project root directory to Python path
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from backend.core.database import SessionLocal
from backend.models.project import Project
from backend.utils.thumbnail_generator import generate_project_thumbnail
import logging

logger = logging.getLogger(__name__)

def generate_thumbnail_for_project(project_id: str):
    """Generate thumbnail for the specified project"""
    db = SessionLocal()
    try:
        project = db.query(Project).filter(Project.id == project_id).first()

        if not project:
            print(f"Project {project_id} does not exist")
            return False

        if project.thumbnail:
            print(f"Project {project_id} already has a thumbnail, skipping")
            return True

        print(f"Generating thumbnail for project {project_id}...")

        # Find video file
        video_path = None
        if project.video_path:
            video_path = Path(project.video_path)
            if not video_path.exists():
                video_path = None

        if video_path is None:
            # Try finding from project directory
            project_dir = Path(f"data/projects/{project_id}/raw")
            if project_dir.exists():
                for ext in ['.mp4', '.avi', '.mov', '.mkv', '.webm']:
                    video_files = list(project_dir.glob(f"*{ext}"))
                    if video_files:
                        video_path = video_files[0]
                        break

        if video_path is None:
            # Try finding from clip files
            clips_dir = Path(f"data/projects/{project_id}/output/clips")
            if clips_dir.exists():
                clip_files = list(clips_dir.glob("*.mp4"))
                if clip_files:
                    video_path = clip_files[0]

        if video_path is None:
            print(f"No video file found for project {project_id}")
            return False

        # Generate thumbnail
        thumbnail_data = generate_project_thumbnail(project_id, video_path)

        if thumbnail_data:
            project.thumbnail = thumbnail_data
            db.commit()
            print(f"Thumbnail generated successfully for project {project_id}")
            return True
        else:
            print(f"Failed to generate thumbnail for project {project_id}")
            return False

    except Exception as e:
        print(f"Error generating thumbnail for project {project_id}: {e}")
        return False
    finally:
        db.close()

def generate_all_thumbnails():
    """Generate thumbnails for all projects"""
    db = SessionLocal()
    try:
        # Find all projects without thumbnails
        projects = db.query(Project).filter(Project.thumbnail.is_(None)).all()

        if not projects:
            print("All projects already have thumbnails")
            return True

        print(f"Found {len(projects)} projects needing thumbnail generation")

        success_count = 0
        for project in projects:
            if generate_thumbnail_for_project(project.id):
                success_count += 1

        print(f"Done! Successfully generated thumbnails for {success_count}/{len(projects)} projects")
        return True

    except Exception as e:
        print(f"Error generating thumbnails: {e}")
        return False
    finally:
        db.close()

def main():
    """Main function"""
    if len(sys.argv) > 1:
        project_id = sys.argv[1]
        print(f"Generating thumbnail for project {project_id}...")
        if generate_thumbnail_for_project(project_id):
            print("Thumbnail generated successfully!")
        else:
            print("Thumbnail generation failed")
            sys.exit(1)
    else:
        print("Generating thumbnails for all projects...")
        if generate_all_thumbnails():
            print("All thumbnails generated successfully!")
        else:
            print("Thumbnail generation failed")
            sys.exit(1)

if __name__ == "__main__":
    main()
