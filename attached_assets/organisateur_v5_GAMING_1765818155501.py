import os
import shutil
import json
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk
import threading
import subprocess
import platform

# --- Configuration ---
CONFIG_FILE = "organisateur_config.json"
LOG_FILE = "organisateur_historique.log"
UNDO_FILE = "organisateur_undo.json"

# Extensions à exclure
EXTENSIONS_EXCLUEES = (
    '.exe', '.bat', '.cmd', '.com', '.msi', '.app', '.dmg',
    '.zip', '.rar', '.7z', '.tar', '.gz', '.iso',
    '.tmp', '.temp', '.cache', '.ini', '.cfg',
    '.lnk', '.shortcut'
)

EXTENSIONS_COURS = (
    '.docx', '.doc', '.xlsx', '.xls', '.pptx', '.ppt', '.pdf',
    '.txt', '.odt', '.ods', '.odp'
)

EXTENSIONS_PERSO = (
    '.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg',
    '.mp4', '.mov', '.avi', '.mkv', '.webm', '.flv',
    '.mp3', '.wav', '.flac', '.aac', '.m4a', '.ogg'
)

EXTENSIONS_DEV = (
    '.py', '.js', '.java', '.cpp', '.c', '.h', '.hpp',
    '.html', '.css', '.json', '.xml', '.sql', '.rb', '.php',
    '.go', '.rs', '.ts', '.jsx', '.tsx', '.vue', '.sh'
)

EXTENSIONS_MOD = (
    '.jar', '.mod', '.nbt', '.schematic', '.structure',
    '.mca', '.dat', '.mcfunction', '.mcmeta'
)

MATIERES_GPME = {
    "Culture Generale et Expression": ["culture", "expression", "generale", "cge"],
    "Langue Vivante": ["anglais", "espagnol", "allemand", "lv", "english"],
    "CEJM (Eco-Droit-Management)": ["economie", "droit", "juridique", "management", "cejm"],
    "Gestion de la PME": ["gpme", "gestion", "pme", "strategie", "diagnostic"],
    "Relation Clients et Fournisseurs": ["client", "fournisseur", "relation", "prospection", "vente", "rcf"],
    "Ressources Humaines": ["rh", "ressources", "humaines", "personnel", "paie"],
    "Comptabilite et Finance": ["compta", "financier", "actif", "budget", "bilan", "tresor"],
    "Projet et Numerique": ["projet", "veille", "numerique", "digital", "informatique"]
}

# --- Thème Gaming Neon ---
def setup_style():
    """Configure le style gaming neon."""
    style = ttk.Style()
    style.theme_use('clam')
    
    # Couleurs Gaming Neon
    bg_main = "#0a0e27"      # Noir profond
    bg_light = "#16213e"      # Bleu très foncé
    fg_main = "#ffffff"       # Blanc pur
    neon_cyan = "#00d9ff"     # Cyan néon
    neon_pink = "#ff006e"     # Rose néon
    neon_purple = "#b537f2"   # Violet néon
    neon_green = "#00ff41"    # Vert lime néon
    border_neon = "#00d9ff"
    
    # Configure root
    style.configure(".", 
                    background=bg_main,
                    foreground=fg_main,
                    font=("Arial", 10))
    
    # Titre principal
    style.configure("Title.TLabel",
                    background=bg_main,
                    foreground=neon_cyan,
                    font=("Arial", 26, "bold"))
    
    # Labels généraux
    style.configure("TLabel",
                    background=bg_main,
                    foreground=fg_main,
                    font=("Arial", 10))
    
    style.configure("Subtitle.TLabel",
                    background=bg_main,
                    foreground=neon_pink,
                    font=("Arial", 11, "bold"))
    
    # Frames
    style.configure("TFrame", background=bg_main)
    style.configure("Neon.TFrame",
                    background=bg_light,
                    relief="flat",
                    borderwidth=2)
    
    # LabelFrames avec bordures néon
    style.configure("TLabelframe",
                    background=bg_light,
                    foreground=neon_cyan,
                    borderwidth=2,
                    relief="solid")
    
    style.configure("TLabelframe.Label",
                    background=bg_light,
                    foreground=neon_cyan,
                    font=("Arial", 11, "bold"))
    
    # Boutons Gaming
    style.configure("TButton",
                    background=neon_pink,
                    foreground=bg_main,
                    padding=10,
                    font=("Arial", 10, "bold"),
                    borderwidth=2,
                    relief="raised",
                    focuscolor='none')
    
    style.map("TButton",
              background=[("active", neon_cyan), ("pressed", neon_purple)],
              foreground=[("active", bg_main)])
    
    # Checkbutton
    style.configure("TCheckbutton",
                    background=bg_light,
                    foreground=neon_cyan,
                    focuscolor='none',
                    font=("Arial", 10),
                    borderwidth=1,
                    relief="solid")
    
    style.map("TCheckbutton",
              background=[("active", bg_main)],
              foreground=[("active", neon_green)])
    
    # Treeview Gaming
    style.configure("Treeview",
                    background="#1a1a3e",
                    foreground=neon_cyan,
                    fieldbackground="#1a1a3e",
                    bordercolor=border_neon,
                    borderwidth=2,
                    rowheight=30,
                    font=("Arial", 9))
    
    style.configure("Treeview.Heading",
                    background=neon_purple,
                    foreground="#ffffff",
                    font=("Arial", 10, "bold"),
                    borderwidth=2,
                    relief="raised")
    
    style.map("Treeview",
              background=[("selected", neon_pink)],
              foreground=[("selected", bg_main)])
    
    style.map("Treeview.Heading",
              background=[("active", neon_cyan)])
    
    # Scrollbar
    style.configure("Vertical.TScrollbar",
                    background=bg_light,
                    troughcolor=bg_main,
                    bordercolor=border_neon,
                    darkcolor=neon_cyan,
                    lightcolor=neon_purple)

