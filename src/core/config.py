import os
import json
from pathlib import Path
from datetime import datetime

CONFIG_FILE = "organisateur_config.json"
LOG_FILE = "organisateur_historique.log"
UNDO_FILE = "organisateur_undo.json"
STATS_FILE = "organisateur_stats.json"

EXTENSIONS_EXCLUEES = (
    '.exe', '.bat', '.cmd', '.com', '.msi', '.app', '.dmg',
    '.zip', '.rar', '.7z', '.tar', '.gz', '.iso',
    '.tmp', '.temp', '.cache', '.ini', '.cfg',
    '.lnk', '.shortcut', '.sys', '.dll'
)

CATEGORIES = {
    "cours": {
        "name": "Cours",
        "icon": "📚",
        "color": "#3498db",
        "extensions": ('.docx', '.doc', '.xlsx', '.xls', '.pptx', '.ppt', '.pdf', '.txt', '.odt', '.ods', '.odp'),
        "keywords": []
    },
    "perso": {
        "name": "Personnel",
        "icon": "🖼️",
        "color": "#e74c3c",
        "extensions": ('.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.webp', '.ico',
                       '.mp4', '.mov', '.avi', '.mkv', '.webm', '.flv', '.wmv',
                       '.mp3', '.wav', '.flac', '.aac', '.m4a', '.ogg', '.wma'),
        "keywords": ["photo", "image", "video", "musique", "music"]
    },
    "dev": {
        "name": "Developpement",
        "icon": "💻",
        "color": "#2ecc71",
        "extensions": ('.py', '.js', '.java', '.cpp', '.c', '.h', '.hpp',
                       '.html', '.css', '.json', '.xml', '.sql', '.rb', '.php',
                       '.go', '.rs', '.ts', '.jsx', '.tsx', '.vue', '.sh', '.bash',
                       '.swift', '.kt', '.scala', '.r', '.m', '.cs', '.vb'),
        "keywords": ["import ", "function ", "class ", "const ", "def ", "var ", "let "]
    },
    "modding": {
        "name": "Modding",
        "icon": "🎮",
        "color": "#9b59b6",
        "extensions": ('.jar', '.mod', '.nbt', '.schematic', '.structure',
                       '.mca', '.dat', '.mcfunction', '.mcmeta', '.pak', '.rpf'),
        "keywords": ["minecraft", "modding", "mod", "mcfunction", ".nbt", "forge", "fabric"]
    },
    "archives": {
        "name": "Archives",
        "icon": "📦",
        "color": "#f39c12",
        "extensions": ('.zip', '.rar', '.7z', '.tar', '.gz', '.bz2', '.xz'),
        "keywords": []
    },
    "divers": {
        "name": "Divers",
        "icon": "📁",
        "color": "#95a5a6",
        "extensions": (),
        "keywords": []
    }
}

MATIERES_GPME = {
    "Culture Generale et Expression": {
        "keywords": ["culture", "expression", "generale", "cge", "français", "francais"],
        "color": "#e74c3c"
    },
    "Langue Vivante": {
        "keywords": ["anglais", "espagnol", "allemand", "lv", "english", "spanish", "german"],
        "color": "#3498db"
    },
    "CEJM": {
        "keywords": ["economie", "droit", "juridique", "management", "cejm", "eco"],
        "color": "#2ecc71"
    },
    "Gestion PME": {
        "keywords": ["gpme", "gestion", "pme", "strategie", "diagnostic", "analyse"],
        "color": "#9b59b6"
    },
    "Relation Clients Fournisseurs": {
        "keywords": ["client", "fournisseur", "relation", "prospection", "vente", "rcf", "commercial"],
        "color": "#f39c12"
    },
    "Ressources Humaines": {
        "keywords": ["rh", "ressources", "humaines", "personnel", "paie", "recrutement", "formation"],
        "color": "#1abc9c"
    },
    "Comptabilite Finance": {
        "keywords": ["compta", "financier", "actif", "budget", "bilan", "tresor", "comptabilite"],
        "color": "#e67e22"
    },
    "Projet Numerique": {
        "keywords": ["projet", "veille", "numerique", "digital", "informatique", "tic"],
        "color": "#34495e"
    }
}

class ConfigManager:
    _instance = None
    _config = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load()
        return cls._instance
    
    def _load(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                    self._config = json.load(f)
            except:
                self._config = self._default_config()
        else:
            self._config = self._default_config()
    
    def _default_config(self):
        return {
            "source_dirs": [str(Path.home() / "Downloads")],
            "theme": "dark",
            "auto_organize": False,
            "auto_organize_interval": 60,
            "show_notifications": True,
            "move_to_trash": True,
            "detect_duplicates": True,
            "custom_rules": [],
            "last_organized": None,
            "total_files_organized": 0
        }
    
    def get(self, key, default=None):
        return self._config.get(key, default)
    
    def set(self, key, value):
        self._config[key] = value
        self.save()
    
    def save(self):
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(self._config, f, indent=4, ensure_ascii=False)
    
    @property
    def config(self):
        return self._config


class StatsManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load()
        return cls._instance
    
    def _load(self):
        if os.path.exists(STATS_FILE):
            try:
                with open(STATS_FILE, 'r', encoding='utf-8') as f:
                    self._stats = json.load(f)
            except:
                self._stats = self._default_stats()
        else:
            self._stats = self._default_stats()
    
    def _default_stats(self):
        return {
            "total_organized": 0,
            "by_category": {},
            "by_date": {},
            "duplicates_found": 0,
            "space_saved": 0,
            "last_session": None
        }
    
    def increment(self, category):
        self._stats["total_organized"] += 1
        if category not in self._stats["by_category"]:
            self._stats["by_category"][category] = 0
        self._stats["by_category"][category] += 1
        
        today = datetime.now().strftime("%Y-%m-%d")
        if today not in self._stats["by_date"]:
            self._stats["by_date"][today] = 0
        self._stats["by_date"][today] += 1
        
        self.save()
    
    def add_duplicate(self, size=0):
        self._stats["duplicates_found"] += 1
        self._stats["space_saved"] += size
        self.save()
    
    def save(self):
        self._stats["last_session"] = datetime.now().isoformat()
        with open(STATS_FILE, 'w', encoding='utf-8') as f:
            json.dump(self._stats, f, indent=4, ensure_ascii=False)
    
    @property
    def stats(self):
        return self._stats
