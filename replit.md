# Organisateur Pro - Gestionnaire de Fichiers Intelligent

## Overview
Application desktop Python avec interface graphique moderne (CustomTkinter) pour organiser automatiquement les fichiers selon leur type, contenu et categories personnalisees. Specialement concue pour les etudiants BTS GPME.

## Recent Changes
- Decembre 2025: Correction du systeme undo/redo avec integrite transactionnelle
- 2024: Refonte complete de l'interface avec CustomTkinter (design moderne flat)
- Ajout detection de doublons avec hash MD5
- Dashboard avec statistiques en temps reel
- Systeme d'annulation et refaire (undo/redo) avec persistance
- Recherche avancee dans les fichiers
- Regles de tri pour matieres BTS GPME

## Project Architecture

```
/
├── main.py                    # Point d'entree de l'application
├── src/
│   ├── core/
│   │   ├── config.py          # Configuration et categories de fichiers
│   │   ├── organizer.py       # Logique principale d'organisation
│   │   ├── logger.py          # Systeme de logs
│   │   └── undo.py            # Gestion d'annulation des actions
│   ├── gui/
│   │   └── app.py             # Interface graphique CustomTkinter
│   └── utils/
│       └── helpers.py         # Fonctions utilitaires (hash, taille, recherche)
├── organisateur_config.json   # Configuration utilisateur (genere automatiquement)
├── organisateur_historique.log # Historique des actions
├── organisateur_undo.json     # Historique pour annulation
└── organisateur_stats.json    # Statistiques d'utilisation
```

## Features

### Interface Moderne
- Dashboard avec statistiques visuelles
- Navigation par onglets (sidebar)
- Theme sombre/clair
- Barre de progression animee

### Organisation Intelligente
- Detection automatique de categorie par extension
- Analyse du contenu pour classification precise
- Categories: Cours, Personnel, Developpement, Modding, Archives, Divers
- Sous-categories BTS GPME (8 matieres)

### Detection de Doublons
- Hash MD5 pour identification precise
- Affichage de l'espace recuperable
- Gestion par groupes de doublons

### Recherche Avancee
- Recherche par nom de fichier
- Recherche dans le contenu des fichiers texte
- Resultats avec chemin complet

### Historique et Annulation
- Historique complet des actions
- Annulation multiple (jusqu'a 500 actions)
- Timestamps pour chaque action

## Dependencies
- customtkinter: Interface graphique moderne
- Pillow: Traitement d'images
- send2trash: Suppression securisee vers corbeille
- watchdog: Surveillance de dossiers

## Usage
L'application se lance avec `python main.py` et affiche une interface graphique VNC.

1. Selectionner un dossier source
2. Cliquer sur "Apercu" pour voir les fichiers
3. Cliquer sur "Organiser" pour trier les fichiers
4. Utiliser l'onglet "Doublons" pour detecter les fichiers en double
5. L'onglet "Historique" permet d'annuler les actions

## Categories de Fichiers

### Cours (Documents)
Extensions: .docx, .doc, .xlsx, .xls, .pptx, .ppt, .pdf, .txt, .odt, .ods, .odp

### Personnel (Medias)
Extensions: .jpg, .jpeg, .png, .gif, .mp4, .mov, .mp3, .wav, etc.

### Developpement (Code)
Extensions: .py, .js, .java, .cpp, .html, .css, .json, etc.

### Modding (Jeux)
Extensions: .jar, .mod, .nbt, .mcfunction, etc.

## Matieres BTS GPME
- Culture Generale et Expression
- Langue Vivante
- CEJM (Eco-Droit-Management)
- Gestion PME
- Relation Clients Fournisseurs
- Ressources Humaines
- Comptabilite Finance
- Projet Numerique
