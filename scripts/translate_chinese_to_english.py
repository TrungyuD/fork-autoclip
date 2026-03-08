#!/usr/bin/env python3
"""
Batch translate Chinese text in source files to English.
Handles comments, docstrings, log messages, UI strings, error messages.
Uses line-by-line translation with a comprehensive dictionary.
"""

import re
import os
import sys

# Comprehensive Chinese → English translation dictionary
# Sorted by length (longest first) to avoid partial matches
TRANSLATIONS = {
    # Category names
    "Knowledge/Science": "Knowledge/Science",
    "Business/Finance": "Business/Finance",
    "Opinion/Commentary": "Opinion/Commentary",
    "Experience Sharing": "Experience Sharing",
    "Speech/Talk Show": "Speech/Talk Show",
    "Content Review": "Content Review",
    "Entertainment": "Entertainment",
    "Entertainment/Variety": "Entertainment/Variety",
    "Default": "Default",

    # Pipeline steps
    "Outline Extraction": "Outline Extraction",
    "Timeline Location": "Timeline Location",
    "Content Scoring": "Content Scoring",
    "Title Generation": "Title Generation",
    "Topic Clustering": "Topic Clustering",
    "Video Cutting": "Video Cutting",
    "Video Generation": "Video Generation",
    "Video Clipping": "Video Clipping",
    "Material Preparation": "Material Preparation",
    "Subtitle Processing": "Subtitle Processing",
    "Content Analysis": "Content Analysis",
    "Highlight Detection": "Highlight Detection",
    "Video Export": "Video Export",
    "Processing Complete": "Processing Complete",

    # Status
    "Processing": "Processing",
    "Completed": "Completed",
    "Pending": "Pending",
    "Failed": "Failed",
    "Success": "Success",
    "Running": "Running",
    "Cancelled": "Cancelled",
    "Unknown": "Unknown",
    "Paused": "Paused",
    "etc待Starting processing": "Waiting to start processing",
    "Downloading": "Downloading",
    "Importing": "Importing",
    "Uploading": "Uploading",

    # UI elements
    "In Development": "In Development",
    "Just now": "Just now",
    "minutes ago": "minutes ago",
    "hours ago": "hours ago",
    "days ago": "days ago",
    "AI Recommended": "AI Recommended",
    "Manually Created": "Manually Created",
    " clips": " clips",
    "Confirm": "Confirm",
    "Cancel": "Cancel",
    "Delete": "Delete",
    "Edit": "Edit",
    "Save": "Save",
    "Loading": "Loading",
    "Submit": "Submit",
    "Disable": "Close",
    "Back": "Back",
    "Next": "Next",
    "Previous": "Previous",
    "Select All": "Select All",
    "Search": "Search",
    "Filter": "Filter",
    "Sort": "Sort",
    "Refresh": "Refresh",
    "Retry": "Retry",
    "Export": "Export",
    "Import": "Import",
    "Upload": "Upload",
    "Download": "Download",
    "Preview": "Preview",
    "Details": "Details",
    "Settings": "Settings",
    "Create": "Create",
    "New": "New",
    "Add": "Add",
    "Remove": "Remove",
    "Update": "Update",
    "Copy": "Copy",
    "Paste": "Paste",
    "Select": "Select",
    "Action": "Action",
    "Status": "Status",
    "Type": "Type",
    "Name": "Name",
    "Description": "Description",
    "Note": "Note",
    "Tags": "Tags",
    "Category": "Category",

    # Bilibili related
    "Log in to Bilibili": "Log in to Bilibili",
    "Bilibili": "Bilibili",
    "Bilibili": "Bilibili",
    "Danmaku": "Danmaku",
    "Upload": "Upload",
    "Submission": "Submission",
    "Partition": "Partition",
    "Play": "Play",
    "Like": "Like",
    "Favorite": "Favorite",
    "Share": "Share",
    "Comment": "Comment",
    "Follow": "Follow",
    "Followers": "Followers",
    "Feed": "Feed",
    "Account": "Account",
    "Cookie": "Cookie",
    "Healthy": "Healthy",
    "Unhealthy": "Unhealthy",
    "Expired": "Expired",

    # Bilibili partitions
    "Animation": "Animation",
    "Anime": "Anime",
    "Chinese Animation": "Chinese Animation",
    "Music": "Music",
    "Dance": "Dance",
    "Gaming": "Gaming",
    "Knowledge": "Knowledge",
    "Technology": "Technology",
    "Sports": "Sports",
    "Automotive": "Automotive",
    "Lifestyle": "Lifestyle",
    "Food": "Food",
    "Animals": "Animals",
    "Remix": "Remix",
    "Fashion": "Fashion",
    "News": "News",
    "Entertainment": "Entertainment",
    "Film & TV": "Film & TV",
    "Documentary": "Documentary",
    "Movies": "Movies",
    "TV Series": "TV Series",
    "Variety Show": "Variety Show",

    # Common phrases in logs/errors
    "Starting": "Starting",
    "Completed": "Completed",
    "Error": "Error",
    "Warning": "Warning",
    "Info": "Info",
    "Debug": "Debug",
    "Initializing": "Initializing",
    "Configuration": "Configuration",
    "Database": "Database",
    "Service": "Service",
    "Task": "Task",
    "Project": "Project",
    "File": "File",
    "Directory": "Directory",
    "Path": "Path",
    "Connection": "Connection",
    "Disconnected": "Disconnected",
    "Timeout": "Timeout",
    "Reconnecting": "Reconnecting",
    "Starting": "Starting",
    "Stopping": "Stopping",
    "Restarting": "Restarting",
    "Checking": "Checking",
    "Cleanup": "Cleanup",
    "Backup": "Backup",
    "Restore": "Restore",
    "Migration": "Migration",
    "Sync": "Sync",
    "Send": "Send",
    "Receive": "Receive",
    "Parse": "Parse",
    "Validate": "Validate",
    "Authorization": "Authorization",
    "Authentication": "Authentication",
    "Encryption": "Encryption",
    "Decryption": "Decryption",
    "Cache": "Cache",
    "Queue": "Queue",
    "Message": "Message",
    "Notification": "Notification",
    "Log": "Log",
    "Monitor": "Monitor",
    "Statistics": "Statistics",
    "Report": "Report",
    "Progress": "Progress",
    "Percentage": "Percentage",
    "Total": "Total",
    "Current": "Current",
    "Remaining": "Remaining",
    "Used": "Used",
    "Available": "Available",
    "Maximum": "Maximum",
    "Minimum": "Minimum",
    "Average": "Average",

    # Common words in docstrings/comments
    "Video": "Video",
    "Audio": "Audio",
    "Image": "Image",
    "Subtitle": "Subtitle",
    "Subtitle file": "Subtitle file",
    "Timeline": "Timeline",
    "Timestamp": "Timestamp",
    "Time point": "Time point",
    "Segment": "Segment",
    "Clip": "Clip",
    "Collection": "Collection",
    "Title": "Title",
    "Cover": "Cover",
    "Thumbnail": "Thumbnail",
    "Introduction": "Introduction",
    "Keywords": "Keywords",
    "Topic": "Topic",
    "Score": "Score",
    "Recommendation": "Recommendation",
    "Highlight": "Highlight",
    "Original": "Original",
    "Output": "Output",
    "Input": "Input",
    "Parameter": "Parameter",
    "Return value": "Return value",
    "Exception": "Exception",
    "Process": "Process",
    "Convert": "Convert",
    "Format": "Format",
    "Encoding": "Encoding",
    "Decoding": "Decoding",
    "Compress": "Compress",
    "Decompress": "Decompress",
    "Storage": "Storage",
    "Read": "Read",
    "Write": "Write",
    "Update": "Update",
    "Query": "Query",
    "Get": "Get",
    "Set": "Set",
    "List": "List",
    "Detailed": "Detailed",
    "Brief": "Brief",
    "Batch": "Batch",
    "Single": "Single",
    "All": "All",
    "Partial": "Partial",
    "Temporary": "Temporary",
    "Permanent": "Permanent",
    "Local": "Local",
    "Remote": "Remote",
    "Internal": "Internal",
    "External": "External",
    "Public": "Public",
    "Private": "Private",
    "Optional": "Optional",
    "Required": "Required",
    "Automatic": "Automatic",
    "Manual": "Manual",
    "Async": "Async",
    "Sync": "Sync",
    "Concurrent": "Concurrent",
    "Serial": "Serial",
    "Callback": "Callback",
    "Event": "Event",
    "Hook": "Hook",
    "Middleware": "Middleware",
    "Plugin": "Plugin",
    "Extension": "Extension",
    "Module": "Module",
    "Component": "Component",
    "Interface": "Interface",
    "Implementation": "Implementation",
    "Abstract": "Abstract",
    "Base class": "Base class",
    "Subclass": "Subclass",
    "Instance": "Instance",
    "Object": "Object",
    "Property": "Property",
    "Method": "Method",
    "Function": "Function",
    "Variable": "Variable",
    "Constant": "Constant",
    "Enum": "Enum",
    "Type": "Type",
    "Value": "Value",
    "Key": "Key",
    "Index": "Index",
    "Unique": "Unique",
    "Duplicate": "Duplicate",
    "Empty": "Empty",
    "Non-empty": "Non-empty",
    "Valid": "Valid",
    "Invalid": "Invalid",
    "Exists": "Exists",
    "Does not exist": "Does not exist",
    "Allowed": "Allowed",
    "Forbidden": "Forbidden",
    "Enabled": "Enabled",
    "Disabled": "Disabled",
    "Enable": "Enable",
    "Disable": "Disable",
    "Result": "Result",
    "Response": "Response",
    "Request": "Request",
    "Data": "Data",
    "Content": "Content",
    "Size": "Size",
    "Length": "Length",
    "Width": "Width",
    "Height": "Height",
    "Position": "Position",
    "Offset": "Offset",
    "Range": "Range",
    "Limit": "Limit",
    "Threshold": "Threshold",
    "Priority": "Priority",
    "Weight": "Weight",
    "Ratio": "Ratio",
    "Frequency": "Frequency",
    "Interval": "Interval",
    "Delay": "Delay",
    "Duration": "Duration",
    "Start time": "Start time",
    "End time": "End time",
    "Created at": "Created at",
    "Updated at": "Updated at",
    "Version": "Version",
    "Environment": "Environment",
    "Production": "Production",
    "Development": "Development",
    "Test": "Test",
    "Comment": "Comment",
    "Documentation": "Documentation",
    "Example": "Example",
    "Template": "Template",
    "Tool": "Tool",
    "Script": "Script",
    "Command": "Command",
    "Option": "Option",
    "Help": "Help",
    "Usage": "Usage",
    "Install": "Install",
    "Uninstall": "Uninstall",
    "Build": "Build",
    "Compile": "Compile",
    "Run": "Run",
    "Call": "Call",
    "Execute": "Execute",
    "Application": "Application",
    "System": "System",
    "Platform": "Platform",
    "Framework": "Framework",
    "Library": "Library",
    "Dependency": "Dependency",
    "Package": "Package",
    "User": "User",
    "Admin": "Admin",
    "Permission": "Permission",
    "Role": "Role",
    "Login": "Login",
    "Register": "Register",
    "Logout": "Logout",
    "Password": "Password",
    "Key": "Key",
    "Token": "Token",
    "Session": "Session",
}

