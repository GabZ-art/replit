import os
import sys
import threading
import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.core.config import ConfigManager, StatsManager, CATEGORIES, MATIERES_GPME
from src.core.organizer import Organisateur
from src.core.logger import Logger
from src.core.undo import UndoManager
from src.utils.helpers import format_size, detect_duplicates, search_files, get_file_info

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

COLORS = {
    "bg_dark": "#1a1a2e",
    "bg_medium": "#16213e",
    "bg_light": "#0f3460",
    "accent": "#e94560",
    "accent_hover": "#ff6b6b",
    "success": "#00d26a",
    "warning": "#ffd93d",
    "info": "#4fc3f7",
    "text": "#ffffff",
    "text_dim": "#a0a0a0",
    "border": "#2d2d44"
}

class OrganisateurApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Organisateur Pro - Gestionnaire de Fichiers Intelligent")
        self.geometry("1400x900")
        self.minsize(1200, 800)
        
        self.configure(fg_color=COLORS["bg_dark"])
        
        self.config = ConfigManager()
        self.stats = StatsManager()
        self.organisateur = None
        self.current_preview = []
        self.selected_items = set()
        
        self._setup_fonts()
        self._create_ui()
        self._load_initial_data()
        
        Logger.add_callback(self._on_log)
    
    def _setup_fonts(self):
        self.font_title = ctk.CTkFont(family="Segoe UI", size=28, weight="bold")
        self.font_subtitle = ctk.CTkFont(family="Segoe UI", size=16, weight="bold")
        self.font_normal = ctk.CTkFont(family="Segoe UI", size=13)
        self.font_small = ctk.CTkFont(family="Segoe UI", size=11)
        self.font_mono = ctk.CTkFont(family="Consolas", size=12)
    
    def _create_ui(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self._create_sidebar()
        self._create_main_content()
    
    def _create_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=280, corner_radius=0, fg_color=COLORS["bg_medium"])
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(
            logo_frame, 
            text="Organisateur",
            font=self.font_title,
            text_color=COLORS["accent"]
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            logo_frame,
            text="Gestionnaire de Fichiers Pro",
            font=self.font_small,
            text_color=COLORS["text_dim"]
        ).pack(anchor="w")
        
        ctk.CTkFrame(self.sidebar, height=2, fg_color=COLORS["border"]).pack(fill="x", padx=15, pady=10)
        
        nav_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        nav_frame.pack(fill="x", padx=10, pady=5)
        
        self.nav_buttons = {}
        nav_items = [
            ("dashboard", "Dashboard", self._show_dashboard),
            ("organize", "Organiser", self._show_organize),
            ("duplicates", "Doublons", self._show_duplicates),
            ("search", "Rechercher", self._show_search),
            ("rules", "Regles", self._show_rules),
            ("history", "Historique", self._show_history),
            ("settings", "Parametres", self._show_settings),
        ]
        
        for nav_id, text, command in nav_items:
            btn = ctk.CTkButton(
                nav_frame,
                text=f"  {text}",
                font=self.font_normal,
                height=45,
                anchor="w",
                fg_color="transparent",
                hover_color=COLORS["bg_light"],
                text_color=COLORS["text"],
                command=command
            )
            btn.pack(fill="x", pady=2)
            self.nav_buttons[nav_id] = btn
        
        self.sidebar.pack_propagate(False)
        
        stats_frame = ctk.CTkFrame(self.sidebar, fg_color=COLORS["bg_light"], corner_radius=10)
        stats_frame.pack(fill="x", padx=15, pady=20, side="bottom")
        
        ctk.CTkLabel(
            stats_frame,
            text="Statistiques Rapides",
            font=self.font_subtitle,
            text_color=COLORS["text"]
        ).pack(padx=15, pady=(15, 5), anchor="w")
        
        self.quick_stats_label = ctk.CTkLabel(
            stats_frame,
            text="0 fichiers organises",
            font=self.font_small,
            text_color=COLORS["text_dim"]
        )
        self.quick_stats_label.pack(padx=15, pady=(0, 15), anchor="w")
    
    def _create_main_content(self):
        self.main_container = ctk.CTkFrame(self, fg_color=COLORS["bg_dark"], corner_radius=0)
        self.main_container.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        self.main_container.grid_columnconfigure(0, weight=1)
        self.main_container.grid_rowconfigure(1, weight=1)
        
        self.header = ctk.CTkFrame(self.main_container, height=70, fg_color=COLORS["bg_medium"], corner_radius=0)
        self.header.grid(row=0, column=0, sticky="ew")
        self.header.grid_propagate(False)
        
        self.header_title = ctk.CTkLabel(
            self.header,
            text="Dashboard",
            font=self.font_title,
            text_color=COLORS["text"]
        )
        self.header_title.pack(side="left", padx=30, pady=15)
        
        self.content_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.content_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=20)
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)
        
        self.status_bar = ctk.CTkFrame(self.main_container, height=40, fg_color=COLORS["bg_medium"], corner_radius=0)
        self.status_bar.grid(row=2, column=0, sticky="ew")
        
        self.status_label = ctk.CTkLabel(
            self.status_bar,
            text="Pret",
            font=self.font_small,
            text_color=COLORS["success"]
        )
        self.status_label.pack(side="left", padx=20, pady=10)
        
        self.progress_bar = ctk.CTkProgressBar(self.status_bar, width=200, height=8)
        self.progress_bar.pack(side="right", padx=20, pady=15)
        self.progress_bar.set(0)
        
        self._show_dashboard()
    
    def _clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
    
    def _set_active_nav(self, nav_id):
        for nid, btn in self.nav_buttons.items():
            if nid == nav_id:
                btn.configure(fg_color=COLORS["accent"])
            else:
                btn.configure(fg_color="transparent")
    
    def _show_dashboard(self):
        self._clear_content()
        self._set_active_nav("dashboard")
        self.header_title.configure(text="Dashboard")
        
        stats_row = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        stats_row.pack(fill="x", pady=(0, 20))
        
        stats_data = [
            ("Fichiers Organises", str(self.stats.stats.get("total_organized", 0)), COLORS["success"]),
            ("Doublons Trouves", str(self.stats.stats.get("duplicates_found", 0)), COLORS["warning"]),
            ("Espace Economise", format_size(self.stats.stats.get("space_saved", 0)), COLORS["info"]),
            ("Categories", str(len(CATEGORIES)), COLORS["accent"]),
        ]
        
        for i, (label, value, color) in enumerate(stats_data):
            card = ctk.CTkFrame(stats_row, fg_color=COLORS["bg_medium"], corner_radius=15)
            card.pack(side="left", fill="both", expand=True, padx=(0 if i == 0 else 10, 0))
            
            ctk.CTkLabel(
                card,
                text=value,
                font=ctk.CTkFont(size=36, weight="bold"),
                text_color=color
            ).pack(padx=25, pady=(25, 5))
            
            ctk.CTkLabel(
                card,
                text=label,
                font=self.font_normal,
                text_color=COLORS["text_dim"]
            ).pack(padx=25, pady=(0, 25))
        
        bottom_row = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        bottom_row.pack(fill="both", expand=True)
        bottom_row.grid_columnconfigure(0, weight=2)
        bottom_row.grid_columnconfigure(1, weight=1)
        bottom_row.grid_rowconfigure(0, weight=1)
        
        recent_frame = ctk.CTkFrame(bottom_row, fg_color=COLORS["bg_medium"], corner_radius=15)
        recent_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        
        ctk.CTkLabel(
            recent_frame,
            text="Activite Recente",
            font=self.font_subtitle,
            text_color=COLORS["text"]
        ).pack(padx=20, pady=(20, 10), anchor="w")
        
        self.recent_logs = ctk.CTkTextbox(
            recent_frame,
            font=self.font_mono,
            fg_color=COLORS["bg_dark"],
            text_color=COLORS["text_dim"],
            corner_radius=10
        )
        self.recent_logs.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        logs = Logger.get_history(20)
        for log in logs:
            self.recent_logs.insert("end", log)
        self.recent_logs.configure(state="disabled")
        
        quick_actions = ctk.CTkFrame(bottom_row, fg_color=COLORS["bg_medium"], corner_radius=15)
        quick_actions.grid(row=0, column=1, sticky="nsew")
        
        ctk.CTkLabel(
            quick_actions,
            text="Actions Rapides",
            font=self.font_subtitle,
            text_color=COLORS["text"]
        ).pack(padx=20, pady=(20, 15), anchor="w")
        
        actions = [
            ("Organiser Maintenant", self._quick_organize, COLORS["accent"]),
            ("Detecter Doublons", self._quick_duplicates, COLORS["warning"]),
            ("Annuler Derniere Action", self._quick_undo, COLORS["info"]),
        ]
        
        for text, command, color in actions:
            ctk.CTkButton(
                quick_actions,
                text=text,
                font=self.font_normal,
                height=45,
                fg_color=color,
                hover_color=COLORS["accent_hover"],
                command=command
            ).pack(fill="x", padx=20, pady=5)
    
    def _show_organize(self):
        self._clear_content()
        self._set_active_nav("organize")
        self.header_title.configure(text="Organiser les Fichiers")
        
        top_frame = ctk.CTkFrame(self.content_frame, fg_color=COLORS["bg_medium"], corner_radius=15)
        top_frame.pack(fill="x", pady=(0, 15))
        
        folder_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
        folder_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(
            folder_frame,
            text="Dossier Source:",
            font=self.font_subtitle,
            text_color=COLORS["text"]
        ).pack(anchor="w")
        
        path_frame = ctk.CTkFrame(folder_frame, fg_color="transparent")
        path_frame.pack(fill="x", pady=(10, 0))
        
        dirs = self.config.get("source_dirs", [])
        current_dir = dirs[0] if dirs else os.path.expanduser("~/Downloads")
        
        self.folder_entry = ctk.CTkEntry(
            path_frame,
            font=self.font_normal,
            height=45,
            fg_color=COLORS["bg_dark"],
            border_color=COLORS["border"]
        )
        self.folder_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.folder_entry.insert(0, current_dir)
        
        ctk.CTkButton(
            path_frame,
            text="Parcourir",
            font=self.font_normal,
            width=120,
            height=45,
            fg_color=COLORS["bg_light"],
            hover_color=COLORS["accent"],
            command=self._browse_folder
        ).pack(side="right")
        
        btn_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        ctk.CTkButton(
            btn_frame,
            text="Apercu",
            font=self.font_normal,
            width=150,
            height=45,
            fg_color=COLORS["info"],
            hover_color=COLORS["accent"],
            command=self._generate_preview
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(
            btn_frame,
            text="Organiser",
            font=self.font_normal,
            width=150,
            height=45,
            fg_color=COLORS["success"],
            hover_color=COLORS["accent"],
            command=self._organize_files
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(
            btn_frame,
            text="Annuler",
            font=self.font_normal,
            width=120,
            height=45,
            fg_color=COLORS["warning"],
            hover_color=COLORS["accent"],
            command=self._quick_undo
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(
            btn_frame,
            text="Refaire",
            font=self.font_normal,
            width=120,
            height=45,
            fg_color=COLORS["info"],
            hover_color=COLORS["accent"],
            command=self._quick_redo
        ).pack(side="left")
        
        preview_frame = ctk.CTkFrame(self.content_frame, fg_color=COLORS["bg_medium"], corner_radius=15)
        preview_frame.pack(fill="both", expand=True)
        
        preview_header = ctk.CTkFrame(preview_frame, fg_color="transparent")
        preview_header.pack(fill="x", padx=20, pady=(20, 10))
        
        ctk.CTkLabel(
            preview_header,
            text="Fichiers a Organiser",
            font=self.font_subtitle,
            text_color=COLORS["text"]
        ).pack(side="left")
        
        self.file_count_label = ctk.CTkLabel(
            preview_header,
            text="0 fichiers",
            font=self.font_small,
            text_color=COLORS["text_dim"]
        )
        self.file_count_label.pack(side="right")
        
        self.files_scroll = ctk.CTkScrollableFrame(
            preview_frame,
            fg_color=COLORS["bg_dark"],
            corner_radius=10
        )
        self.files_scroll.pack(fill="both", expand=True, padx=20, pady=(0, 20))
    
    def _show_duplicates(self):
        self._clear_content()
        self._set_active_nav("duplicates")
        self.header_title.configure(text="Detection de Doublons")
        
        top_frame = ctk.CTkFrame(self.content_frame, fg_color=COLORS["bg_medium"], corner_radius=15)
        top_frame.pack(fill="x", pady=(0, 15))
        
        btn_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkButton(
            btn_frame,
            text="Scanner les Doublons",
            font=self.font_normal,
            width=200,
            height=45,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            command=self._scan_duplicates
        ).pack(side="left", padx=(0, 10))
        
        self.dup_info_label = ctk.CTkLabel(
            btn_frame,
            text="Cliquez sur Scanner pour detecter les fichiers en double",
            font=self.font_small,
            text_color=COLORS["text_dim"]
        )
        self.dup_info_label.pack(side="left", padx=20)
        
        self.dup_scroll = ctk.CTkScrollableFrame(
            self.content_frame,
            fg_color=COLORS["bg_medium"],
            corner_radius=15
        )
        self.dup_scroll.pack(fill="both", expand=True)
    
    def _show_search(self):
        self._clear_content()
        self._set_active_nav("search")
        self.header_title.configure(text="Recherche Avancee")
        
        search_frame = ctk.CTkFrame(self.content_frame, fg_color=COLORS["bg_medium"], corner_radius=15)
        search_frame.pack(fill="x", pady=(0, 15))
        
        input_frame = ctk.CTkFrame(search_frame, fg_color="transparent")
        input_frame.pack(fill="x", padx=20, pady=20)
        
        self.search_entry = ctk.CTkEntry(
            input_frame,
            placeholder_text="Rechercher dans les fichiers...",
            font=self.font_normal,
            height=45,
            fg_color=COLORS["bg_dark"],
            border_color=COLORS["border"]
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.search_entry.bind("<Return>", lambda e: self._do_search())
        
        ctk.CTkButton(
            input_frame,
            text="Rechercher",
            font=self.font_normal,
            width=150,
            height=45,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            command=self._do_search
        ).pack(side="right")
        
        self.search_results = ctk.CTkScrollableFrame(
            self.content_frame,
            fg_color=COLORS["bg_medium"],
            corner_radius=15
        )
        self.search_results.pack(fill="both", expand=True)
        
        ctk.CTkLabel(
            self.search_results,
            text="Entrez un terme de recherche pour commencer",
            font=self.font_normal,
            text_color=COLORS["text_dim"]
        ).pack(pady=50)
    
    def _show_rules(self):
        self._clear_content()
        self._set_active_nav("rules")
        self.header_title.configure(text="Regles de Tri")
        
        info_frame = ctk.CTkFrame(self.content_frame, fg_color=COLORS["bg_medium"], corner_radius=15)
        info_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            info_frame,
            text="Categories de Tri Actives",
            font=self.font_subtitle,
            text_color=COLORS["text"]
        ).pack(padx=20, pady=(20, 10), anchor="w")
        
        ctk.CTkLabel(
            info_frame,
            text="Les fichiers sont automatiquement tries selon leur extension et contenu",
            font=self.font_small,
            text_color=COLORS["text_dim"]
        ).pack(padx=20, pady=(0, 20), anchor="w")
        
        rules_scroll = ctk.CTkScrollableFrame(
            self.content_frame,
            fg_color=COLORS["bg_medium"],
            corner_radius=15
        )
        rules_scroll.pack(fill="both", expand=True)
        
        for cat_id, cat_info in CATEGORIES.items():
            rule_card = ctk.CTkFrame(rules_scroll, fg_color=COLORS["bg_dark"], corner_radius=10)
            rule_card.pack(fill="x", padx=15, pady=5)
            
            header = ctk.CTkFrame(rule_card, fg_color="transparent")
            header.pack(fill="x", padx=15, pady=15)
            
            ctk.CTkLabel(
                header,
                text=f"{cat_info['icon']} {cat_info['name']}",
                font=self.font_subtitle,
                text_color=cat_info["color"]
            ).pack(side="left")
            
            ext_text = ", ".join(cat_info.get("extensions", [])[:10])
            if len(cat_info.get("extensions", [])) > 10:
                ext_text += "..."
            
            ctk.CTkLabel(
                rule_card,
                text=f"Extensions: {ext_text}" if ext_text else "Categorie par defaut",
                font=self.font_small,
                text_color=COLORS["text_dim"]
            ).pack(padx=15, pady=(0, 15), anchor="w")
        
        ctk.CTkFrame(rules_scroll, height=20, fg_color="transparent").pack()
        
        ctk.CTkLabel(
            rules_scroll,
            text="Matieres BTS GPME",
            font=self.font_subtitle,
            text_color=COLORS["text"]
        ).pack(padx=15, pady=(10, 15), anchor="w")
        
        for matiere, info in MATIERES_GPME.items():
            mat_card = ctk.CTkFrame(rules_scroll, fg_color=COLORS["bg_dark"], corner_radius=10)
            mat_card.pack(fill="x", padx=15, pady=3)
            
            ctk.CTkLabel(
                mat_card,
                text=matiere,
                font=self.font_normal,
                text_color=info["color"]
            ).pack(padx=15, pady=10, anchor="w")
            
            keywords = ", ".join(info["keywords"][:8])
            ctk.CTkLabel(
                mat_card,
                text=f"Mots-cles: {keywords}",
                font=self.font_small,
                text_color=COLORS["text_dim"]
            ).pack(padx=15, pady=(0, 10), anchor="w")
    
    def _show_history(self):
        self._clear_content()
        self._set_active_nav("history")
        self.header_title.configure(text="Historique")
        
        top_frame = ctk.CTkFrame(self.content_frame, fg_color=COLORS["bg_medium"], corner_radius=15)
        top_frame.pack(fill="x", pady=(0, 15))
        
        btn_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkButton(
            btn_frame,
            text="Annuler",
            font=self.font_normal,
            width=150,
            height=45,
            fg_color=COLORS["warning"],
            hover_color=COLORS["accent"],
            command=self._quick_undo
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(
            btn_frame,
            text="Refaire",
            font=self.font_normal,
            width=150,
            height=45,
            fg_color=COLORS["info"],
            hover_color=COLORS["accent"],
            command=self._quick_redo
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(
            btn_frame,
            text="Effacer Historique",
            font=self.font_normal,
            width=180,
            height=45,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            command=self._clear_history
        ).pack(side="left")
        
        history_scroll = ctk.CTkScrollableFrame(
            self.content_frame,
            fg_color=COLORS["bg_medium"],
            corner_radius=15
        )
        history_scroll.pack(fill="both", expand=True)
        
        undo_history = UndoManager().get_history(50)
        
        if not undo_history:
            ctk.CTkLabel(
                history_scroll,
                text="Aucun historique disponible",
                font=self.font_normal,
                text_color=COLORS["text_dim"]
            ).pack(pady=50)
        else:
            for action in undo_history:
                action_card = ctk.CTkFrame(history_scroll, fg_color=COLORS["bg_dark"], corner_radius=10)
                action_card.pack(fill="x", padx=15, pady=3)
                
                try:
                    timestamp = datetime.fromisoformat(action["timestamp"]).strftime("%d/%m/%Y %H:%M")
                except:
                    timestamp = action.get("timestamp", "?")
                
                ctk.CTkLabel(
                    action_card,
                    text=action.get("filename", "?"),
                    font=self.font_normal,
                    text_color=COLORS["text"]
                ).pack(padx=15, pady=(10, 0), anchor="w")
                
                ctk.CTkLabel(
                    action_card,
                    text=f"{timestamp} - {action.get('type', 'move')}",
                    font=self.font_small,
                    text_color=COLORS["text_dim"]
                ).pack(padx=15, pady=(0, 10), anchor="w")
    
    def _show_settings(self):
        self._clear_content()
        self._set_active_nav("settings")
        self.header_title.configure(text="Parametres")
        
        settings_scroll = ctk.CTkScrollableFrame(
            self.content_frame,
            fg_color="transparent"
        )
        settings_scroll.pack(fill="both", expand=True)
        
        general_frame = ctk.CTkFrame(settings_scroll, fg_color=COLORS["bg_medium"], corner_radius=15)
        general_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            general_frame,
            text="Parametres Generaux",
            font=self.font_subtitle,
            text_color=COLORS["text"]
        ).pack(padx=20, pady=(20, 15), anchor="w")
        
        self.theme_var = ctk.StringVar(value=self.config.get("theme", "dark"))
        theme_frame = ctk.CTkFrame(general_frame, fg_color="transparent")
        theme_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            theme_frame,
            text="Theme:",
            font=self.font_normal,
            text_color=COLORS["text"]
        ).pack(side="left")
        
        ctk.CTkSegmentedButton(
            theme_frame,
            values=["Sombre", "Clair", "Systeme"],
            font=self.font_small,
            command=self._change_theme
        ).pack(side="right")
        
        self.trash_var = ctk.BooleanVar(value=self.config.get("move_to_trash", True))
        ctk.CTkCheckBox(
            general_frame,
            text="Deplacer vers la corbeille au lieu de supprimer",
            font=self.font_normal,
            variable=self.trash_var,
            command=self._save_settings
        ).pack(padx=20, pady=10, anchor="w")
        
        self.notif_var = ctk.BooleanVar(value=self.config.get("show_notifications", True))
        ctk.CTkCheckBox(
            general_frame,
            text="Afficher les notifications",
            font=self.font_normal,
            variable=self.notif_var,
            command=self._save_settings
        ).pack(padx=20, pady=(0, 20), anchor="w")
        
        dup_frame = ctk.CTkFrame(settings_scroll, fg_color=COLORS["bg_medium"], corner_radius=15)
        dup_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            dup_frame,
            text="Detection de Doublons",
            font=self.font_subtitle,
            text_color=COLORS["text"]
        ).pack(padx=20, pady=(20, 15), anchor="w")
        
        self.dup_var = ctk.BooleanVar(value=self.config.get("detect_duplicates", True))
        ctk.CTkCheckBox(
            dup_frame,
            text="Detecter automatiquement les doublons",
            font=self.font_normal,
            variable=self.dup_var,
            command=self._save_settings
        ).pack(padx=20, pady=(0, 20), anchor="w")
        
        about_frame = ctk.CTkFrame(settings_scroll, fg_color=COLORS["bg_medium"], corner_radius=15)
        about_frame.pack(fill="x")
        
        ctk.CTkLabel(
            about_frame,
            text="A Propos",
            font=self.font_subtitle,
            text_color=COLORS["text"]
        ).pack(padx=20, pady=(20, 10), anchor="w")
        
        ctk.CTkLabel(
            about_frame,
            text="Organisateur Pro v2.0\nGestionnaire de Fichiers Intelligent\nConcu pour BTS GPME",
            font=self.font_small,
            text_color=COLORS["text_dim"],
            justify="left"
        ).pack(padx=20, pady=(0, 20), anchor="w")
    
    def _browse_folder(self):
        folder = filedialog.askdirectory(title="Selectionner le dossier a organiser")
        if folder:
            self.folder_entry.delete(0, "end")
            self.folder_entry.insert(0, folder)
            dirs = self.config.get("source_dirs", [])
            if folder not in dirs:
                dirs.insert(0, folder)
            self.config.set("source_dirs", dirs[:10])
    
    def _generate_preview(self):
        folder = self.folder_entry.get()
        if not folder or not os.path.exists(folder):
            messagebox.showerror("Erreur", "Veuillez selectionner un dossier valide")
            return
        
        self._update_status("Analyse en cours...", COLORS["info"])
        
        def do_preview():
            self.organisateur = Organisateur(folder)
            self.organisateur.set_progress_callback(self._on_progress)
            preview = self.organisateur.generate_preview()
            self.after(0, lambda: self._display_preview(preview))
        
        threading.Thread(target=do_preview, daemon=True).start()
    
    def _display_preview(self, preview):
        for widget in self.files_scroll.winfo_children():
            widget.destroy()
        
        self.current_preview = preview
        self.file_count_label.configure(text=f"{len(preview)} fichiers")
        
        if not preview:
            ctk.CTkLabel(
                self.files_scroll,
                text="Aucun fichier a organiser dans ce dossier",
                font=self.font_normal,
                text_color=COLORS["text_dim"]
            ).pack(pady=50)
            self._update_status("Aucun fichier trouve", COLORS["warning"])
            return
        
        for item in preview:
            file_card = ctk.CTkFrame(self.files_scroll, fg_color=COLORS["bg_medium"], corner_radius=8, height=50)
            file_card.pack(fill="x", pady=2)
            file_card.pack_propagate(False)
            
            cat_color = COLORS["text_dim"]
            for cat_id, cat_info in CATEGORIES.items():
                if item["category"].lower() == cat_id:
                    cat_color = cat_info["color"]
                    break
            
            ctk.CTkLabel(
                file_card,
                text=item["filename"][:50] + ("..." if len(item["filename"]) > 50 else ""),
                font=self.font_normal,
                text_color=COLORS["text"]
            ).pack(side="left", padx=15, pady=10)
            
            ctk.CTkLabel(
                file_card,
                text=item["size_str"],
                font=self.font_small,
                text_color=COLORS["text_dim"],
                width=80
            ).pack(side="right", padx=10)
            
            ctk.CTkLabel(
                file_card,
                text=item["category"],
                font=self.font_small,
                text_color=cat_color,
                width=100
            ).pack(side="right", padx=10)
        
        self._update_status(f"Apercu genere: {len(preview)} fichiers", COLORS["success"])
    
    def _organize_files(self):
        folder = self.folder_entry.get()
        if not folder or not os.path.exists(folder):
            messagebox.showerror("Erreur", "Veuillez selectionner un dossier valide")
            return
        
        if not self.current_preview:
            self._generate_preview()
            return
        
        confirm = messagebox.askyesno(
            "Confirmation",
            f"Organiser {len(self.current_preview)} fichiers?\n\nCette action peut etre annulee."
        )
        
        if not confirm:
            return
        
        self._update_status("Organisation en cours...", COLORS["info"])
        
        def do_organize():
            self.organisateur = Organisateur(folder)
            self.organisateur.set_progress_callback(self._on_progress)
            results = self.organisateur.organize_files(dry_run=False)
            
            success = sum(1 for r in results if r["status"] == "success")
            errors = sum(1 for r in results if r["status"] == "error")
            
            self.after(0, lambda: self._on_organize_complete(success, errors))
        
        threading.Thread(target=do_organize, daemon=True).start()
    
    def _on_organize_complete(self, success, errors):
        self._update_status(f"Termine: {success} fichiers organises", COLORS["success"])
        self._update_quick_stats()
        
        messagebox.showinfo(
            "Organisation Terminee",
            f"Fichiers organises: {success}\nErreurs: {errors}"
        )
        
        self._generate_preview()
    
    def _scan_duplicates(self):
        dirs = self.config.get("source_dirs", [])
        folder = dirs[0] if dirs else os.path.expanduser("~/Downloads")
        
        self._update_status("Recherche de doublons...", COLORS["info"])
        
        def do_scan():
            duplicates = detect_duplicates(folder, recursive=True)
            self.after(0, lambda: self._display_duplicates(duplicates))
        
        threading.Thread(target=do_scan, daemon=True).start()
    
    def _display_duplicates(self, duplicates):
        for widget in self.dup_scroll.winfo_children():
            widget.destroy()
        
        if not duplicates:
            ctk.CTkLabel(
                self.dup_scroll,
                text="Aucun doublon trouve",
                font=self.font_normal,
                text_color=COLORS["success"]
            ).pack(pady=50)
            self._update_status("Aucun doublon detecte", COLORS["success"])
            self.dup_info_label.configure(text="Aucun doublon trouve")
            return
        
        total_space = sum(d["size"] * (len(d["files"]) - 1) for d in duplicates)
        self.dup_info_label.configure(
            text=f"{len(duplicates)} groupes de doublons - Espace recuperable: {format_size(total_space)}"
        )
        
        for idx, dup in enumerate(duplicates):
            dup_card = ctk.CTkFrame(self.dup_scroll, fg_color=COLORS["bg_dark"], corner_radius=10)
            dup_card.pack(fill="x", padx=15, pady=5)
            
            header = ctk.CTkFrame(dup_card, fg_color="transparent")
            header.pack(fill="x", padx=15, pady=(15, 5))
            
            ctk.CTkLabel(
                header,
                text=f"Groupe {idx + 1} - {len(dup['files'])} fichiers identiques",
                font=self.font_subtitle,
                text_color=COLORS["warning"]
            ).pack(side="left")
            
            ctk.CTkLabel(
                header,
                text=format_size(dup["size"]),
                font=self.font_small,
                text_color=COLORS["text_dim"]
            ).pack(side="right")
            
            for filepath in dup["files"]:
                file_frame = ctk.CTkFrame(dup_card, fg_color="transparent")
                file_frame.pack(fill="x", padx=15, pady=2)
                
                ctk.CTkLabel(
                    file_frame,
                    text=filepath,
                    font=self.font_small,
                    text_color=COLORS["text_dim"]
                ).pack(side="left", anchor="w")
            
            ctk.CTkFrame(dup_card, height=10, fg_color="transparent").pack()
        
        self._update_status(f"{len(duplicates)} groupes de doublons trouves", COLORS["warning"])
    
    def _do_search(self):
        query = self.search_entry.get().strip()
        if not query:
            return
        
        dirs = self.config.get("source_dirs", [])
        folder = dirs[0] if dirs else os.path.expanduser("~/Downloads")
        
        self._update_status("Recherche...", COLORS["info"])
        
        def do_search():
            results = search_files(folder, query, recursive=True)
            self.after(0, lambda: self._display_search_results(results, query))
        
        threading.Thread(target=do_search, daemon=True).start()
    
    def _display_search_results(self, results, query):
        for widget in self.search_results.winfo_children():
            widget.destroy()
        
        if not results:
            ctk.CTkLabel(
                self.search_results,
                text=f"Aucun resultat pour '{query}'",
                font=self.font_normal,
                text_color=COLORS["text_dim"]
            ).pack(pady=50)
            self._update_status("Aucun resultat", COLORS["warning"])
            return
        
        ctk.CTkLabel(
            self.search_results,
            text=f"{len(results)} resultats pour '{query}'",
            font=self.font_subtitle,
            text_color=COLORS["text"]
        ).pack(padx=15, pady=(15, 10), anchor="w")
        
        for filepath in results[:100]:
            result_card = ctk.CTkFrame(self.search_results, fg_color=COLORS["bg_dark"], corner_radius=8)
            result_card.pack(fill="x", padx=15, pady=2)
            
            ctk.CTkLabel(
                result_card,
                text=os.path.basename(filepath),
                font=self.font_normal,
                text_color=COLORS["text"]
            ).pack(padx=15, pady=(10, 0), anchor="w")
            
            ctk.CTkLabel(
                result_card,
                text=filepath,
                font=self.font_small,
                text_color=COLORS["text_dim"]
            ).pack(padx=15, pady=(0, 10), anchor="w")
        
        self._update_status(f"{len(results)} fichiers trouves", COLORS["success"])
    
    def _quick_organize(self):
        self._show_organize()
        self.after(500, self._generate_preview)
    
    def _quick_duplicates(self):
        self._show_duplicates()
        self.after(500, self._scan_duplicates)
    
    def _quick_undo(self):
        undo = UndoManager()
        success, message = undo.undo_last()
        
        if success:
            self._update_status(message, COLORS["success"])
            messagebox.showinfo("Succes", message)
        else:
            self._update_status(message, COLORS["warning"])
            messagebox.showwarning("Information", message)
    
    def _quick_redo(self):
        undo = UndoManager()
        success, message = undo.redo_last()
        
        if success:
            self._update_status(message, COLORS["success"])
            messagebox.showinfo("Succes", message)
        else:
            self._update_status(message, COLORS["warning"])
            messagebox.showwarning("Information", message)
    
    def _clear_history(self):
        confirm = messagebox.askyesno("Confirmation", "Effacer tout l'historique?")
        if confirm:
            UndoManager().clear_history()
            Logger.clear_history()
            self._show_history()
            self._update_status("Historique efface", COLORS["success"])
    
    def _change_theme(self, value):
        theme_map = {"Sombre": "dark", "Clair": "light", "Systeme": "system"}
        theme = theme_map.get(value, "dark")
        ctk.set_appearance_mode(theme)
        self.config.set("theme", theme)
    
    def _save_settings(self):
        self.config.set("move_to_trash", self.trash_var.get())
        self.config.set("show_notifications", self.notif_var.get())
        self.config.set("detect_duplicates", self.dup_var.get())
    
    def _update_status(self, message, color=COLORS["text"]):
        self.status_label.configure(text=message, text_color=color)
    
    def _on_progress(self, current, total, message=""):
        if total > 0:
            progress = current / total
            self.after(0, lambda: self.progress_bar.set(progress))
            if message:
                self.after(0, lambda: self._update_status(message, COLORS["info"]))
    
    def _on_log(self, log_entry, level):
        pass
    
    def _update_quick_stats(self):
        total = self.stats.stats.get("total_organized", 0)
        self.quick_stats_label.configure(text=f"{total} fichiers organises")
    
    def _load_initial_data(self):
        self._update_quick_stats()


def main():
    app = OrganisateurApp()
    app.mainloop()


if __name__ == "__main__":
    main()
