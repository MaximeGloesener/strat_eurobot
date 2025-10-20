"""
Interface graphique interactive pour la création de stratégies Eurobot.

Cette application Streamlit permet de créer visuellement des stratégies
avec glisser-déposer, connexions d'états, et édition de paramètres.
"""

import streamlit as st
import json
import asyncio
import plotly.graph_objects as go
import plotly.express as px
import networkx as nx
from typing import Dict, List, Any, Optional
import io
import base64

from strategy_manager import StrategyManager, ActionCall
from actions import get_action_registry
from events import get_event_registry
from visualizer import StrategyVisualizer

# Configuration de la page
st.set_page_config(
    page_title="Eurobot Strategy Manager",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personnalisé pour l'interface
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .state-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 2px solid #e0e0e0;
        margin: 0.5rem 0;
    }
    .action-item {
        background-color: #e8f4fd;
        padding: 0.5rem;
        border-radius: 0.25rem;
        margin: 0.25rem 0;
        border-left: 4px solid #1f77b4;
    }
    .event-item {
        background-color: #fff2e8;
        padding: 0.5rem;
        border-radius: 0.25rem;
        margin: 0.25rem 0;
        border-left: 4px solid #ff7f0e;
    }
    .transition-line {
        stroke: #ff7f0e;
        stroke-width: 2;
        stroke-dasharray: 5,5;
    }
    .stButton > button {
        width: 100%;
        border-radius: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialise l'état de la session Streamlit."""
    if 'strategy' not in st.session_state:
        st.session_state.strategy = StrategyManager("Nouvelle Stratégie")
    if 'current_state' not in st.session_state:
        st.session_state.current_state = None
    if 'editing_state' not in st.session_state:
        st.session_state.editing_state = None
    if 'show_parameters' not in st.session_state:
        st.session_state.show_parameters = {}

def get_available_actions() -> Dict[str, Any]:
    """Retourne la liste des actions disponibles."""
    return get_action_registry()

def get_available_events() -> Dict[str, Any]:
    """Retourne la liste des événements disponibles."""
    return get_event_registry()

def create_state_editor(state_name: str = None):
    """Interface d'édition d'un état."""
    st.subheader(f"📝 Éditeur d'État: {state_name or 'Nouvel État'}")

    col1, col2 = st.columns([2, 1])

    with col1:
        # Nom de l'état
        new_name = st.text_input("Nom de l'état:", value=state_name or "", key=f"state_name_{state_name}")

        # Actions de l'état
        st.write("**Actions de l'état:**")
        if state_name and state_name in st.session_state.strategy.states:
            state = st.session_state.strategy.states[state_name]
            for i, action in enumerate(state.actions):
                with st.expander(f"Action {i+1}: {action.function}"):
                    col_a, col_b = st.columns([3, 1])
                    with col_a:
                        st.write(f"Fonction: {action.function}")
                        st.write(f"Paramètres: {action.params}")
                    with col_b:
                        if st.button("🗑️", key=f"del_action_{i}"):
                            state.actions.pop(i)
                            st.rerun()

        # Ajouter une nouvelle action
        st.write("**Ajouter une action:**")
        action_func = st.selectbox("Fonction d'action:", list(get_available_actions().keys()), key=f"new_action_{state_name}")

        if action_func:
            # Interface pour les paramètres de l'action
            st.write("Paramètres:")
            params = {}

            # Paramètres communs
            if action_func == "move_toward":
                col_x, col_y = st.columns(2)
                with col_x:
                    x = st.number_input("Position X:", value=0, key=f"move_x_{state_name}")
                with col_y:
                    y = st.number_input("Position Y:", value=0, key=f"move_y_{state_name}")
                params = {"position": (x, y)}

            elif action_func == "perform_action":
                action_name = st.text_input("Nom de l'action:", value="grab", key=f"action_name_{state_name}")
                params = {"action_name": action_name}

            elif action_func == "wait":
                seconds = st.number_input("Secondes:", value=1.0, min_value=0.1, key=f"wait_seconds_{state_name}")
                params = {"seconds": seconds}

            elif action_func == "set_speed":
                speed = st.number_input("Vitesse:", value=50.0, min_value=0.1, key=f"speed_{state_name}")
                params = {"speed": speed}

            elif action_func == "rotate":
                angle = st.number_input("Angle (degrés):", value=90.0, key=f"angle_{state_name}")
                params = {"angle": angle}

            if st.button("➕ Ajouter Action", key=f"add_action_{state_name}"):
                if state_name in st.session_state.strategy.states:
                    st.session_state.strategy.states[state_name].add_action(action_func, **params)
                else:
                    # Créer un nouvel état
                    new_state = st.session_state.strategy.add_state(new_name or state_name)
                    new_state.add_action(action_func, **params)
                st.rerun()

    with col2:
        # Transitions sortantes
        st.write("**Transitions sortantes:**")
        if state_name and state_name in st.session_state.strategy.states:
            state = st.session_state.strategy.states[state_name]
            for i, transition in enumerate(state.transitions):
                st.write(f"→ {transition.to_state} ({transition.event})")
                if st.button("🗑️", key=f"del_transition_{i}"):
                    state.transitions.pop(i)
                    st.rerun()

        # Ajouter une transition
        st.write("**Ajouter une transition:**")
        if state_name and state_name in st.session_state.strategy.states:
            available_states = [name for name in st.session_state.strategy.states.keys() if name != state_name]
            if available_states:
                to_state = st.selectbox("État de destination:", available_states, key=f"to_state_{state_name}")
                event = st.selectbox("Événement:", list(get_available_events().keys()), key=f"event_{state_name}")

                # Paramètres de l'événement
                event_params = {}
                if event == "position_reached":
                    tolerance = st.number_input("Tolérance:", value=5.0, key=f"tolerance_{state_name}")
                    event_params = {"tolerance": tolerance}
                elif event == "timer_elapsed":
                    seconds = st.number_input("Secondes:", value=2.0, key=f"timer_seconds_{state_name}")
                    event_params = {"seconds": seconds}
                elif event == "battery_low":
                    threshold = st.number_input("Seuil (%):", value=20.0, key=f"threshold_{state_name}")
                    event_params = {"threshold": threshold}

                if st.button("➕ Ajouter Transition", key=f"add_transition_{state_name}"):
                    st.session_state.strategy.states[state_name].add_transition(event, to_state, event_params)
                    st.rerun()

def create_visual_editor():
    """Interface d'édition visuelle de la stratégie."""
    st.subheader("🎨 Éditeur Visuel")

    # Créer le graphe NetworkX
    G = nx.DiGraph()

    # Ajouter les nœuds (états)
    for state_name, state in st.session_state.strategy.states.items():
        G.add_node(state_name,
                  actions=[action.function for action in state.actions],
                  type='state')

    # Ajouter les arêtes (transitions)
    for state_name, state in st.session_state.strategy.states.items():
        for transition in state.transitions:
            G.add_edge(state_name, transition.to_state,
                      event=transition.event,
                      params=transition.event_params)

    if G.number_of_nodes() > 0:
        # Calculer la position des nœuds
        pos = nx.spring_layout(G, k=3, iterations=50)

        # Créer le graphique Plotly
        edge_x = []
        edge_y = []
        edge_info = []

        for edge in G.edges():
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])

            # Récupérer les infos de l'événement
            edge_data = G[edge[0]][edge[1]]
            event_info = f"{edge_data['event']}"
            if edge_data['params']:
                params_str = ', '.join([f"{k}={v}" for k, v in edge_data['params'].items()])
                event_info += f"\\n({params_str})"
            edge_info.append(event_info)

        # Créer les traces
        edge_trace = go.Scatter(x=edge_x, y=edge_y,
                               line=dict(width=2, color='#ff7f0e', dash='dash'),
                               hoverinfo='none',
                               mode='lines')

        node_x = []
        node_y = []
        node_text = []
        node_hover = []

        for node in G.nodes():
            x, y = pos[node]
            node_x.append(x)
            node_y.append(y)

            # Texte du nœud
            state = st.session_state.strategy.states[node]
            actions_text = ', '.join([action.function for action in state.actions])
            node_text.append(f"{node}\\n{actions_text}")

            # Info de survol
            hover_text = f"État: {node}\\n"
            hover_text += f"Actions: {len(state.actions)}\\n"
            hover_text += f"Transitions: {len(state.transitions)}"
            node_hover.append(hover_text)

        node_trace = go.Scatter(x=node_x, y=node_y,
                               mode='markers+text',
                               hoverinfo='text',
                               hovertext=node_hover,
                               text=node_text,
                               textposition="middle center",
                               marker=dict(size=50, color='#1f77b4', line=dict(width=2, color='white')))

        # Créer la figure
        fig = go.Figure(data=[edge_trace, node_trace],
                       layout=go.Layout(
                           title='Graphe de la Stratégie',
                           titlefont_size=16,
                           showlegend=False,
                           hovermode='closest',
                           margin=dict(b=20,l=5,r=5,t=40),
                           annotations=[ dict(
                               text="Cliquez sur un nœud pour l'éditer",
                               showarrow=False,
                               xref="paper", yref="paper",
                               x=0.005, y=-0.002,
                               xanchor="left", yanchor="bottom",
                               font=dict(color="gray", size=12)
                           )],
                           xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                           yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)))

        st.plotly_chart(fig, use_container_width=True)

        # Interface pour sélectionner un nœud à éditer
        st.write("**Sélectionner un état à éditer:**")
        selected_state = st.selectbox("État:", list(st.session_state.strategy.states.keys()))
        if st.button("✏️ Éditer cet état"):
            st.session_state.editing_state = selected_state
            st.rerun()

    else:
        st.info("Aucun état dans la stratégie. Créez d'abord des états dans l'onglet 'États'.")

