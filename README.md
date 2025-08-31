# 🏓 Ping-Pong Avancé en Python

Un jeu de ping-pong moderne et complet créé avec Pygame, featuring une interface élégante, IA intelligente, effets visuels et sonores.

## ✨ Fonctionnalités Principales

### 🎮 Modes de Jeu
- **Mode 2 Joueurs** - Affrontement local classique
- **Mode IA Facile** - IA avec 80% de précision, idéale pour débuter
- **Mode IA Moyen** - IA avec 90% de précision et anticipation basique
- **Mode IA Difficile** - IA avec 95% de précision et prédiction avancée

### 🎨 Interface & Effets Visuels
- **Menu interactif** avec navigation fluide
- **Fond dégradé** dynamique
- **Effets de particules** lors des collisions
- **Traînée de balle** pour un effet visuel moderne
- **Effets de brillance** sur tous les objets
- **Écrans de pause et victoire** stylisés

### 🔊 Audio
- **Sons synthétiques** générés dynamiquement
- **Effets sonores** pour collisions raquette/mur/score
- **Option de désactivation** des sons dans le menu

### 🏆 Gameplay
- **Système de victoire** - Premier à 5 points gagne
- **Physique réaliste** avec variations d'angles
- **60 FPS** pour une expérience ultra-fluide
- **Contrôles responsifs** et précis

## 🚀 Installation et Lancement

### 🎯 Méthode Automatique (Recommandée)

**Lanceur intelligent** qui choisit automatiquement la meilleure version :

```bash
python lancer_pingpong.py
```

Ou double-cliquez sur `installer_et_lancer.bat` (Windows)

### 🎮 Deux Versions Disponibles

#### Version Pygame (Complète) - `pingpong.py`
- ✨ **Effets visuels avancés** : particules, traînée, pulsations
- 🔊 **Sons synthétiques** générés en temps réel  
- 🎨 **Graphismes premium** avec dégradés fluides
- ⚡ **Performance optimale** à 60 FPS

**Prérequis :** `pip install pygame==2.5.2`

#### Version Tkinter (Universelle) - `pingpong_tkinter.py`
- 🖼️ **Fonctionne partout** - Tkinter inclus avec Python
- 🎮 **Toutes les fonctionnalités de jeu** : IA, modes, menu
- 🚀 **Installation zéro** - Prêt à jouer immédiatement
- 💡 **Solution de secours** si Pygame pose problème

**Prérequis :** Aucun - Python suffit !

## 🎯 Comment jouer

**Lancement automatique :**
```bash
python lancer_pingpong.py
```

**Ou directement :**
```bash
python pingpong.py        # Version Pygame (si installé)
python pingpong_tkinter.py # Version Tkinter (toujours disponible)
```

### 🧭 Navigation dans le Menu
- `↑` / `↓` : Naviguer entre les options
- `ENTRÉE` / `ESPACE` : Sélectionner une option
- Choisissez votre mode de jeu préféré !

### 🎮 Contrôles en Jeu

**Mode 2 Joueurs :**
- **Joueur 1 (Raquette bleue)** : `W` (monter) / `S` (descendre)
- **Joueur 2 (Raquette rouge)** : `↑` (monter) / `↓` (descendre)

**Mode IA :**
- **Joueur** : `W` (monter) / `S` (descendre)
- **IA** : Contrôlée automatiquement selon la difficulté

### ⌨️ Commandes Générales
- `ESPACE` : Pause/Reprendre la partie
- `R` : Redémarrer la partie
- `ÉCHAP` : Retour au menu principal
- `Fermer la fenêtre` : Quitter le jeu

### 🏆 Règles
- Premier joueur à atteindre **5 points** gagne la partie
- La balle change de trajectoire selon l'endroit où elle touche la raquette
- En mode IA, testez les différents niveaux de difficulté !

## 🎨 Caractéristiques Techniques

- **Résolution** : 800x600 pixels optimisée
- **Framerate** : 60 FPS constant pour une fluidité parfaite
- **Physique** : Collision détaillée avec variation d'angle réaliste
- **Graphismes** : Effets de particules, traînée, brillance et dégradés
- **Audio** : Sons synthétiques générés en temps réel
- **IA** : Algorithmes de prédiction de trajectoire avancés
- **Architecture** : Code modulaire et extensible

## 🛠️ Structure du Code

### Classes Principales
- **`SonManager`** : Gestion des effets sonores synthétiques
- **`Particule`** : Système de particules pour les effets visuels
- **`Raquette`** : Gestion des raquettes avec effets visuels
- **`Balle`** : Physique avancée avec traînée et particules
- **`JeuPingPong`** : Moteur principal avec états de jeu multiples

### Fonctionnalités Avancées
- **États de jeu** : Menu, Jeu, Pause, Game Over
- **IA adaptative** : 3 niveaux avec algorithmes différents
- **Effets visuels** : Particules, traînée, pulsations
- **Interface moderne** : Menus navigables avec feedback visuel

## 🚀 Fonctionnalités à Venir

Idées pour étendre le jeu :
- 🎵 Musique de fond
- 🌟 Power-ups et bonus
- 📊 Statistiques de jeu
- 🎨 Thèmes visuels personnalisables
- 🌐 Mode multijoueur en réseau
- 🏅 Système de classements

## 🎊 Amusez-vous bien !

Le premier à 5 points gagne ! Défiez l'IA ou affrontez un ami dans ce ping-pong nouvelle génération ! 🏓✨
