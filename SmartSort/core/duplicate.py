import os
from utils.logger import get_logger

logger = get_logger(__name__)

def find_duplicates(files):
    size_dict = {}
    for f in files:
        try:
            size = os.path.getsize(f)
            if size in size_dict:
                size_dict[size].append(f)
            else:
                size_dict[size] = [f]
        except Exception as e:
            logger.error(f"Error getting size of {f}: {e}")

    duplicates = []
    for size, paths in size_dict.items():
        if len(paths) > 1:
            name_dict = {}
            for p in paths:
                name = os.path.basename(p)
                if name in name_dict:
                    name_dict[name].append(p)
                else:
                    name_dict[name] = [p]
            
            for name, same_name_paths in name_dict.items():
                if len(same_name_paths) > 1:
                    duplicates.append(same_name_paths)
                    
    return duplicates
