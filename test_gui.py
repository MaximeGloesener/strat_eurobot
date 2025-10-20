#!/usr/bin/env python3
"""
Script de test pour vérifier que l'interface graphique fonctionne correctement.
"""

import sys
import os

def test_imports():
    """Teste que tous les imports fonctionnent."""
    print("🔧 Test des imports...")

    try:
        from strategy_manager import StrategyManager, ActionCall
        print("✅ strategy_manager importé")

        from actions import get_action_registry
        print("✅ actions importé")

        from events import get_event_registry
        print("✅ events importé")

        from visualizer import StrategyVisualizer
        print("✅ visualizer importé")

        from advanced_gui import get_available_actions, get_available_events
        print("✅ advanced_gui importé")

        return True

    except Exception as e:
        print(f"❌ Erreur d'import: {e}")
        return False

def test_functions():
    """Teste que les fonctions principales fonctionnent."""
    print("\n🔧 Test des fonctions...")

    try:
        from advanced_gui import get_available_actions, get_available_events

        actions = get_available_actions()
        print(f"✅ Actions disponibles: {len(actions)}")

        events = get_available_events()
        print(f"✅ Événements disponibles: {len(events)}")

        from strategy_manager import StrategyManager
        strategy = StrategyManager("Test")
        print("✅ StrategyManager créé")

        return True

    except Exception as e:
        print(f"❌ Erreur de fonction: {e}")
        return False

def test_streamlit():
    """Teste que Streamlit peut être importé."""
    print("\n🔧 Test de Streamlit...")

    try:
        import streamlit as st
        print("✅ Streamlit importé")

        import plotly.graph_objects as go
        print("✅ Plotly importé")

        import networkx as nx
        print("✅ NetworkX importé")

        return True

    except Exception as e:
        print(f"❌ Erreur Streamlit: {e}")
        return False

def main():
    """Fonction principale de test."""
    print("🤖 Test de l'Interface Graphique Eurobot Strategy Manager")
    print("=" * 60)

    # Vérifier si on est dans le bon répertoire
    if not os.path.exists("strategy_manager.py"):
        print("❌ Erreur: Veuillez exécuter ce script depuis le répertoire strat_eurobot/")
        sys.exit(1)

    # Tests
    tests = [
        test_imports,
        test_functions,
        test_streamlit
    ]

    passed = 0
    total = len(tests)

    for test in tests:
        if test():
            passed += 1
        print()

    print("=" * 60)
    print(f"📊 Résultats: {passed}/{total} tests réussis")

    if passed == total:
        print("🎉 Tous les tests sont passés ! L'interface est prête à utiliser.")
        print("\n🚀 Pour lancer l'interface:")
        print("   python demo_gui.py")
        return True
    else:
        print("❌ Certains tests ont échoué. Vérifiez les erreurs ci-dessus.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
