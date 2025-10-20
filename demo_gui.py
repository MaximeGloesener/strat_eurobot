#!/usr/bin/env python3
"""
Script de démonstration pour l'interface graphique Eurobot Strategy Manager.

Ce script lance une démonstration rapide de l'interface graphique.
"""

import subprocess
import sys
import os
import time

def main():
    """Lance la démonstration de l'interface graphique."""
    print("🤖 Eurobot Strategy Manager - Démonstration Interface Graphique")
    print("=" * 60)

    # Vérifier si on est dans le bon répertoire
    if not os.path.exists("strategy_manager.py"):
        print("❌ Erreur: Veuillez exécuter ce script depuis le répertoire strat_eurobot/")
        sys.exit(1)

    print("🚀 Lancement de l'interface graphique...")
    print("📱 L'interface sera disponible sur: http://localhost:8501")
    print("🛑 Appuyez sur Ctrl+C pour arrêter")
    print()
    print("🎯 Fonctionnalités disponibles:")
    print("   • Glisser-déposer d'actions et événements")
    print("   • Canvas visuel interactif")
    print("   • Édition en temps réel des propriétés")
    print("   • Exécution et simulation des stratégies")
    print("   • Export/Import JSON")
    print()

    try:
        # Lancer Streamlit
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "advanced_gui.py",
            "--server.port", "8501",
            "--server.address", "localhost",
            "--browser.gatherUsageStats", "false",
            "--server.headless", "false"
        ])

    except KeyboardInterrupt:
        print("\n🛑 Interface arrêtée par l'utilisateur")
    except Exception as e:
        print(f"❌ Erreur: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
