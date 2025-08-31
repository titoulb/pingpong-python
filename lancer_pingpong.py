#!/usr/bin/env python3
"""
🏓 Lanceur automatique du jeu Ping-Pong Avancé
Essaie d'abord la version Pygame, puis se rabat sur Tkinter si nécessaire.
"""

import sys
import subprocess

def installer_pygame():
    """Tente d'installer pygame automatiquement"""
    print("📦 Tentative d'installation automatique de Pygame...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pygame==2.5.2"])
        print("✅ Pygame installé avec succès!")
        return True
    except subprocess.CalledProcessError:
        print("❌ Impossible d'installer Pygame automatiquement")
        return False
    except FileNotFoundError:
        print("❌ pip n'est pas disponible")
        return False

def lancer_version_pygame():
    """Lance la version Pygame du jeu"""
    try:
        import pygame
        print("🎮 Lancement de la version Pygame (complète)...")
        print("=" * 50)
        
        # Importer et lancer le jeu Pygame
        exec(open('pingpong.py').read())
        return True
        
    except ImportError:
        print("❌ Pygame n'est pas installé")
        
        # Demander si on veut installer pygame
        reponse = input("Voulez-vous installer Pygame automatiquement ? (o/n): ").lower().strip()
        if reponse in ['o', 'oui', 'y', 'yes']:
            if installer_pygame():
                try:
                    import pygame
                    print("🎮 Lancement de la version Pygame (complète)...")
                    exec(open('pingpong.py').read())
                    return True
                except ImportError:
                    print("❌ L'installation de Pygame a échoué")
        
        return False
    
    except FileNotFoundError:
        print("❌ Le fichier pingpong.py n'a pas été trouvé")
        return False
    except Exception as e:
        print(f"❌ Erreur lors du lancement de la version Pygame: {e}")
        return False

def lancer_version_tkinter():
    """Lance la version Tkinter du jeu"""
    try:
        import tkinter
        print("🖼️ Lancement de la version Tkinter (simplifiée)...")
        print("=" * 50)
        
        # Importer et lancer le jeu Tkinter
        exec(open('pingpong_tkinter.py').read())
        return True
        
    except ImportError:
        print("❌ Tkinter n'est pas disponible (installation Python incomplète)")
        return False
    except FileNotFoundError:
        print("❌ Le fichier pingpong_tkinter.py n'a pas été trouvé")
        return False
    except Exception as e:
        print(f"❌ Erreur lors du lancement de la version Tkinter: {e}")
        return False

def main():
    """Fonction principale du lanceur"""
    print("🏓 PING-PONG AVANCÉ - Lanceur Automatique")
    print("=" * 50)
    print("Ce script va essayer de lancer la meilleure version disponible du jeu.")
    print()
    
    # Essayer d'abord la version Pygame (complète)
    print("🔍 Vérification de Pygame...")
    if lancer_version_pygame():
        return
    
    print("\n" + "=" * 50)
    print("🔄 Basculement vers la version Tkinter...")
    print()
    
    # Si Pygame échoue, essayer Tkinter
    if lancer_version_tkinter():
        return
    
    # Si tout échoue
    print("\n" + "=" * 50)
    print("❌ ERREUR: Impossible de lancer le jeu")
    print()
    print("Solutions possibles:")
    print("1. Installer Python correctement avec Tkinter inclus")
    print("2. Installer Pygame manuellement: pip install pygame")
    print("3. Vérifier que tous les fichiers du jeu sont présents")
    print()
    input("Appuyez sur Entrée pour fermer...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Fermeture du lanceur...")
    except Exception as e:
        print(f"\n❌ Erreur inattendue: {e}")
        input("Appuyez sur Entrée pour fermer...")
