import os
from utils.logger import get_logger

logger = get_logger(__name__)

def scan_directory(directory, exclusions=None):
    if exclusions is None:
        exclusions = {"folders": [], "extensions": []}
        
    files_found = []
    
    try:
        for root, dirs, files in os.walk(directory):
            dirs[:] = [d for d in dirs if d not in exclusions.get("folders", [])]
            
            for file in files:
                ext = os.path.splitext(file)[1].lower()
                if ext in exclusions.get("extensions", []):
                    continue
                files_found.append(os.path.join(root, file))
    except Exception as e:
        logger.error(f"Error scanning directory {directory}: {e}")
        
    return files_found
