"""
Interface graphique avancée avec glisser-déposer pour la création de stratégies Eurobot.

Cette application utilise Streamlit avec des composants personnalisés pour permettre
la création visuelle de stratégies avec glisser-déposer d'actions et d'événements.
"""

import streamlit as st
import streamlit.components.v1 as components
import json
import asyncio
import plotly.graph_objects as go
import plotly.express as px
import networkx as nx
from typing import Dict, List, Any, Optional
import io
import base64
import uuid

from strategy_manager import StrategyManager, ActionCall
from actions import get_action_registry
from events import get_event_registry
from visualizer import StrategyVisualizer

# Configuration de la page
st.set_page_config(
    page_title="Eurobot Strategy Manager - Advanced",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personnalisé avancé
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        background: linear-gradient(90deg, #1f77b4, #ff7f0e);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 2rem;
    }

    .drag-area {
        background-color: #f8f9fa;
        border: 2px dashed #dee2e6;
        border-radius: 0.5rem;
        padding: 2rem;
        text-align: center;
        margin: 1rem 0;
        min-height: 200px;
    }

    .draggable-item {
        background-color: #e3f2fd;
        border: 1px solid #2196f3;
        border-radius: 0.5rem;
        padding: 0.5rem 1rem;
        margin: 0.25rem;
        cursor: grab;
        display: inline-block;
        transition: all 0.3s ease;
    }

    .draggable-item:hover {
        background-color: #bbdefb;
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
    }

    .draggable-item.dragging {
        opacity: 0.5;
        transform: rotate(5deg);
    }

    .state-node {
        background-color: #fff;
        border: 2px solid #1f77b4;
        border-radius: 1rem;
        padding: 1rem;
        margin: 0.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        cursor: move;
        transition: all 0.3s ease;
    }

    .state-node:hover {
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
        transform: translateY(-2px);
    }

    .state-node.selected {
        border-color: #ff7f0e;
        background-color: #fff3e0;
    }

    .action-item {
        background-color: #e8f5e8;
        border-left: 4px solid #4caf50;
        padding: 0.5rem;
        margin: 0.25rem 0;
        border-radius: 0.25rem;
    }

    .event-item {
        background-color: #fff3e0;
        border-left: 4px solid #ff9800;
        padding: 0.5rem;
        margin: 0.25rem 0;
        border-radius: 0.25rem;
    }

    .transition-line {
        stroke: #ff7f0e;
        stroke-width: 3;
        stroke-dasharray: 5,5;
        marker-end: url(#arrowhead);
    }

    .canvas-container {
        background-color: #fafafa;
        border: 1px solid #e0e0e0;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
        min-height: 500px;
        position: relative;
    }

    .toolbar {
        background-color: #f5f5f5;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }

    .property-panel {
        background-color: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
    }

    .status-bar {
        background-color: #e3f2fd;
        border: 1px solid #2196f3;
        border-radius: 0.25rem;
        padding: 0.5rem;
        margin: 0.5rem 0;
        font-size: 0.9rem;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialise l'état de la session Streamlit."""
    if 'strategy' not in st.session_state:
        st.session_state.strategy = StrategyManager("Nouvelle Stratégie")
    if 'selected_node' not in st.session_state:
        st.session_state.selected_node = None
    if 'dragged_item' not in st.session_state:
        st.session_state.dragged_item = None
    if 'canvas_elements' not in st.session_state:
        st.session_state.canvas_elements = {}
    if 'connections' not in st.session_state:
        st.session_state.connections = []
    if 'show_properties' not in st.session_state:
        st.session_state.show_properties = False

def get_available_actions() -> Dict[str, Any]:
    """Retourne la liste des actions disponibles."""
    return get_action_registry()

def get_available_events() -> Dict[str, Any]:
    """Retourne la liste des événements disponibles."""
    return get_event_registry()

def create_drag_drop_interface():
    """Interface de glisser-déposer pour les actions et événements."""
    st.subheader("🎯 Glisser-Déposer Actions & Événements")

    col1, col2 = st.columns([1, 2])

    with col1:
        st.write("**Actions disponibles:**")
        actions = get_available_actions()
        for name, func in actions.items():
            if st.button(f"📦 {name}", key=f"drag_action_{name}", help=func.__doc__.split('.')[0] if func.__doc__ else ""):
                st.session_state.dragged_item = {"type": "action", "name": name, "func": func}
                st.success(f"Action '{name}' sélectionnée pour le glisser-déposer")

        st.write("**Événements disponibles:**")
        events = get_available_events()
        for name, func in events.items():
            if st.button(f"⚡ {name}", key=f"drag_event_{name}", help=func.__doc__.split('.')[0] if func.__doc__ else ""):
                st.session_state.dragged_item = {"type": "event", "name": name, "func": func}
                st.success(f"Événement '{name}' sélectionné pour le glisser-déposer")

    with col2:
        st.write("**Zone de création:**")

        # Zone de glisser-déposer simulée
        if st.session_state.dragged_item:
            item = st.session_state.dragged_item
            st.info(f"Élément sélectionné: {item['type']} '{item['name']}'")

            # Interface pour créer un nouvel état
            st.write("**Créer un nouvel état:**")
            state_name = st.text_input("Nom de l'état:", key="new_state_from_drag")

            if item['type'] == "action":
                # Interface pour les paramètres d'action
                st.write("**Paramètres de l'action:**")
                params = {}

                if item['name'] == "move_toward":
                    col_x, col_y = st.columns(2)
                    with col_x:
                        x = st.number_input("Position X:", value=0, key="drag_move_x")
                    with col_y:
                        y = st.number_input("Position Y:", value=0, key="drag_move_y")
                    params = {"position": (x, y)}

                elif item['name'] == "perform_action":
                    action_name = st.text_input("Nom de l'action:", value="grab", key="drag_action_name")
                    params = {"action_name": action_name}

                elif item['name'] == "wait":
                    seconds = st.number_input("Secondes:", value=1.0, min_value=0.1, key="drag_wait_seconds")
                    params = {"seconds": seconds}

                elif item['name'] == "set_speed":
                    speed = st.number_input("Vitesse:", value=50.0, min_value=0.1, key="drag_speed")
                    params = {"speed": speed}

                elif item['name'] == "rotate":
                    angle = st.number_input("Angle (degrés):", value=90.0, key="drag_angle")
                    params = {"angle": angle}

                if st.button("➕ Créer État avec Action", key="create_state_with_action"):
                    if state_name:
                        new_state = st.session_state.strategy.add_state(state_name)
                        new_state.add_action(item['name'], **params)
                        st.session_state.dragged_item = None
                        st.success(f"État '{state_name}' créé avec l'action '{item['name']}'!")
                        st.rerun()
                    else:
                        st.error("Veuillez entrer un nom d'état")

            elif item['type'] == "event":
                # Interface pour les paramètres d'événement
                st.write("**Paramètres de l'événement:**")
                event_params = {}

                if item['name'] == "position_reached":
                    tolerance = st.number_input("Tolérance:", value=5.0, key="drag_tolerance")
                    event_params = {"tolerance": tolerance}
                elif item['name'] == "timer_elapsed":
                    seconds = st.number_input("Secondes:", value=2.0, key="drag_timer_seconds")
                    event_params = {"seconds": seconds}
                elif item['name'] == "battery_low":
                    threshold = st.number_input("Seuil (%):", value=20.0, key="drag_threshold")
                    event_params = {"threshold": threshold}

                if st.button("➕ Créer État avec Événement", key="create_state_with_event"):
                    if state_name:
                        new_state = st.session_state.strategy.add_state(state_name)
                        st.session_state.dragged_item = None
                        st.success(f"État '{state_name}' créé! Vous pouvez maintenant ajouter des transitions.")
                        st.rerun()
                    else:
                        st.error("Veuillez entrer un nom d'état")
        else:
            st.info("Sélectionnez une action ou un événement pour commencer à créer un état")

def create_visual_canvas():
    """Canvas visuel pour la création de stratégies."""
    st.subheader("🎨 Canvas Visuel")

    # Barre d'outils
    with st.container():
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            if st.button("➕ Nouvel État", key="canvas_new_state"):
                state_name = st.text_input("Nom:", key="canvas_state_name", placeholder="Nom de l'état")
                if state_name:
                    st.session_state.strategy.add_state(state_name)
                    st.rerun()

        with col2:
            if st.button("🔗 Connecter", key="canvas_connect"):
                st.info("Sélectionnez deux états pour les connecter")

        with col3:
            if st.button("🗑️ Supprimer", key="canvas_delete"):
                if st.session_state.selected_node:
                    del st.session_state.strategy.states[st.session_state.selected_node]
                    st.session_state.selected_node = None
                    st.rerun()

        with col4:
            if st.button("🎯 Exécuter", key="canvas_execute"):
                st.session_state.show_execution = True
                st.rerun()

    # Canvas principal
    if st.session_state.strategy.states:
        # Créer le graphe NetworkX
        G = nx.DiGraph()

        # Ajouter les nœuds
        for state_name, state in st.session_state.strategy.states.items():
            G.add_node(state_name,
                      actions=[action.function for action in state.actions],
                      transitions=[(t.event, t.to_state) for t in state.transitions])

        # Ajouter les arêtes
        for state_name, state in st.session_state.strategy.states.items():
            for transition in state.transitions:
                G.add_edge(state_name, transition.to_state,
                          event=transition.event,
                          params=transition.event_params)

        # Calculer la position des nœuds
        pos = nx.spring_layout(G, k=3, iterations=50, seed=42)

        # Créer le graphique interactif
        edge_x = []
        edge_y = []
        edge_info = []

        for edge in G.edges():
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])

            edge_data = G[edge[0]][edge[1]]
            event_info = f"{edge_data['event']}"
            if edge_data['params']:
                params_str = ', '.join([f"{k}={v}" for k, v in edge_data['params'].items()])
                event_info += f"\\n({params_str})"
            edge_info.append(event_info)

        # Trace des arêtes
        edge_trace = go.Scatter(
            x=edge_x, y=edge_y,
            line=dict(width=3, color='#ff7f0e', dash='dash'),
            hoverinfo='none',
            mode='lines',
            name='Transitions'
        )

        # Trace des nœuds
        node_x = []
        node_y = []
        node_text = []
        node_hover = []
        node_colors = []

        for node in G.nodes():
            x, y = pos[node]
            node_x.append(x)
            node_y.append(y)

            state = st.session_state.strategy.states[node]
            actions_text = ', '.join([action.function for action in state.actions])
            node_text.append(f"{node}\\n{actions_text}")

            hover_text = f"État: {node}\\n"
            hover_text += f"Actions: {len(state.actions)}\\n"
            hover_text += f"Transitions: {len(state.transitions)}"
            node_hover.append(hover_text)

            # Couleur selon la sélection
            if node == st.session_state.selected_node:
                node_colors.append('#ff7f0e')
            else:
                node_colors.append('#1f77b4')

        node_trace = go.Scatter(
            x=node_x, y=node_y,
            mode='markers+text',
            hoverinfo='text',
            hovertext=node_hover,
            text=node_text,
            textposition="middle center",
            marker=dict(size=60, color=node_colors, line=dict(width=3, color='white')),
            name='États'
        )

        # Créer la figure
        fig = go.Figure(data=[edge_trace, node_trace],
                       layout=go.Layout(
                           title='Canvas de Création de Stratégie',
                           titlefont_size=16,
                           showlegend=True,
                           hovermode='closest',
                           margin=dict(b=20,l=5,r=5,t=40),
                           xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                           yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                           plot_bgcolor='rgba(0,0,0,0)',
                           paper_bgcolor='rgba(0,0,0,0)'))

        # Rendre le graphique interactif
        st.plotly_chart(fig, use_container_width=True, key="strategy_canvas")

        # Interface pour sélectionner un nœud
        st.write("**Sélectionner un état:**")
        selected_state = st.selectbox("État:", list(st.session_state.strategy.states.keys()),
                                    key="state_selector")

        if st.button("✏️ Éditer cet état"):
            st.session_state.selected_node = selected_state
            st.session_state.show_properties = True
            st.rerun()

    else:
        st.info("Aucun état dans la stratégie. Créez votre premier état!")

def create_properties_panel():
    """Panneau de propriétés pour l'édition des états."""
    if st.session_state.selected_node and st.session_state.show_properties:
        st.subheader(f"⚙️ Propriétés de l'état: {st.session_state.selected_node}")

        state = st.session_state.strategy.states[st.session_state.selected_node]

        # Onglets pour différentes propriétés
        tab1, tab2, tab3 = st.tabs(["📝 Actions", "🔗 Transitions", "⚙️ Paramètres"])

        with tab1:
            st.write("**Actions de l'état:**")

            # Afficher les actions existantes
            for i, action in enumerate(state.actions):
                with st.expander(f"Action {i+1}: {action.function}"):
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.write(f"Fonction: {action.function}")
                        st.write(f"Paramètres: {action.params}")
                    with col2:
                        if st.button("🗑️", key=f"delete_action_{i}"):
                            state.actions.pop(i)
                            st.rerun()

            # Ajouter une nouvelle action
            st.write("**Ajouter une action:**")
            action_func = st.selectbox("Fonction:", list(get_available_actions().keys()),
                                     key=f"new_action_{st.session_state.selected_node}")

            if action_func:
                # Interface pour les paramètres
                params = {}
                if action_func == "move_toward":
                    col_x, col_y = st.columns(2)
                    with col_x:
                        x = st.number_input("Position X:", value=0, key=f"prop_move_x")
                    with col_y:
                        y = st.number_input("Position Y:", value=0, key=f"prop_move_y")
                    params = {"position": (x, y)}
                elif action_func == "perform_action":
                    action_name = st.text_input("Nom de l'action:", value="grab", key=f"prop_action_name")
                    params = {"action_name": action_name}
                elif action_func == "wait":
                    seconds = st.number_input("Secondes:", value=1.0, key=f"prop_wait_seconds")
                    params = {"seconds": seconds}
                elif action_func == "set_speed":
                    speed = st.number_input("Vitesse:", value=50.0, key=f"prop_speed")
                    params = {"speed": speed}
                elif action_func == "rotate":
                    angle = st.number_input("Angle (degrés):", value=90.0, key=f"prop_angle")
                    params = {"angle": angle}

                if st.button("➕ Ajouter Action"):
                    state.add_action(action_func, **params)
                    st.rerun()

        with tab2:
            st.write("**Transitions sortantes:**")

            # Afficher les transitions existantes
            for i, transition in enumerate(state.transitions):
                with st.expander(f"Transition {i+1}: {transition.event} → {transition.to_state}"):
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.write(f"Événement: {transition.event}")
                        st.write(f"Destination: {transition.to_state}")
                        st.write(f"Paramètres: {transition.event_params}")
                    with col2:
                        if st.button("🗑️", key=f"delete_transition_{i}"):
                            state.transitions.pop(i)
                            st.rerun()

            # Ajouter une nouvelle transition
            st.write("**Ajouter une transition:**")
            available_states = [name for name in st.session_state.strategy.states.keys()
                              if name != st.session_state.selected_node]

            if available_states:
                to_state = st.selectbox("État de destination:", available_states,
                                      key=f"transition_to_{st.session_state.selected_node}")
                event = st.selectbox("Événement:", list(get_available_events().keys()),
                                   key=f"transition_event_{st.session_state.selected_node}")

                # Paramètres de l'événement
                event_params = {}
                if event == "position_reached":
                    tolerance = st.number_input("Tolérance:", value=5.0, key=f"transition_tolerance")
                    event_params = {"tolerance": tolerance}
                elif event == "timer_elapsed":
                    seconds = st.number_input("Secondes:", value=2.0, key=f"transition_seconds")
                    event_params = {"seconds": seconds}
                elif event == "battery_low":
                    threshold = st.number_input("Seuil (%):", value=20.0, key=f"transition_threshold")
                    event_params = {"threshold": threshold}

                if st.button("➕ Ajouter Transition"):
                    state.add_transition(event, to_state, event_params)
                    st.rerun()
            else:
                st.info("Aucun autre état disponible pour créer une transition")

        with tab3:
            st.write("**Paramètres généraux de l'état:**")

            # Renommer l'état
            new_name = st.text_input("Nouveau nom:", value=st.session_state.selected_node,
                                   key=f"rename_{st.session_state.selected_node}")
            if st.button("✏️ Renommer") and new_name != st.session_state.selected_node:
                # Mettre à jour le nom dans la stratégie
                old_name = st.session_state.selected_node
                state_obj = st.session_state.strategy.states[old_name]
                state_obj.name = new_name
                st.session_state.strategy.states[new_name] = state_obj
                del st.session_state.strategy.states[old_name]

                # Mettre à jour les références dans les transitions
                for s in st.session_state.strategy.states.values():
                    for t in s.transitions:
                        if t.to_state == old_name:
                            t.to_state = new_name
                        if t.from_state == old_name:
                            t.from_state = new_name

                st.session_state.selected_node = new_name
                st.rerun()

            # Définir comme état initial
            if st.button("🏁 Définir comme état initial"):
                st.session_state.strategy.set_initial_state(st.session_state.selected_node)
                st.success(f"État '{st.session_state.selected_node}' défini comme état initial")

        # Bouton pour fermer le panneau
        if st.button("❌ Fermer le panneau"):
            st.session_state.show_properties = False
            st.session_state.selected_node = None
            st.rerun()

def create_execution_panel():
    """Panneau d'exécution de la stratégie."""
    st.subheader("▶️ Exécution de la Stratégie")

    col1, col2, col3 = st.columns([2, 1, 1])

    with col1:
        if st.button("🚀 Exécuter la Stratégie", type="primary", key="execute_strategy"):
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

                    # Afficher le résultat
                    with st.expander("📊 Résultat de l'exécution"):
                        st.json(result)

                except Exception as e:
                    st.error(f"❌ Erreur lors de l'exécution: {e}")

    with col2:
        if st.button("⏹️ Arrêter", key="stop_strategy"):
            st.session_state.strategy.stop()
            st.info("Stratégie arrêtée")

    with col3:
        if st.button("🔄 Reset", key="reset_strategy"):
            st.session_state.strategy.reset()
            st.info("Stratégie réinitialisée")

    # Afficher l'état actuel de la stratégie
    if st.session_state.strategy.current_state:
        st.info(f"État actuel: {st.session_state.strategy.current_state}")

    # Afficher l'historique d'exécution
    if st.session_state.strategy.execution_history:
        st.write("**Historique d'exécution:**")
        for entry in st.session_state.strategy.execution_history[-5:]:  # Derniers 5
            st.write(f"Iteration {entry['iteration']}: {entry['state']} ({len(entry['actions'])} actions)")

def main():
    """Fonction principale de l'application avancée."""
    initialize_session_state()

    # En-tête
    st.markdown('<h1 class="main-header">🤖 Eurobot Strategy Manager - Advanced</h1>', unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        st.header("🎛️ Panneau de Contrôle")

        # Informations sur la stratégie
        st.write(f"**Stratégie:** {st.session_state.strategy.name}")
        st.write(f"**États:** {len(st.session_state.strategy.states)}")
        st.write(f"**État initial:** {st.session_state.strategy.initial_state or 'Non défini'}")

        # Actions rapides
        st.header("⚡ Actions Rapides")

        if st.button("➕ Nouvel État"):
            new_state_name = st.text_input("Nom du nouvel état:", key="sidebar_new_state")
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
            "🎯 Glisser-Déposer",
            "🎨 Canvas Visuel",
            "▶️ Exécution",
            "📁 Import/Export"
        ])

    # Contenu principal
    if page == "🏠 Accueil":
        st.header("Bienvenue dans l'Éditeur Avancé de Stratégies Eurobot!")

        st.write("""
        Cette interface avancée vous permet de créer visuellement des stratégies robotiques
        avec des fonctionnalités de glisser-déposer et d'édition interactive.

        ### 🚀 Fonctionnalités Avancées:
        - **Glisser-déposer** d'actions et d'événements
        - **Canvas visuel interactif** pour la création de stratégies
        - **Édition en temps réel** des propriétés des états
        - **Connexions visuelles** entre les états
        - **Exécution et simulation** en temps réel
        - **Export/Import** en JSON
        - **Visualisation graphique** avancée
        """)

        # Statistiques de la stratégie
        if st.session_state.strategy.states:
            st.write("### 📊 Statistiques de la Stratégie Actuelle:")
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("États", len(st.session_state.strategy.states))

            with col2:
                total_actions = sum(len(state.actions) for state in st.session_state.strategy.states.values())
                st.metric("Actions Total", total_actions)

            with col3:
                total_transitions = sum(len(state.transitions) for state in st.session_state.strategy.states.values())
                st.metric("Transitions", total_transitions)

    elif page == "🎯 Glisser-Déposer":
        create_drag_drop_interface()

    elif page == "🎨 Canvas Visuel":
        create_visual_canvas()
        create_properties_panel()

    elif page == "▶️ Exécution":
        create_execution_panel()

    elif page == "📁 Import/Export":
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

if __name__ == "__main__":
    main()
