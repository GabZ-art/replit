import os
import json
import shutil
from datetime import datetime
from .config import UNDO_FILE
from .logger import Logger

class UndoManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load()
        return cls._instance
    
    def _load(self):
        self.history = []
        if os.path.exists(UNDO_FILE):
            try:
                with open(UNDO_FILE, 'r', encoding='utf-8') as f:
                    self.history = json.load(f)
            except:
                self.history = []
    
    def save(self):
        with open(UNDO_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.history[-500:], f, indent=4, ensure_ascii=False)
    
    def add_action(self, source, destination, action_type="move"):
        self.history.append({
            "source": source,
            "destination": destination,
            "type": action_type,
            "timestamp": datetime.now().isoformat(),
            "filename": os.path.basename(source)
        })
        self.save()
    
    def undo_last(self):
        if not self.history:
            return False, "Aucune action a annuler"
        
        action = self.history.pop()
        
        try:
            if action["type"] == "move":
                if os.path.exists(action["destination"]):
                    parent_dir = os.path.dirname(action["source"])
                    if not os.path.exists(parent_dir):
                        os.makedirs(parent_dir)
                    shutil.move(action["destination"], action["source"])
                    Logger.info(f"Annulation: {action['filename']} restaure")
                    self.save()
                    return True, f"Fichier restaure: {action['filename']}"
                else:
                    self.save()
                    return False, "Le fichier n'existe plus"
            elif action["type"] == "delete":
                return False, "Impossible de restaurer un fichier supprime"
        except Exception as e:
            self.history.append(action)
            return False, f"Erreur: {str(e)}"
        
        self.save()
        return False, "Action inconnue"
    
    def undo_multiple(self, count):
        results = []
        for _ in range(min(count, len(self.history))):
            success, message = self.undo_last()
            results.append((success, message))
        return results
    
    def get_history(self, limit=50):
        return self.history[-limit:][::-1]
    
    def clear_history(self):
        self.history = []
        self.save()