# --- Classes ---

class ConfigManager:
    @staticmethod
    def charger():
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"SOURCE_DIR": str(Path.home() / "Downloads")}
    
    @staticmethod
    def sauvegarder(config):
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=4, ensure_ascii=False)

class Logger:
    @staticmethod
    def ajouter(message, type_action="INFO"):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {type_action}: {message}"
        
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(log_entry + "\n")

class UndoManager:
    def __init__(self):
        self.historique = []
        self.charger()
    
    def charger(self):
        if os.path.exists(UNDO_FILE):
            with open(UNDO_FILE, 'r', encoding='utf-8') as f:
                self.historique = json.load(f)
    
    def sauvegarder(self):
        with open(UNDO_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.historique, f, indent=4, ensure_ascii=False)
    
    def ajouter_deplacement(self, source, destination):
        self.historique.append({
            "source": source,
            "destination": destination,
            "timestamp": datetime.now().isoformat()
        })
        self.sauvegarder()
    
    def annuler_dernier(self):
        if not self.historique:
            return False, "Aucune action à annuler"
        
        derniere_action = self.historique.pop()
        
        try:
            if os.path.exists(derniere_action["destination"]):
                shutil.move(derniere_action["destination"], derniere_action["source"])
                self.sauvegarder()
                Logger.ajouter(f"Annulation : {os.path.basename(derniere_action['source'])}", "UNDO")
                return True, f"✓ Action annulée : {os.path.basename(derniere_action['source'])}"
            else:
                self.sauvegarder()
                return False, "⚠ Le fichier a déjà été supprimé ou déplacé"
        except Exception as e:
            self.historique.append(derniere_action)
            return False, f"✗ Erreur lors de l'annulation : {e}"

