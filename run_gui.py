#!/usr/bin/env python3
"""
Script de lancement pour l'interface graphique Eurobot Strategy Manager.

Ce script lance l'interface graphique Streamlit avec les bonnes configurations.
"""

import subprocess
import sys
import os

def install_requirements():
    """Installe les dépendances nécessaires."""
    print("🔧 Installation des dépendances...")

    # Installer les dépendances de base
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])

    # Installer les dépendances GUI
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", "gui_requirements.txt"])

    print("✅ Dépendances installées!")

def launch_gui():
    """Lance l'interface graphique."""
    print("🚀 Lancement de l'interface graphique...")
    print("📱 L'interface sera disponible sur: http://localhost:8501")
    print("🛑 Appuyez sur Ctrl+C pour arrêter")

    # Lancer Streamlit
    subprocess.run([
        sys.executable, "-m", "streamlit", "run", "advanced_gui.py",
        "--server.port", "8501",
        "--server.address", "localhost",
        "--browser.gatherUsageStats", "false"
    ])

def main():
    """Fonction principale."""
    print("🤖 Eurobot Strategy Manager - Interface Graphique")
    print("=" * 50)

    # Vérifier si on est dans le bon répertoire
    if not os.path.exists("strategy_manager.py"):
        print("❌ Erreur: Veuillez exécuter ce script depuis le répertoire strat_eurobot/")
        sys.exit(1)

    try:
        # Installer les dépendances
        install_requirements()

        # Lancer l'interface
        launch_gui()

    except KeyboardInterrupt:
        print("\n🛑 Interface arrêtée par l'utilisateur")
    except Exception as e:
        print(f"❌ Erreur: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
