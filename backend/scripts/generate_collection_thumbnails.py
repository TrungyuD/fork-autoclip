#!/usr/bin/env python3
"""
Generate thumbnails for all collections
"""

import sys
from pathlib import Path

# Add project root directory to Python path
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from backend.core.database import SessionLocal
from backend.models.collection import Collection
import logging

logger = logging.getLogger(__name__)

def generate_collection_thumbnail(collection_id: str, db=None):
    """Generate thumbnail for the specified collection"""
    close_db = False
    if db is None:
        db = SessionLocal()
        close_db = True

    try:
        collection = db.query(Collection).filter(Collection.id == collection_id).first()

        if not collection:
            print(f"Collection {collection_id} does not exist")
            return False

        if collection.thumbnail:
            print(f"Collection {collection_id} already has a thumbnail, skipping")
            return True

        # Find a valid clip file from the collection
        clip_ids = []
        if collection.collection_metadata:
            clip_ids = collection.collection_metadata.get('clip_ids', [])

        thumbnail_generated = False

        if clip_ids:
            from backend.models.clip import Clip
            for clip_id in clip_ids[:3]:  # Try the first 3 clips
                clip = db.query(Clip).filter(Clip.id == clip_id).first()
                if clip and clip.video_path:
                    clip_path = Path(clip.video_path)
                    if clip_path.exists():
                        from backend.utils.thumbnail_generator import generate_project_thumbnail
                        thumbnail_data = generate_project_thumbnail(collection.project_id, clip_path)
                        if thumbnail_data:
                            collection.thumbnail = thumbnail_data
                            db.commit()
                            print(f"Collection {collection_id} thumbnail generated successfully")
                            thumbnail_generated = True
                            break

        if not thumbnail_generated:
            # Try generating from the collection video file
            if collection.export_path:
                export_path = Path(collection.export_path)
                if export_path.exists():
                    from backend.utils.thumbnail_generator import generate_project_thumbnail
                    thumbnail_data = generate_project_thumbnail(collection.project_id, export_path)
                    if thumbnail_data:
                        collection.thumbnail = thumbnail_data
                        db.commit()
                        print(f"Collection {collection_id} thumbnail generated from export file")
                        thumbnail_generated = True

        if not thumbnail_generated:
            print(f"Could not generate thumbnail for collection {collection_id}: no valid video files found")

        return thumbnail_generated

    except Exception as e:
        print(f"Error generating thumbnail for collection {collection_id}: {e}")
        return False
    finally:
        if close_db:
            db.close()

def generate_all_collection_thumbnails():
    """Generate thumbnails for all collections"""
    db = SessionLocal()
    try:
        # Find all collections without thumbnails
        collections = db.query(Collection).filter(Collection.thumbnail.is_(None)).all()

        if not collections:
            print("All collections already have thumbnails")
            return True

        print(f"Found {len(collections)} collections needing thumbnail generation")

        success_count = 0
        for collection in collections:
            if generate_collection_thumbnail(collection.id, db):
                success_count += 1

        print(f"Done! Successfully generated thumbnails for {success_count}/{len(collections)} collections")
        return True

    except Exception as e:
        print(f"Error generating collection thumbnails: {e}")
        return False
    finally:
        db.close()

def main():
    """Main function"""
    if len(sys.argv) > 1:
        collection_id = sys.argv[1]
        print(f"Generating thumbnail for collection {collection_id}...")
        if generate_collection_thumbnail(collection_id):
            print("Thumbnail generated successfully!")
        else:
            print("Thumbnail generation failed")
            sys.exit(1)
    else:
        print("Generating thumbnails for all collections...")
        if generate_all_collection_thumbnails():
            print("All collection thumbnails generated successfully!")
        else:
            print("Thumbnail generation failed")
            sys.exit(1)

if __name__ == "__main__":
    main()