class Organisateur:
    def __init__(self, source_dir):
        self.source_dir = source_dir
        self.undo_manager = UndoManager()
        self.fichiers_tries = 0
        self.fichiers_ignores = 0
        self.apercu = []
    
    def creer_dossiers(self):
        dossiers = {
            "Cours": {},
            "Perso": {},
            "Developpement": {},
            "Modding": {},
            "Divers": {}
        }
        
        for matiere in MATIERES_GPME.keys():
            dossiers["Cours"][matiere] = None
        
        created = []
        
        for dossier_principal, sous_dossiers in dossiers.items():
            path = os.path.join(self.source_dir, dossier_principal)
            if not os.path.exists(path):
                os.makedirs(path)
                created.append(dossier_principal)
            
            if sous_dossiers:
                for sous_dossier in sous_dossiers.keys():
                    sous_path = os.path.join(path, sous_dossier)
                    if not os.path.exists(sous_path):
                        os.makedirs(sous_path)
        
        return created
    
    def lire_contenu_fichier(self, filepath, max_bytes=5000):
        try:
            ext = os.path.splitext(filepath)[1].lower()
            
            if ext in ['.txt', '.py', '.js', '.html', '.css', '.json', '.xml']:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    return f.read(max_bytes).lower()
            
            return ""
        except:
            return ""
    
    def detecter_categorie(self, filename, filepath=None):
        ext = os.path.splitext(filename)[1].lower()
        filename_lower = filename.lower()
        
        if ext in EXTENSIONS_EXCLUEES:
            return None, "EXCLU"
        
        contenu = ""
        if filepath:
            contenu = self.lire_contenu_fichier(filepath)
        
        if ext in EXTENSIONS_MOD or any(mot in filename_lower or mot in contenu for mot in ["minecraft", "modding", "mod", "mcfunction", ".nbt"]):
            return os.path.join(self.source_dir, "Modding"), "MODDING"
        
        if ext in EXTENSIONS_DEV or any(mot in contenu for mot in ["import ", "function ", "class ", "const ", "def "]):
            return os.path.join(self.source_dir, "Developpement"), "DEV"
        
        if ext in EXTENSIONS_COURS:
            for matiere, mots_cles in MATIERES_GPME.items():
                for mot in mots_cles:
                    if mot in filename_lower or mot in contenu:
                        return os.path.join(self.source_dir, "Cours", matiere), "COURS"
            return os.path.join(self.source_dir, "Cours", "Non Classé"), "COURS"
        
        if ext in EXTENSIONS_PERSO:
            return os.path.join(self.source_dir, "Perso"), "PERSO"
        
        return os.path.join(self.source_dir, "Divers"), "DIVERS"
    
    def generer_apercu(self):
        self.apercu = []
        
        for item in os.listdir(self.source_dir):
            if item in ["Cours", "Perso", "Developpement", "Modding", "Divers"]:
                continue
            
            source_path = os.path.join(self.source_dir, item)
            
            if os.path.isfile(source_path):
                destination, categorie = self.detecter_categorie(item, source_path)
                
                if categorie == "EXCLU":
                    action = "⊘ IGNORÉ"
                else:
                    dossier = os.path.basename(destination) if destination else "?"
                    action = f"→ {dossier}"
                
                self.apercu.append({
                    "fichier": item,
                    "action": action,
                    "categorie": categorie,
                    "chemin": source_path
                })
        
        return self.apercu
    
    def organiser_fichiers(self, mode_securise=True):
        self.creer_dossiers()
        
        fichiers_traites = []
        
        for item in os.listdir(self.source_dir):
            if item in ["Cours", "Perso", "Developpement", "Modding", "Divers"]:
                continue
            
            source_path = os.path.join(self.source_dir, item)
            
            if os.path.isfile(source_path):
                destination_dir, categorie = self.detecter_categorie(item, source_path)
                
                if categorie == "EXCLU":
                    self.fichiers_ignores += 1
                    Logger.ajouter(f"Fichier exclu : {item}", "EXCLUSION")
                    fichiers_traites.append((item, "EXCLU", None))
                    continue
                
                if destination_dir is None:
                    self.fichiers_ignores += 1
                    Logger.ajouter(f"Impossible de classer : {item}", "ERREUR")
                    fichiers_traites.append((item, "ERREUR", None))
                    continue
                
                if not os.path.exists(destination_dir):
                    os.makedirs(destination_dir)
                
                destination_path = os.path.join(destination_dir, item)
                
                base, ext = os.path.splitext(item)
                compteur = 1
                while os.path.exists(destination_path):
                    new_name = f"{base}_{compteur}{ext}"
                    destination_path = os.path.join(destination_dir, new_name)
                    compteur += 1
                
                try:
                    if not mode_securise:
                        shutil.move(source_path, destination_path)
                        self.undo_manager.ajouter_deplacement(source_path, destination_path)
                        self.fichiers_tries += 1
                        Logger.ajouter(f"Déplacé : {item} → {categorie}", "SUCCES")
                        fichiers_traites.append((item, categorie, os.path.basename(destination_dir)))
                    else:
                        fichiers_traites.append((item, categorie, os.path.basename(destination_dir)))
                
                except Exception as e:
                    self.fichiers_ignores += 1
                    Logger.ajouter(f"Erreur avec {item} : {e}", "ERREUR")
                    fichiers_traites.append((item, "ERREUR", str(e)))
        
        return fichiers_traites

class OrganivateurGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("⚡ ORGANISATEUR GAMING ⚡")
        self.root.geometry("1100x850")
        self.root.configure(bg="#0a0e27")
        self.root.minsize(950, 750)
        
        self.config = ConfigManager.charger()
        self.organisateur = None
        
        self.setup_ui()
    
    def setup_ui(self):
        # Main container
        main_container = ttk.Frame(self.root, style="Neon.TFrame")
        main_container.pack(fill="both", expand=True, padx=12, pady=12)
        
        # Header Gaming
        header = tk.Canvas(main_container, bg="#0a0e27", height=90, highlightthickness=0)
        header.pack(fill="x", pady=(0, 15))
        
        # Titre animé-like
        header.create_text(550, 25, text="⚡ ORGANISATEUR GAMING ⚡", 
                          font=("Arial", 28, "bold"), fill="#00d9ff")
        header.create_text(550, 55, text="BTS GPME Pro Edition • Tri Intelligent Activé", 
                          font=("Arial", 11), fill="#ff006e")
        
        # Ligne de séparation néon
        header.create_line(50, 75, 1050, 75, fill="#00d9ff", width=2)
        
        # Frame dossier
        frame_dossier = ttk.LabelFrame(main_container, text="📂 DOSSIER SOURCE", padding=15)
        frame_dossier.pack(fill="x", pady=(0, 12))
        
        dossier_inner = ttk.Frame(frame_dossier)
        dossier_inner.pack(fill="x")
        
        self.label_dossier = ttk.Label(
            dossier_inner,
            text=self.config["SOURCE_DIR"],
            foreground="#00ff41"
        )
        self.label_dossier.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        btn_parcourir = ttk.Button(
            dossier_inner,
            text="🔍 PARCOURIR",
            command=self.parcourir_dossier
        )
        btn_parcourir.pack(side="right", padx=5)
        
        # Frame options
        frame_options = ttk.LabelFrame(main_container, text="⚙️  PARAMETRES", padding=15)
        frame_options.pack(fill="x", pady=(0, 12))
        
        self.var_mode_securise = tk.BooleanVar(value=True)
        check_securise = ttk.Checkbutton(
            frame_options,
            text="🔒 MODE SÉCURISÉ - Aperçu avant tri",
            variable=self.var_mode_securise
        )
        check_securise.pack(anchor="w")
        
        # Frame actions
        frame_actions = ttk.Frame(main_container)
        frame_actions.pack(fill="x", pady=(0, 12))
        
        boutons = [
            ("👁️ APERÇU", self.afficher_apercu),
            ("▶️ LANCER TRI", self.lancer_tri),
            ("↩️ ANNULER", self.annuler_dernier),
            ("📊 HISTORIQUE", self.voir_historique),
        ]
        
        for text, cmd in boutons:
            btn = ttk.Button(frame_actions, text=text, command=cmd)
            btn.pack(side="left", padx=5, fill="x", expand=True)
        
        # Frame aperçu
        frame_apercu = ttk.LabelFrame(main_container, text="📋 FICHIERS À TRIER • Double-clic = Ouvrir", padding=0)
        frame_apercu.pack(fill="both", expand=True, pady=(0, 12))
        
        # Treeview
        colonnes = ("Fichier", "Action", "Catégorie")
        self.tree = ttk.Treeview(frame_apercu, columns=colonnes, height=12, show="headings")
        
        self.tree.column("Fichier", anchor="w", width=500)
        self.tree.column("Action", anchor="w", width=380)
        self.tree.column("Catégorie", anchor="center", width=130)
        
        self.tree.heading("Fichier", text="📄 FICHIER")
        self.tree.heading("Action", text="🎯 ACTION")
        self.tree.heading("Catégorie", text="🏷️  CATEGORIE")
        
        self.tree.bind("<Double-1>", self.ouvrir_fichier)
        
        scrollbar = ttk.Scrollbar(frame_apercu, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Status bar gaming
        self.status_var = tk.StringVar(value="🟢 PRET • EN ATTENTE...")
        status_bar = tk.Canvas(main_container, bg="#0a0e27", height=40, highlightthickness=0)
        status_bar.pack(fill="x")
        
        status_bar.create_rectangle(0, 0, 1100, 40, fill="#16213e", outline="#00d9ff", width=2)
        self.status_text = status_bar.create_text(15, 20, text="🟢 PRET • EN ATTENTE...",
                                                   font=("Arial", 10, "bold"), fill="#00ff41", anchor="w")
        
        self.status_label = status_bar
    
    def update_status(self, message, color="#00ff41"):
        self.status_label.itemconfig(self.status_text, text=message, fill=color)
        self.status_var.set(message)
    
    def parcourir_dossier(self):
        dossier = filedialog.askdirectory(title="Sélectionnez le dossier à organiser")
        if dossier:
            self.config["SOURCE_DIR"] = dossier
            ConfigManager.sauvegarder(self.config)
            self.label_dossier.configure(text=dossier)
            self.update_status(f"📂 DOSSIER: {os.path.basename(dossier)}")
    
    def afficher_apercu(self):
        try:
            self.organisateur = Organisateur(self.config["SOURCE_DIR"])
            apercu = self.organisateur.generer_apercu()
            
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            for idx, item in enumerate(apercu):
                tag = "even" if idx % 2 == 0 else "odd"
                self.tree.insert("", "end", values=(
                    item["fichier"],
                    item["action"],
                    item["categorie"]
                ), iid=item["chemin"], tags=(tag,))
            
            self.update_status(f"✅ SCAN COMPLET • {len(apercu)} fichier(s) détecté(s)")
        except Exception as e:
            messagebox.showerror("ERREUR", f"Impossible d'accéder au dossier : {e}")
            self.update_status("❌ ERREUR LORS DU SCAN", color="#ff006e")
    
    def ouvrir_fichier(self, event):
        try:
            selection = self.tree.selection()
            if selection:
                filepath = selection[0]
                
                if os.path.exists(filepath):
                    if platform.system() == "Windows":
                        os.startfile(filepath)
                    elif platform.system() == "Darwin":
                        subprocess.Popen(["open", filepath])
                    else:
                        subprocess.Popen(["xdg-open", filepath])
                    
                    self.update_status(f"🔓 OUVERTURE • {os.path.basename(filepath)}", color="#b537f2")
                else:
                    messagebox.showerror("ERREUR", "Le fichier n'existe pas")
        except Exception as e:
            messagebox.showerror("ERREUR", f"Impossible d'ouvrir : {e}")
    
    def lancer_tri(self):
        if not self.organisateur:
            messagebox.showwarning("ATTENTION", "Cliquez d'abord sur '👁️ APERÇU'")
            return
        
        mode_securise = self.var_mode_securise.get()
        
        if mode_securise:
            response = messagebox.askyesno(
                "CONFIRMATION TRI",
                "Mode sécurisé activé.\n\nLes fichiers vont être triés.\n\nContinuer ?"
            )
            if not response:
                self.update_status("⚪ OPERATION ANNULEE")
                return
        
        self.update_status("⏳ TRI EN COURS...", color="#ff006e")
        thread = threading.Thread(target=self._executer_tri)
        thread.start()
    
    def _executer_tri(self):
        fichiers_traites = self.organisateur.organiser_fichiers(mode_securise=False)
        
        message = f"✅ TRI TERMINE !\n\n"
        message += f"📦 Fichiers triés : {self.organisateur.fichiers_tries}\n"
        message += f"⊘ Fichiers ignorés : {self.organisateur.fichiers_ignores}"
        
        self.root.after(0, lambda: messagebox.showinfo("SUCCES", message))
        self.update_status(f"✅ TRI COMPLET • {self.organisateur.fichiers_tries} fichiers triés", color="#00ff41")
        
        self.root.after(0, self.afficher_apercu)
    
    def annuler_dernier(self):
        if not self.organisateur:
            self.organisateur = Organisateur(self.config["SOURCE_DIR"])
        
        success, message = self.organisateur.undo_manager.annuler_dernier()
        messagebox.showinfo("RESULTAT", message)
        self.update_status(message, color="#b537f2" if success else "#ff006e")
        self.afficher_apercu()
    
    def voir_historique(self):
        if os.path.exists(LOG_FILE):
            with open(LOG_FILE, 'r', encoding='utf-8') as f:
                contenu = f.read()
            
            window = tk.Toplevel(self.root)
            window.title("📊 HISTORIQUE OPERATIONS")
            window.geometry("900x650")
            window.configure(bg="#0a0e27")
            
            frame = ttk.Frame(window, style="Neon.TFrame")
            frame.pack(fill="both", expand=True, padx=10, pady=10)
            
            text_widget = tk.Text(
                frame,
                background="#1a1a3e",
                foreground="#00d9ff",
                font=("Courier", 9),
                insertbackground="#ff006e",
                wrap="word"
            )
            text_widget.pack(fill="both", expand=True)
            text_widget.insert("1.0", contenu)
            text_widget.configure(state="disabled")
            
            scrollbar = ttk.Scrollbar(frame, orient="vertical", command=text_widget.yview)
            text_widget.configure(yscroll=scrollbar.set)
            scrollbar.pack(side="right", fill="y")
        else:
            messagebox.showinfo("HISTORIQUE", "📭 Aucun historique disponible")

# --- Exécution ---
if __name__ == "__main__":
    root = tk.Tk()
    setup_style()
    app = OrganivateurGUI(root)
    root.mainloop()