# Long phrases that need special handling (full sentence patterns)
PHRASE_TRANSLATIONS = {
    # Pipeline/processing
    "Processing": "Processing",
    "Processing failed": "Processing failed",
    "Processing succeeded": "Processing succeeded",
    "Starting processing": "Starting processing",
    "Reprocessing": "Reprocessing",
    "Stopping processing": "Stopping processing",
    "Skipping processing": "Skipping processing",
    "Downloading": "Downloading",
    "Download failed": "Download failed",
    "Download succeeded": "Download succeeded",
    "Starting download": "Starting download",
    "Uploading": "Uploading",
    "Upload failed": "Upload failed",
    "Upload succeeded": "Upload succeeded",
    "Starting upload": "Starting upload",
    "Importing": "Importing",
    "Import failed": "Import failed",
    "Import succeeded": "Import succeeded",
    "Starting import": "Starting import",
    "Initializing": "Initializing",
    "Initialization failed": "Initialization failed",
    "Initialization succeeded": "Initialization succeeded",
    "Initialization complete": "Initialization complete",
    "Connecting": "Connecting",
    "Connection failed": "Connection failed",
    "Connection succeeded": "Connection succeeded",
    "Disconnecting": "Disconnecting",
    "Cleaning up": "Cleaning up",
    "Cleanup complete": "Cleanup complete",
    "Cleanup failed": "Cleanup failed",
    "Syncing": "Syncing",
    "Sync complete": "Sync complete",
    "Sync failed": "Sync failed",
    "Checking": "Checking",
    "Check complete": "Check complete",
    "Check failed": "Check failed",
    "Generating": "Generating",
    "Generation complete": "Generation complete",
    "Generation failed": "Generation failed",
    "Extracting": "Extracting",
    "Extraction complete": "Extraction complete",
    "Extraction failed": "Extraction failed",
    "Analyzing": "Analyzing",
    "Analysis complete": "Analysis complete",
    "Analysis failed": "Analysis failed",
    "Scoring": "Scoring",
    "Scoring complete": "Scoring complete",
    "Scoring failed": "Scoring failed",
    "Cutting": "Cutting",
    "Cutting complete": "Cutting complete",
    "Cutting failed": "Cutting failed",
    "cannot be empty": "cannot be empty",
    "cannot exceed": "cannot exceed",
    "already exists": "already exists",
    "not found": "not found",
    "cannot access": "cannot access",
    "cannot connect": "cannot connect",
    "cannot create": "cannot create",
    "cannot delete": "cannot delete",
    "cannot update": "cannot update",
    "cannot read": "cannot read",
    "cannot write": "cannot write",
    "no permission": "no permission",
    "invalid parameter": "invalid parameter",
    "format error": "format error",
    "type error": "type error",
    "length exceeded": "length exceeded",
    "Please wait": "Please wait",
    "Please retry": "Please retry",
    "Please enter": "Please enter",
    "Please select": "Please select",
    "Please confirm": "Please confirm",

    # Common log patterns
    "Getting project list": "Getting project list",
    "Getting project details": "Getting project details",
    "Creating project": "Creating project",
    "Deleting project": "Deleting project",
    "Updating project": "Updating project",
    "Getting task status": "Getting task status",
    "Getting clip list": "Getting clip list",
    "Getting collection list": "Getting collection list",
    "Creating collection": "Creating collection",
    "Deleting collection": "Deleting collection",
    "Video processing pipeline": "Video processing pipeline",
    "Task queue": "Task queue",
    "Progress update": "Progress update",
    "WebSocket connection": "WebSocket connection",
    "Health check": "Health check",
    "Data cleanup": "Data cleanup",
    "Scheduled task": "Scheduled task",
    "File storage": "File storage",
    "Cache management": "Cache management",
    "Message push": "Message push",
    "Account management": "Account management",
    "Account health check": "Account health check",
    "Upload queue": "Upload queue",
    "Downloaded from Bilibili": "Downloaded from Bilibili",
    "Downloaded from YouTube": "Downloaded from YouTube",
    "Step": "Step",
    "Phase": "Phase",
    "Step 1": "Step 1",
    "Step 2": "Step 2",
    "Step 3": "Step 3",
    "Step 4": "Step 4",
    "Step 5": "Step 5",
    "Step 6": "Step 6",
    "In the browser": "In the browser",
    "Open browser": "Open browser",
    "Access URL": "Access URL",
    "Copy Cookie": "Copy Cookie",
}


