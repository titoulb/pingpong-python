# 🏓 Instructions d'Installation et de Lancement

## 🚀 Méthodes de Lancement

### Option 1: Lanceur Automatique (Recommandé)

**Toutes plateformes :**
```bash
python lancer_pingpong.py
```

**Windows (double-clic) :**
- `installer_et_lancer.bat`
- Ou `lancer_jeu.ps1` dans PowerShell

**Le lanceur intelligent va :**
1. Essayer la version Pygame (complète) si disponible
2. Proposer d'installer Pygame automatiquement
3. Se rabattre sur la version Tkinter (universelle) si besoin
4. Lancer automatiquement la meilleure version disponible

### Option 2: Lancement Direct

**Version Pygame (complète avec effets) :**
```bash
pip install pygame==2.5.2  # Une seule fois
python pingpong.py
```

**Version Tkinter (universelle, aucune installation) :**
```bash
python pingpong_tkinter.py  # Fonctionne immédiatement
```

### Option 3: Installation Manuelle Python

1. **Installer Python** (si pas déjà fait) :
   - Allez sur https://www.python.org/downloads/
   - Téléchargez Python 3.8 ou plus récent
   - ⚠️ **IMPORTANT** : Cochez "Add Python to PATH" lors de l'installation

2. **Choisir votre version** :
   - **Pygame** (recommandé) : `pip install pygame==2.5.2` puis `python pingpong.py`
   - **Tkinter** (universel) : `python pingpong_tkinter.py` (aucune installation requise)

## 🎮 Contrôles du Jeu

### Menu Principal
- `↑` / `↓` : Naviguer
- `ENTRÉE` / `ESPACE` : Sélectionner

### En Jeu
- **Joueur 1** : `W` (haut) / `S` (bas)
- **Joueur 2** : `↑` (haut) / `↓` (bas)
- **Pause** : `ESPACE`
- **Reset** : `R`
- **Menu** : `ÉCHAP`

## 🤖 Modes de Jeu

1. **2 Joueurs** - Mode classique
2. **IA Facile** - Parfait pour débuter (80% précision)
3. **IA Moyen** - Défi modéré (90% précision + anticipation)
4. **IA Difficile** - Pour les experts (95% précision + prédiction avancée)

## 🏆 Règles

- Premier à **5 points** gagne
- La balle change d'angle selon l'impact sur la raquette
- Effets visuels et sonores pour une expérience immersive

## 🔧 Dépannage

### "Python est introuvable"
- Python n'est pas installé ou pas dans le PATH
- Réinstallez Python en cochant "Add Python to PATH"

### "No module named 'pygame'"
- Pygame n'est pas installé
- Exécutez : `pip install pygame`

### Le jeu ne se lance pas
- Vérifiez que tous les fichiers sont dans le même dossier
- Assurez-vous que Python 3.8+ est installé

### Sons ne fonctionnent pas
- C'est normal, les sons sont générés synthétiquement
- Vous pouvez les désactiver dans le menu si nécessaire

## 📁 Fichiers du Projet

- `pingpong.py` - Jeu principal
- `requirements.txt` - Dépendances
- `README.md` - Documentation complète
- `installer_et_lancer.bat` - Script Windows
- `lancer_jeu.ps1` - Script PowerShell
- `INSTRUCTIONS.md` - Ce fichier

## ❤️ Amusez-vous bien !

Profitez de ce ping-pong nouvelle génération avec ses effets visuels, son IA intelligente et ses multiples modes de jeu !

---
*Créé avec ❤️ par Titouan en Python + Pygame*

