import os
import shutil
from datetime import datetime
from .config import ConfigManager, StatsManager, CATEGORIES, MATIERES_GPME, EXTENSIONS_EXCLUEES
from .logger import Logger
from .undo import UndoManager
from ..utils.helpers import read_file_content, get_file_hash, format_size

class Organisateur:
    def __init__(self, source_dir=None):
        self.config = ConfigManager()
        self.stats = StatsManager()
        self.undo = UndoManager()
        
        if source_dir:
            self.source_dir = source_dir
        else:
            dirs = self.config.get("source_dirs", [])
            self.source_dir = dirs[0] if dirs else os.path.expanduser("~/Downloads")
        
        self.files_organized = 0
        self.files_ignored = 0
        self.preview = []
        self.duplicates = []
        self.progress_callback = None
        self.categories_folders = ["Cours", "Personnel", "Developpement", "Modding", "Archives", "Divers"]
    
    def set_progress_callback(self, callback):
        self.progress_callback = callback
    
    def _update_progress(self, current, total, message=""):
        if self.progress_callback:
            self.progress_callback(current, total, message)
    
    def create_folders(self):
        created = []
        
        for cat_id, cat_info in CATEGORIES.items():
            folder_name = cat_info["name"]
            path = os.path.join(self.source_dir, folder_name)
            if not os.path.exists(path):
                os.makedirs(path)
                created.append(folder_name)
                Logger.info(f"Dossier cree: {folder_name}")
        
        cours_path = os.path.join(self.source_dir, "Cours")
        if os.path.exists(cours_path):
            for matiere in MATIERES_GPME.keys():
                matiere_path = os.path.join(cours_path, matiere)
                if not os.path.exists(matiere_path):
                    os.makedirs(matiere_path)
        
        return created
    
    def detect_category(self, filename, filepath=None):
        ext = os.path.splitext(filename)[1].lower()
        filename_lower = filename.lower()
        
        if ext in EXTENSIONS_EXCLUEES:
            return None, "EXCLU", None
        
        content = ""
        if filepath and os.path.exists(filepath):
            content = read_file_content(filepath)
        
        for cat_id, cat_info in CATEGORIES.items():
            if cat_id == "divers":
                continue
            
            if ext in cat_info.get("extensions", ()):
                if cat_id == "cours":
                    for matiere, matiere_info in MATIERES_GPME.items():
                        for keyword in matiere_info["keywords"]:
                            if keyword in filename_lower or keyword in content:
                                dest_path = os.path.join(self.source_dir, "Cours", matiere)
                                return dest_path, "COURS", matiere
                    dest_path = os.path.join(self.source_dir, "Cours")
                    return dest_path, "COURS", None
                else:
                    dest_path = os.path.join(self.source_dir, cat_info["name"])
                    return dest_path, cat_id.upper(), None
            
            for keyword in cat_info.get("keywords", []):
                if keyword in filename_lower or keyword in content:
                    dest_path = os.path.join(self.source_dir, cat_info["name"])
                    return dest_path, cat_id.upper(), None
        
        return os.path.join(self.source_dir, "Divers"), "DIVERS", None
    
    def generate_preview(self):
        self.preview = []
        
        if not os.path.exists(self.source_dir):
            Logger.error(f"Dossier introuvable: {self.source_dir}")
            return self.preview
        
        items = []
        for item in os.listdir(self.source_dir):
            if item in self.categories_folders:
                continue
            source_path = os.path.join(self.source_dir, item)
            if os.path.isfile(source_path):
                items.append((item, source_path))
        
        total = len(items)
        for idx, (item, source_path) in enumerate(items):
            self._update_progress(idx + 1, total, f"Analyse: {item[:30]}...")
            
            destination, category, matiere = self.detect_category(item, source_path)
            
            try:
                size = os.path.getsize(source_path)
                size_str = format_size(size)
            except:
                size = 0
                size_str = "?"
            
            if category == "EXCLU":
                action = "Ignore"
                dest_folder = "-"
            else:
                dest_folder = os.path.basename(destination) if destination else "?"
                if matiere:
                    dest_folder = f"Cours/{matiere}"
                action = f"Deplacer vers {dest_folder}"
            
            self.preview.append({
                "filename": item,
                "path": source_path,
                "action": action,
                "category": category,
                "destination": destination,
                "matiere": matiere,
                "size": size,
                "size_str": size_str,
                "extension": os.path.splitext(item)[1].lower()
            })
        
        self._update_progress(total, total, "Analyse terminee")
        return self.preview
    
    def find_duplicates(self):
        from ..utils.helpers import detect_duplicates
        self.duplicates = detect_duplicates(self.source_dir, recursive=False)
        Logger.info(f"Doublons trouves: {len(self.duplicates)} groupes")
        return self.duplicates
    
    def organize_files(self, dry_run=False, selected_files=None):
        self.create_folders()
        self.files_organized = 0
        self.files_ignored = 0
        results = []
        
        if selected_files:
            items_to_process = [(os.path.basename(f), f) for f in selected_files]
        else:
            items_to_process = []
            for item in os.listdir(self.source_dir):
                if item in self.categories_folders:
                    continue
                source_path = os.path.join(self.source_dir, item)
                if os.path.isfile(source_path):
                    items_to_process.append((item, source_path))
        
        total = len(items_to_process)
        
        for idx, (filename, source_path) in enumerate(items_to_process):
            self._update_progress(idx + 1, total, f"Traitement: {filename[:30]}...")
            
            destination_dir, category, matiere = self.detect_category(filename, source_path)
            
            if category == "EXCLU":
                self.files_ignored += 1
                Logger.info(f"Ignore: {filename}")
                results.append({
                    "filename": filename,
                    "status": "ignored",
                    "reason": "Extension exclue"
                })
                continue
            
            if destination_dir is None:
                self.files_ignored += 1
                results.append({
                    "filename": filename,
                    "status": "error",
                    "reason": "Categorie non determinee"
                })
                continue
            
            if not os.path.exists(destination_dir):
                os.makedirs(destination_dir)
            
            destination_path = os.path.join(destination_dir, filename)
            
            base, ext = os.path.splitext(filename)
            counter = 1
            while os.path.exists(destination_path):
                new_name = f"{base}_{counter}{ext}"
                destination_path = os.path.join(destination_dir, new_name)
                counter += 1
            
            if not dry_run:
                try:
                    shutil.move(source_path, destination_path)
                    self.undo.add_action(source_path, destination_path, "move")
                    self.stats.increment(category.lower())
                    self.files_organized += 1
                    Logger.success(f"Deplace: {filename} -> {os.path.basename(destination_dir)}")
                    results.append({
                        "filename": filename,
                        "status": "success",
                        "destination": destination_path,
                        "category": category
                    })
                except Exception as e:
                    self.files_ignored += 1
                    Logger.error(f"Erreur: {filename} - {str(e)}")
                    results.append({
                        "filename": filename,
                        "status": "error",
                        "reason": str(e)
                    })
            else:
                results.append({
                    "filename": filename,
                    "status": "preview",
                    "destination": destination_path,
                    "category": category
                })
        
        self._update_progress(total, total, "Organisation terminee")
        
        self.config.set("last_organized", datetime.now().isoformat())
        total_organized = self.config.get("total_files_organized", 0) + self.files_organized
        self.config.set("total_files_organized", total_organized)
        
        return results
    
    def undo_last(self):
        return self.undo.undo_last()
    
    def get_statistics(self):
        return {
            "total_organized": self.stats.stats.get("total_organized", 0),
            "by_category": self.stats.stats.get("by_category", {}),
            "by_date": self.stats.stats.get("by_date", {}),
            "duplicates_found": self.stats.stats.get("duplicates_found", 0),
            "space_saved": self.stats.stats.get("space_saved", 0),
            "last_session": self.stats.stats.get("last_session")
        }