def translate_line(line):
    """Translate Chinese text in a single line to English."""
    # Skip lines that are inside prompt template file references
    # (Chinese filenames like large纲.txt should stay as-is since they're file paths)
    if 'large纲.txt' in line or 'Time point.txt' in line or 'Recommendation理由.txt' in line or 'Title Generation.txt' in line or 'Topic Clustering.txt' in line:
        # Only translate Chinese that's NOT part of the filename
        pass  # Let normal translation handle it, filenames are matched literally

    result = line

    # Apply phrase translations first (longer phrases)
    for cn, en in sorted(PHRASE_TRANSLATIONS.items(), key=lambda x: len(x[0]), reverse=True):
        result = result.replace(cn, en)

    # Apply word translations (shorter words)
    for cn, en in sorted(TRANSLATIONS.items(), key=lambda x: len(x[0]), reverse=True):
        result = result.replace(cn, en)

    return result


def translate_file(filepath):
    """Translate all Chinese text in a file."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # Check if file has Chinese
        if not re.search(r'[\u4e00-\u9fff]', content):
            return 0

        lines = content.split('\n')
        translated_lines = []
        changes = 0

        for line in lines:
            translated = translate_line(line)
            if translated != line:
                changes += 1
            translated_lines.append(translated)

        new_content = '\n'.join(translated_lines)

        # Only write if changes were made
        if new_content != content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            return changes

        return 0
    except Exception as e:
        print(f"  ERROR: {filepath}: {e}")
        return -1


def main():
    """Main function to translate all source files."""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(root)

    # Collect all files to translate
    files_to_translate = []

    # Backend Python files
    for dirpath in ['backend']:
        for root_dir, dirs, files in os.walk(dirpath):
            dirs[:] = [d for d in dirs if d != '__pycache__' and d != '.git']
            for f in files:
                if f.endswith('.py'):
                    files_to_translate.append(os.path.join(root_dir, f))

    # Frontend TS/TSX files
    for dirpath in ['frontend/src']:
        for root_dir, dirs, files in os.walk(dirpath):
            dirs[:] = [d for d in dirs if d != 'node_modules' and d != '.git']
            for f in files:
                if f.endswith(('.ts', '.tsx')):
                    files_to_translate.append(os.path.join(root_dir, f))

    # Shell scripts
    for f in ['start_autoclip.sh', 'stop_autoclip.sh', 'status_autoclip.sh',
              'quick_start.sh', 'docker-entrypoint.sh', 'docker-start.sh',
              'docker-stop.sh', 'docker-status.sh', 'docker-dev-entrypoint.sh']:
        if os.path.exists(f):
            files_to_translate.append(f)

    for dirpath in ['scripts']:
        if os.path.exists(dirpath):
            for f in os.listdir(dirpath):
                if f.endswith('.sh') or f.endswith('.py'):
                    files_to_translate.append(os.path.join(dirpath, f))

    # Root files
    for f in ['init_database.py', 'install_llm_dependencies.py', 'env.example']:
        if os.path.exists(f):
            files_to_translate.append(f)

    print(f"Found {len(files_to_translate)} source files to scan")

    total_changes = 0
    files_changed = 0

    for filepath in sorted(files_to_translate):
        changes = translate_file(filepath)
        if changes > 0:
            print(f"  Translated {changes} lines in {filepath}")
            total_changes += changes
            files_changed += 1
        elif changes < 0:
            print(f"  ERROR processing {filepath}")

    print(f"\nDone! Translated {total_changes} lines across {files_changed} files")

    # Check remaining Chinese
    remaining = 0
    remaining_files = []
    for filepath in sorted(files_to_translate):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            chinese_matches = re.findall(r'[\u4e00-\u9fff]+', content)
            if chinese_matches:
                remaining += len(chinese_matches)
                remaining_files.append((filepath, len(chinese_matches), chinese_matches[:5]))
        except:
            pass

    if remaining > 0:
        print(f"\nRemaining Chinese segments: {remaining} across {len(remaining_files)} files")
        for fp, cnt, samples in remaining_files[:20]:
            print(f"  {fp} ({cnt}): {', '.join(samples[:3])}...")
    else:
        print("\nAll Chinese text has been translated!")


if __name__ == '__main__':
    main()