def create_execution_interface():
    """Interface d'exécution de la stratégie."""
    st.subheader("▶️ Exécution de la Stratégie")

    col1, col2 = st.columns([2, 1])

    with col1:
        if st.button("🚀 Exécuter la Stratégie", type="primary"):
            if not st.session_state.strategy.states:
                st.error("Aucun état défini dans la stratégie!")
                return

            with st.spinner("Exécution en cours..."):
                try:
                    # Exécuter la stratégie
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    result = loop.run_until_complete(st.session_state.strategy.execute())
                    loop.close()

                    st.success("✅ Stratégie exécutée avec succès!")
                    st.json(result)

                except Exception as e:
                    st.error(f"❌ Erreur lors de l'exécution: {e}")

    with col2:
        if st.button("⏹️ Arrêter"):
            st.session_state.strategy.stop()
            st.info("Stratégie arrêtée")

        if st.button("🔄 Reset"):
            st.session_state.strategy.reset()
            st.info("Stratégie réinitialisée")

def create_import_export_interface():
    """Interface d'import/export."""
    st.subheader("📁 Import/Export")

    col1, col2 = st.columns(2)

    with col1:
        st.write("**Exporter la stratégie:**")
        if st.button("💾 Exporter en JSON"):
            json_str = st.session_state.strategy.to_json()
            st.download_button(
                label="📥 Télécharger JSON",
                data=json_str,
                file_name=f"{st.session_state.strategy.name}.json",
                mime="application/json"
            )

        # Aperçu JSON
        st.write("**Aperçu JSON:**")
        st.code(st.session_state.strategy.to_json(), language="json")

    with col2:
        st.write("**Importer une stratégie:**")
        uploaded_file = st.file_uploader("Choisir un fichier JSON", type="json")

        if uploaded_file is not None:
            try:
                json_str = uploaded_file.read().decode("utf-8")
                new_strategy = StrategyManager.from_json(json_str)
                st.session_state.strategy = new_strategy
                st.success("✅ Stratégie importée avec succès!")
                st.rerun()
            except Exception as e:
                st.error(f"❌ Erreur lors de l'import: {e}")

