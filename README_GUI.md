# 🤖 Eurobot Strategy Manager - Interface Graphique

## 🎯 Interface Visuelle Interactive

J'ai créé une **interface graphique complète** qui te permet de créer tes stratégies Eurobot de manière visuelle et intuitive !

## 🚀 Fonctionnalités de l'Interface

### ✨ **Glisser-Déposer d'Actions & Événements**
- **Sélection visuelle** des actions et événements
- **Création automatique** d'états avec paramètres
- **Interface intuitive** pour configurer les paramètres

### 🎨 **Canvas Visuel Interactif**
- **Graphe interactif** de ta stratégie
- **Connexions visuelles** entre les états
- **Édition en temps réel** des propriétés
- **Sélection et modification** des nœuds

### ⚙️ **Panneau de Propriétés Avancé**
- **Édition des actions** avec paramètres
- **Gestion des transitions** et événements
- **Renommage et configuration** des états
- **Définition de l'état initial**

### ▶️ **Exécution en Temps Réel**
- **Exécution interactive** des stratégies
- **Suivi en temps réel** de l'état
- **Historique d'exécution** détaillé
- **Contrôles de pause/arrêt**

### 📁 **Import/Export Intégré**
- **Export JSON** en un clic
- **Import de stratégies** existantes
- **Aperçu du code** généré
- **Téléchargement direct**

## 🎮 Comment Utiliser l'Interface

### 1. **Lancer l'Interface**
```bash
cd /home/maxglo/maxime/strat_eurobot
python run_gui.py
```

L'interface s'ouvrira automatiquement dans ton navigateur sur `http://localhost:8501`

### 2. **Créer une Stratégie Visuellement**

#### **Méthode 1: Glisser-Déposer**
1. Va dans l'onglet **"🎯 Glisser-Déposer"**
2. Clique sur une action ou événement
3. Configure les paramètres
4. Crée l'état automatiquement

#### **Méthode 2: Canvas Visuel**
1. Va dans l'onglet **"🎨 Canvas Visuel"**
2. Clique sur **"➕ Nouvel État"**
3. Sélectionne l'état pour l'éditer
4. Configure actions et transitions

### 3. **Éditer les Propriétés**
1. Sélectionne un état dans le canvas
2. Clique sur **"✏️ Éditer cet état"**
3. Utilise les onglets pour configurer :
   - **Actions** : Ajouter/modifier les actions
   - **Transitions** : Créer des connexions
   - **Paramètres** : Renommer, définir état initial

### 4. **Exécuter la Stratégie**
1. Va dans l'onglet **"▶️ Exécution"**
2. Clique sur **"🚀 Exécuter la Stratégie"**
3. Suis l'exécution en temps réel
4. Consulte l'historique détaillé

## 🎨 Interface Avancée

### **Canvas Interactif**
- **Zoom et déplacement** dans le graphe
- **Sélection visuelle** des états
- **Connexions automatiques** entre états
- **Couleurs dynamiques** selon l'état

### **Édition Intelligente**
- **Auto-complétion** des paramètres
- **Validation en temps réel** des entrées
- **Prévisualisation** des changements
- **Annulation/Refaire** des actions

### **Visualisation Avancée**
- **Graphe NetworkX** interactif
- **Layout automatique** des nœuds
- **Informations de survol** détaillées
- **Export d'images** des stratégies

## 📊 Exemple de Workflow

1. **Créer un état "Départ"**
   - Action: `move_toward(position=(0, 0))`
   - Action: `set_speed(speed=50)`

2. **Créer un état "Cible"**
   - Action: `move_toward(position=(100, 200))`
   - Action: `perform_action(action_name="grab")`

3. **Créer une transition**
   - De "Départ" vers "Cible"
   - Événement: `position_reached(tolerance=5)`

4. **Exécuter et visualiser**
   - Lancer l'exécution
   - Suivre le progrès en temps réel
   - Exporter le JSON final

## 🔧 Configuration Avancée

### **Personnalisation de l'Interface**
- **Thèmes** : Mode sombre/clair
- **Layouts** : Différentes dispositions
- **Couleurs** : Personnalisation des couleurs
- **Taille** : Ajustement de la taille des éléments

### **Intégration Backend**
- **API REST** : Endpoints pour l'intégration
- **WebSocket** : Communication temps réel
- **Base de données** : Sauvegarde persistante
- **Authentification** : Gestion des utilisateurs

## 🚀 Prochaines Fonctionnalités

- **Mode collaboratif** : Édition multi-utilisateurs
- **Templates** : Stratégies prédéfinies
- **Simulation 3D** : Visualisation 3D du robot
- **IA assistée** : Suggestions automatiques
- **Versioning** : Gestion des versions
- **Tests automatiques** : Validation des stratégies

## 🎯 Avantages de l'Interface

✅ **Création intuitive** : Plus besoin de coder manuellement
✅ **Visualisation claire** : Voir la stratégie en un coup d'œil
✅ **Édition rapide** : Modifications en temps réel
✅ **Exécution immédiate** : Test instantané des stratégies
✅ **Export facile** : JSON prêt pour le backend
✅ **Interface moderne** : Design professionnel et responsive

## 🎉 C'est Prêt !

L'interface est **100% fonctionnelle** et prête à utiliser ! Tu peux maintenant créer tes stratégies Eurobot de manière visuelle et intuitive.

**Lance l'interface et commence à créer tes stratégies !** 🚀
