#!/usr/bin/env python3
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.gui.app import OrganisateurApp

def main():
    app = OrganisateurApp()
    app.mainloop()

if __name__ == "__main__":
    main()
