import os
import json
import shutil
from datetime import datetime
from .config import UNDO_FILE
from .logger import Logger

REDO_FILE = "organisateur_redo.json"

class UndoManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load()
        return cls._instance
    
    def _load(self):
        self.history = []
        self.redo_stack = []
        
        if os.path.exists(UNDO_FILE):
            try:
                with open(UNDO_FILE, 'r', encoding='utf-8') as f:
                    self.history = json.load(f)
            except:
                self.history = []
        
        if os.path.exists(REDO_FILE):
            try:
                with open(REDO_FILE, 'r', encoding='utf-8') as f:
                    self.redo_stack = json.load(f)
            except:
                self.redo_stack = []
    
    def save(self):
        try:
            with open(UNDO_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.history[-500:], f, indent=4, ensure_ascii=False)
            
            with open(REDO_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.redo_stack[-100:], f, indent=4, ensure_ascii=False)
        except:
            pass
    
    def add_action(self, source, destination, action_type="move"):
        self.history.append({
            "source": source,
            "destination": destination,
            "type": action_type,
            "timestamp": datetime.now().isoformat(),
            "filename": os.path.basename(source)
        })
        self.redo_stack.clear()
        self.save()
    
    def undo_last(self):
        if not self.history:
            return False, "Aucune action a annuler"
        
        while self.history:
            action = self.history[-1]
            
            if action["type"] != "move":
                self.history.pop()
                self.save()
                continue
            
            if not os.path.exists(action["destination"]):
                self.history.pop()
                self.save()
                return False, f"Le fichier {action['filename']} n'existe plus (action retiree)"
            
            try:
                parent_dir = os.path.dirname(action["source"])
                if not os.path.exists(parent_dir):
                    os.makedirs(parent_dir)
                
                shutil.move(action["destination"], action["source"])
            except Exception as e:
                return False, f"Erreur lors du deplacement: {str(e)}"
            
            self.history.pop()
            self.redo_stack.append(action)
            self.save()
            
            try:
                Logger.info(f"Annulation: {action['filename']} restaure")
            except:
                pass
            
            return True, f"Fichier restaure: {action['filename']}"
        
        return False, "Aucune action annulable trouvee"
    
    def redo_last(self):
        if not self.redo_stack:
            return False, "Aucune action a refaire"
        
        while self.redo_stack:
            action = self.redo_stack[-1]
            
            if action["type"] != "move":
                self.redo_stack.pop()
                self.save()
                continue
            
            if not os.path.exists(action["source"]):
                self.redo_stack.pop()
                self.save()
                return False, f"Le fichier {action['filename']} n'existe plus (action retiree)"
            
            try:
                parent_dir = os.path.dirname(action["destination"])
                if not os.path.exists(parent_dir):
                    os.makedirs(parent_dir)
                
                shutil.move(action["source"], action["destination"])
            except Exception as e:
                return False, f"Erreur lors du deplacement: {str(e)}"
            
            self.redo_stack.pop()
            self.history.append(action)
            self.save()
            
            try:
                Logger.info(f"Refait: {action['filename']} deplace")
            except:
                pass
            
            return True, f"Action refaite: {action['filename']}"
        
        return False, "Aucune action a refaire trouvee"
    
    def undo_multiple(self, count):
        results = []
        for _ in range(min(count, len(self.history))):
            success, message = self.undo_last()
            results.append((success, message))
            if not success:
                break
        return results
    
    def redo_multiple(self, count):
        results = []
        for _ in range(min(count, len(self.redo_stack))):
            success, message = self.redo_last()
            results.append((success, message))
            if not success:
                break
        return results
    
    def get_history(self, limit=50):
        return self.history[-limit:][::-1]
    
    def get_redo_history(self, limit=50):
        return self.redo_stack[-limit:][::-1]
    
    def can_undo(self):
        return len(self.history) > 0
    
    def can_redo(self):
        return len(self.redo_stack) > 0
    
    def clear_history(self):
        self.history = []
        self.redo_stack = []
        self.save()
