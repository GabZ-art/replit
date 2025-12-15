import os
import hashlib
from collections import defaultdict

def format_size(size_bytes):
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"

def get_file_hash(filepath, chunk_size=8192):
    hasher = hashlib.md5()
    try:
        with open(filepath, 'rb') as f:
            while chunk := f.read(chunk_size):
                hasher.update(chunk)
        return hasher.hexdigest()
    except:
        return None

def detect_duplicates(directory, recursive=True):
    size_map = defaultdict(list)
    duplicates = []
    
    if recursive:
        for root, dirs, files in os.walk(directory):
            for filename in files:
                filepath = os.path.join(root, filename)
                try:
                    size = os.path.getsize(filepath)
                    size_map[size].append(filepath)
                except:
                    continue
    else:
        for item in os.listdir(directory):
            filepath = os.path.join(directory, item)
            if os.path.isfile(filepath):
                try:
                    size = os.path.getsize(filepath)
                    size_map[size].append(filepath)
                except:
                    continue
    
    for size, files in size_map.items():
        if len(files) > 1:
            hash_map = defaultdict(list)
            for filepath in files:
                file_hash = get_file_hash(filepath)
                if file_hash:
                    hash_map[file_hash].append(filepath)
            
            for file_hash, hash_files in hash_map.items():
                if len(hash_files) > 1:
                    duplicates.append({
                        "hash": file_hash,
                        "size": size,
                        "files": hash_files
                    })
    
    return duplicates

def get_file_info(filepath):
    try:
        stat = os.stat(filepath)
        return {
            "size": stat.st_size,
            "size_formatted": format_size(stat.st_size),
            "modified": stat.st_mtime,
            "created": stat.st_ctime,
            "extension": os.path.splitext(filepath)[1].lower(),
            "filename": os.path.basename(filepath),
            "directory": os.path.dirname(filepath)
        }
    except:
        return None

def read_file_content(filepath, max_bytes=5000):
    try:
        ext = os.path.splitext(filepath)[1].lower()
        text_extensions = ['.txt', '.py', '.js', '.html', '.css', '.json', '.xml', 
                          '.md', '.rst', '.csv', '.log', '.yaml', '.yml', '.ini',
                          '.cfg', '.sh', '.bash', '.bat', '.ps1']
        
        if ext in text_extensions:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read(max_bytes).lower()
        return ""
    except:
        return ""

def search_files(directory, query, extensions=None, recursive=True):
    results = []
    query_lower = query.lower()
    
    def check_file(filepath, filename):
        if query_lower in filename.lower():
            return True
        content = read_file_content(filepath, max_bytes=10000)
        return query_lower in content
    
    if recursive:
        for root, dirs, files in os.walk(directory):
            for filename in files:
                if extensions and not any(filename.lower().endswith(ext) for ext in extensions):
                    continue
                filepath = os.path.join(root, filename)
                if check_file(filepath, filename):
                    results.append(filepath)
    else:
        for item in os.listdir(directory):
            filepath = os.path.join(directory, item)
            if os.path.isfile(filepath):
                if extensions and not any(item.lower().endswith(ext) for ext in extensions):
                    continue
                if check_file(filepath, item):
                    results.append(filepath)
    
    return results

def count_files_by_category(directory, categories):
    counts = {cat: 0 for cat in categories}
    counts["other"] = 0
    
    for item in os.listdir(directory):
        filepath = os.path.join(directory, item)
        if os.path.isfile(filepath):
            ext = os.path.splitext(item)[1].lower()
            found = False
            for cat_id, cat_info in categories.items():
                if ext in cat_info.get("extensions", ()):
                    counts[cat_id] = counts.get(cat_id, 0) + 1
                    found = True
                    break
            if not found:
                counts["other"] += 1
    
    return counts

def get_directory_size(directory):
    total = 0
    for root, dirs, files in os.walk(directory):
        for filename in files:
            filepath = os.path.join(root, filename)
            try:
                total += os.path.getsize(filepath)
            except:
                continue
    return total