def main():
    """Fonction principale de l'application."""
    initialize_session_state()

    # En-tête
    st.markdown('<h1 class="main-header">🤖 Eurobot Strategy Manager</h1>', unsafe_allow_html=True)

    # Sidebar pour la navigation
    with st.sidebar:
        st.header("🎛️ Panneau de Contrôle")

        # Informations sur la stratégie
        st.write(f"**Stratégie:** {st.session_state.strategy.name}")
        st.write(f"**États:** {len(st.session_state.strategy.states)}")
        st.write(f"**État initial:** {st.session_state.strategy.initial_state or 'Non défini'}")

        # Actions rapides
        st.header("⚡ Actions Rapides")

        if st.button("➕ Nouvel État"):
            new_state_name = st.text_input("Nom du nouvel état:", key="new_state_name")
            if new_state_name:
                st.session_state.strategy.add_state(new_state_name)
                st.rerun()

        if st.button("🗑️ Supprimer Stratégie"):
            st.session_state.strategy = StrategyManager("Nouvelle Stratégie")
            st.rerun()

        # Navigation
        st.header("🧭 Navigation")
        page = st.radio("Onglet:", [
            "🏠 Accueil",
            "📝 États",
            "🎨 Éditeur Visuel",
            "▶️ Exécution",
            "📁 Import/Export"
        ])

    # Contenu principal selon l'onglet sélectionné
    if page == "🏠 Accueil":
        st.header("Bienvenue dans l'Éditeur de Stratégies Eurobot!")

        st.write("""
        Cette interface vous permet de créer visuellement des stratégies robotiques pour la compétition Eurobot.

        ### 🚀 Fonctionnalités:
        - **Création visuelle** de machines à états
        - **Glisser-déposer** d'actions et d'événements
        - **Édition de paramètres** en temps réel
        - **Exécution et simulation** des stratégies
        - **Export/Import** en JSON
        - **Visualisation graphique** des stratégies

        ### 📋 Actions disponibles:
        """)

        # Afficher les actions disponibles
        actions = get_available_actions()
        for name, func in actions.items():
            st.write(f"- **{name}**: {func.__doc__.split('.')[0] if func.__doc__ else 'Pas de description'}")

        st.write("### 📡 Événements disponibles:")
        events = get_available_events()
        for name, func in events.items():
            st.write(f"- **{name}**: {func.__doc__.split('.')[0] if func.__doc__ else 'Pas de description'}")

    elif page == "📝 États":
        st.header("Gestion des États")

        # Liste des états existants
        if st.session_state.strategy.states:
            st.write("**États existants:**")
            for state_name, state in st.session_state.strategy.states.items():
                with st.expander(f"🏷️ {state_name} ({len(state.actions)} actions, {len(state.transitions)} transitions)"):
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.write(f"**Actions:** {[action.function for action in state.actions]}")
                        st.write(f"**Transitions:** {[f'{t.event} → {t.to_state}' for t in state.transitions]}")
                    with col2:
                        if st.button("✏️", key=f"edit_{state_name}"):
                            st.session_state.editing_state = state_name
                            st.rerun()
                        if st.button("🗑️", key=f"delete_{state_name}"):
                            del st.session_state.strategy.states[state_name]
                            st.rerun()
        else:
            st.info("Aucun état défini. Créez votre premier état!")

        # Éditeur d'état
        if st.session_state.editing_state:
            create_state_editor(st.session_state.editing_state)
        else:
            st.write("Sélectionnez un état à éditer ou créez-en un nouveau.")

    elif page == "🎨 Éditeur Visuel":
        create_visual_editor()

    elif page == "▶️ Exécution":
        create_execution_interface()

    elif page == "📁 Import/Export":
        create_import_export_interface()

if __name__ == "__main__":
    main()
