import tkinter as tk
from tkinter import messagebox
import random
import math
import time

# Constantes du jeu
LARGEUR = 800
HAUTEUR = 600
BLANC = "#FFFFFF"
NOIR = "#000000"
BLEU = "#0064FF"
ROUGE = "#FF6464"
VERT = "#64FF64"
JAUNE = "#FFFF64"
VIOLET = "#C864FF"
ORANGE = "#FFA500"

# Vitesses
VITESSE_RAQUETTE = 7
VITESSE_BALLE_X = 5
VITESSE_BALLE_Y = 5

# États du jeu
MENU = 0
JEU = 1
PAUSE = 2
GAME_OVER = 3

# Modes de jeu
MODE_2_JOUEURS = 0
MODE_IA_FACILE = 1
MODE_IA_MOYEN = 2
MODE_IA_DIFFICILE = 3
MODE_LABYRINTHE = 4

# Types de bonus
BONUS_MULTI_BALLES = "multi_balles"
BONUS_VITESSE = "vitesse"
BONUS_RAQUETTE_GRANDE = "raquette_grande"
BONUS_RALENTI = "ralenti"
BONUS_DOUBLE_BALLES = "double_balles"

class Obstacle:
    def __init__(self, x, y, largeur, hauteur):
        self.x = x
        self.y = y
        self.largeur = largeur
        self.hauteur = hauteur
        self.couleur = "#8B4513"  # Marron pour les murs
        self.couleur_contour = "#654321"  # Marron plus foncé
    
    def collision_avec_balle(self, balle):
        """Vérifie la collision avec une balle"""
        # Vérification plus précise avec une petite marge
        marge = 1
        return (balle.x + balle.rayon > self.x - marge and 
                balle.x - balle.rayon < self.x + self.largeur + marge and
                balle.y + balle.rayon > self.y - marge and 
                balle.y - balle.rayon < self.y + self.hauteur + marge)
    
    def dessiner(self, canvas):
        """Dessine l'obstacle avec un effet 3D"""
        # Ombre
        canvas.create_rectangle(self.x + 2, self.y + 2, 
                               self.x + self.largeur + 2, self.y + self.hauteur + 2,
                               fill="#333333", outline="")
        
        # Corps principal
        canvas.create_rectangle(self.x, self.y, 
                               self.x + self.largeur, self.y + self.hauteur,
                               fill=self.couleur, outline=self.couleur_contour, width=2)
        
        # Effet de brillance (haut et gauche)
        canvas.create_line(self.x, self.y, self.x + self.largeur, self.y,
                          fill="#D2B48C", width=2)  # Ligne du haut claire
        canvas.create_line(self.x, self.y, self.x, self.y + self.hauteur,
                          fill="#D2B48C", width=2)  # Ligne de gauche claire

class ParticulePoing:
    def __init__(self, x, y, couleur_joueur):
        self.x = x
        self.y = y
        self.vitesse_x = random.uniform(-8, 8)
        self.vitesse_y = random.uniform(-8, 8)
        self.vie = 60  # 1 seconde
        self.vie_max = 60
        self.taille = random.randint(3, 8)
        self.couleur = couleur_joueur
        self.gravite = 0.2
        
        # Couleurs variées pour l'explosion
        couleurs_explosion = [couleur_joueur, BLANC, JAUNE, ORANGE]
        self.couleur = random.choice(couleurs_explosion)
    
    def update(self):
        self.x += self.vitesse_x
        self.y += self.vitesse_y
        self.vitesse_y += self.gravite  # Effet de gravité
        self.vitesse_x *= 0.98  # Friction
        self.vie -= 1
        
        # Rebond sur les bords
        if self.x < 0 or self.x > LARGEUR:
            self.vitesse_x *= -0.7
        if self.y > HAUTEUR:
            self.vitesse_y *= -0.7
            self.y = HAUTEUR
    
    def dessiner(self, canvas):
        if self.vie > 0:
            alpha = self.vie / self.vie_max
            taille_actuelle = max(1, int(self.taille * alpha))
            
            # Particule principale
            canvas.create_oval(self.x - taille_actuelle, self.y - taille_actuelle,
                             self.x + taille_actuelle, self.y + taille_actuelle,
                             fill=self.couleur, outline="")
            
            # Effet de brillance
            if taille_actuelle > 2:
                canvas.create_oval(self.x - 1, self.y - 1, self.x + 1, self.y + 1,
                                 fill=BLANC, outline="")
    
    def est_vivante(self):
        return self.vie > 0

class Bonus:
    def __init__(self, x, y, type_bonus):
        self.x = x
        self.y = y
        self.type = type_bonus
        self.rayon = 15
        self.temps_vie = 300  # 5 secondes à 60 FPS
        self.temps_creation = 0
        self.actif = True
        
        # Définir les propriétés selon le type
        if type_bonus == BONUS_MULTI_BALLES:
            self.couleur = JAUNE
            self.symbole = "×3"
            self.nom = "Multi-Balles"
        elif type_bonus == BONUS_VITESSE:
            self.couleur = ROUGE
            self.symbole = "⚡"
            self.nom = "Vitesse+"
        elif type_bonus == BONUS_RAQUETTE_GRANDE:
            self.couleur = VERT
            self.symbole = "↕"
            self.nom = "Raquette+"
        elif type_bonus == BONUS_RALENTI:
            self.couleur = BLEU
            self.symbole = "⏱"
            self.nom = "Ralenti"
        elif type_bonus == BONUS_DOUBLE_BALLES:
            self.couleur = VIOLET
            self.symbole = "×2"
            self.nom = "Double Balles"
    
    def update(self):
        self.temps_creation += 1
        if self.temps_creation >= self.temps_vie:
            self.actif = False
    
    def collision_avec_balle(self, balle):
        """Vérifie la collision avec une balle"""
        distance = math.sqrt((self.x - balle.x)**2 + (self.y - balle.y)**2)
        return distance < (self.rayon + balle.rayon)
    
    def dessiner(self, canvas):
        if not self.actif:
            return
            
        # Effet de pulsation
        pulse = abs(math.sin(self.temps_creation * 0.2)) * 3
        rayon_pulse = self.rayon + pulse
        
        # Cercle externe pulsant
        canvas.create_oval(self.x - rayon_pulse, self.y - rayon_pulse,
                          self.x + rayon_pulse, self.y + rayon_pulse,
                          fill="", outline=self.couleur, width=2)
        
        # Cercle principal
        canvas.create_oval(self.x - self.rayon, self.y - self.rayon,
                          self.x + self.rayon, self.y + self.rayon,
                          fill=self.couleur, outline=BLANC, width=2)
        
        # Symbole au centre avec meilleur contraste
        if self.type == BONUS_MULTI_BALLES:
            # Pour le bonus jaune, créer un contour noir pour plus de visibilité
            for dx in [-1, 0, 1]:
                for dy in [-1, 0, 1]:
                    if dx != 0 or dy != 0:  # Contour
                        canvas.create_text(self.x + dx, self.y + dy, text=self.symbole,
                                          fill=NOIR, font=("Arial", 14, "bold"))
            # Texte principal en blanc
            canvas.create_text(self.x, self.y, text=self.symbole,
                              fill=BLANC, font=("Arial", 14, "bold"))
        else:
            # Pour les autres bonus, garder le blanc
            canvas.create_text(self.x, self.y, text=self.symbole,
                              fill=BLANC, font=("Arial", 12, "bold"))

class Raquette:
    def __init__(self, x, y, couleur=BLANC):
        self.x = x
        self.y = y
        self.largeur = 15
        self.hauteur = 80
        self.hauteur_originale = 80
        self.vitesse = VITESSE_RAQUETTE
        self.couleur = couleur
        self.temps_bonus_grande = 0
    
    def monter(self):
        if self.y > 0:
            self.y -= self.vitesse
    
    def descendre(self):
        if self.y < HAUTEUR - self.hauteur:
            self.y += self.vitesse
    
    def update(self):
        # Gérer l'effet de raquette grande
        if self.temps_bonus_grande > 0:
            self.temps_bonus_grande -= 1
            if self.temps_bonus_grande == 0:
                self.hauteur = self.hauteur_originale
    
    def activer_bonus_grande(self):
        self.hauteur = 120  # 50% plus grande
        self.temps_bonus_grande = 600  # 10 secondes
    
    def dessiner(self, canvas):
        # Dessiner la raquette avec un effet de dégradé
        self.dessiner_avec_degrade(canvas)
        
        # Contour blanc pour définir les bords
        canvas.create_rectangle(self.x, self.y, self.x + self.largeur, self.y + self.hauteur, 
                               fill="", outline=BLANC, width=2)
        
        # Effet de brillance sur le haut
        canvas.create_rectangle(self.x + 2, self.y + 2, self.x + self.largeur - 2, self.y + 15, 
                               fill=BLANC, outline="")
        
        # Effet de brillance sur le côté gauche
        canvas.create_rectangle(self.x + 2, self.y + 2, self.x + 5, self.y + self.hauteur - 2, 
                               fill=BLANC, outline="")
    
    def dessiner_avec_degrade(self, canvas):
        """Dessine la raquette avec un effet de dégradé"""
        # Nombre de bandes pour simuler le dégradé
        nb_bandes = 15
        hauteur_bande = self.hauteur / nb_bandes
        
        for i in range(nb_bandes):
            # Calculer la progression du dégradé (0 à 1)
            progression = i / (nb_bandes - 1)
            
            # Position de la bande
            y_bande = self.y + i * hauteur_bande
            
            # Calculer la couleur dégradée
            couleur_degrade = self.calculer_couleur_degrade(progression)
            
            # Dessiner la bande
            canvas.create_rectangle(
                self.x, y_bande,
                self.x + self.largeur, y_bande + hauteur_bande + 1,  # +1 pour éviter les gaps
                fill=couleur_degrade, outline=""
            )
    
    def calculer_couleur_degrade(self, progression):
        """Calcule la couleur pour le dégradé selon la progression (0 à 1)"""
        if self.couleur == BLEU:
            # Dégradé bleu : du bleu clair au bleu foncé
            r = int(100 + (0 - 100) * progression)      # 100 -> 0
            g = int(150 + (50 - 150) * progression)     # 150 -> 50  
            b = int(255 + (200 - 255) * progression)    # 255 -> 200
        elif self.couleur == ROUGE:
            # Dégradé rouge : du rouge clair au rouge foncé
            r = int(255 + (150 - 255) * progression)    # 255 -> 150
            g = int(100 + (0 - 100) * progression)      # 100 -> 0
            b = int(100 + (0 - 100) * progression)      # 100 -> 0
        else:
            # Dégradé blanc/gris par défaut
            intensite = int(255 + (150 - 255) * progression)  # 255 -> 150
            r = g = b = intensite
        
        # S'assurer que les valeurs sont dans la plage [0, 255]
        r = max(0, min(255, r))
        g = max(0, min(255, g))
        b = max(0, min(255, b))
        
        return f"#{r:02x}{g:02x}{b:02x}"

class Balle:
    def __init__(self):
        self.x = LARGEUR // 2
        self.y = HAUTEUR // 2
        self.rayon = 10
        self.vitesse_x = VITESSE_BALLE_X * random.choice([-1, 1])
        self.vitesse_y = VITESSE_BALLE_Y * random.choice([-1, 1])
        self.couleur = BLANC
        self.trail = []  # Traînée de la balle
        self.particules = []  # Particules d'effet
        self.temps = 0  # Pour les effets animés
        self.nb_collisions = 0  # Compteur de collisions pour accélération
        self.dernier_joueur = None  # "gauche" ou "droite" - qui a touché en dernier
    
    def bouger(self):
        # Ajouter position actuelle à la traînée
        self.trail.append((self.x, self.y))
        if len(self.trail) > 12:
            self.trail.pop(0)
        
        self.x += self.vitesse_x
        self.y += self.vitesse_y
        self.temps += 1
        
        # Collision avec les bords haut et bas
        if self.y <= self.rayon or self.y >= HAUTEUR - self.rayon:
            self.vitesse_y = -self.vitesse_y
            self.creer_particules_collision()
        
        # Mettre à jour les particules
        self.mettre_a_jour_particules()
    
    def creer_particules_collision(self):
        """Crée des particules lors d'une collision"""
        for _ in range(6):
            particule = {
                'x': self.x + random.randint(-5, 5),
                'y': self.y + random.randint(-5, 5),
                'vx': random.uniform(-3, 3),
                'vy': random.uniform(-3, 3),
                'vie': 20,
                'vie_max': 20,
                'couleur': random.choice([JAUNE, ORANGE, BLANC])
            }
            self.particules.append(particule)
    
    def mettre_a_jour_particules(self):
        """Met à jour et nettoie les particules"""
        for particule in self.particules[:]:
            particule['x'] += particule['vx']
            particule['y'] += particule['vy']
            particule['vie'] -= 1
            particule['vx'] *= 0.95  # Ralentissement
            particule['vy'] *= 0.95
            
            if particule['vie'] <= 0:
                self.particules.remove(particule)
    
    def reinitialiser(self):
        self.x = LARGEUR // 2
        self.y = HAUTEUR // 2
        self.vitesse_x = VITESSE_BALLE_X * random.choice([-1, 1])
        self.vitesse_y = VITESSE_BALLE_Y * random.choice([-1, 1])
        self.trail.clear()
        self.particules.clear()
        self.temps = 0
        self.nb_collisions = 0
        self.dernier_joueur = None
    
    def dessiner(self, canvas):
        # Dessiner la traînée améliorée
        for i, (x, y) in enumerate(self.trail):
            alpha = i / len(self.trail)
            taille = int(self.rayon * alpha * 0.7)
            if taille > 0:
                # Couleur dégradée pour la traînée
                intensite = int(alpha * 255)
                couleur_trail = f"#{intensite:02x}{intensite:02x}{255:02x}"
                canvas.create_oval(x - taille, y - taille, x + taille, y + taille, 
                                 fill=couleur_trail, outline="")
        
        # Dessiner les particules
        for particule in self.particules:
            alpha = particule['vie'] / particule['vie_max']
            taille = max(1, int(3 * alpha))
            canvas.create_oval(particule['x'] - taille, particule['y'] - taille,
                             particule['x'] + taille, particule['y'] + taille,
                             fill=particule['couleur'], outline="")
        
        # Effet de pulsation sur la balle
        pulse = abs(math.sin(self.temps * 0.2)) * 3
        rayon_pulse = self.rayon + pulse
        
        # Cercle de pulsation externe
        canvas.create_oval(self.x - rayon_pulse, self.y - rayon_pulse, 
                          self.x + rayon_pulse, self.y + rayon_pulse, 
                          fill="", outline=BLANC, width=1)
        
        # Dessiner la balle principale avec base blanche
        canvas.create_oval(self.x - self.rayon, self.y - self.rayon, 
                          self.x + self.rayon, self.y + self.rayon, 
                          fill=BLANC, outline="")
        
        # Ajouter les motifs de volley-ball
        self.dessiner_motifs_volley(canvas)
        
        # Contour de la balle
        canvas.create_oval(self.x - self.rayon, self.y - self.rayon, 
                          self.x + self.rayon, self.y + self.rayon, 
                          fill="", outline="#333333", width=2)
        
        # Effet de brillance principal
        canvas.create_oval(self.x - 4, self.y - 4, self.x + 2, self.y + 2, 
                          fill=BLANC, outline="")
        
        # Point de brillance secondaire
        canvas.create_oval(self.x + 2, self.y + 2, self.x + 4, self.y + 4, 
                          fill="#DDDDDD", outline="")
    
    def dessiner_motifs_volley(self, canvas):
        """Dessine les motifs caractéristiques d'une balle de volley"""
        # Angle de rotation basé sur le mouvement de la balle
        angle_rotation = math.atan2(self.vitesse_y, self.vitesse_x) + self.temps * 0.05
        
        # Couleurs des sections de volley
        couleurs_sections = ["#FF6B6B", "#4ECDC4", "#FFD93D"]  # Rouge, Bleu-vert, Jaune
        
        # Dessiner 3 sections colorées
        for i in range(3):
            angle_section = angle_rotation + (i * 2 * math.pi / 3)
            couleur = couleurs_sections[i]
            self.dessiner_section_volley(canvas, angle_section, couleur)
        
        # Dessiner les lignes caractéristiques
        self.dessiner_lignes_volley(canvas, angle_rotation)
    
    def dessiner_section_volley(self, canvas, angle, couleur):
        """Dessine une section colorée du volley"""
        # Créer les points pour une section en forme de croissant
        points = []
        centre_x, centre_y = self.x, self.y
        
        # Arc externe
        for a in range(-60, 61, 15):
            angle_point = angle + math.radians(a)
            rayon_ext = self.rayon * 0.9
            x = centre_x + rayon_ext * math.cos(angle_point)
            y = centre_y + rayon_ext * math.sin(angle_point)
            points.extend([x, y])
        
        # Arc interne (plus petit rayon)
        for a in range(60, -61, -15):
            angle_point = angle + math.radians(a)
            rayon_int = self.rayon * 0.4
            x = centre_x + rayon_int * math.cos(angle_point)
            y = centre_y + rayon_int * math.sin(angle_point)
            points.extend([x, y])
        
        # Dessiner la section si on a assez de points
        if len(points) >= 6:
            try:
                canvas.create_polygon(points, fill=couleur, outline="", stipple="gray12")
            except:
                # Si la forme est trop complexe, dessiner un arc simple
                canvas.create_arc(centre_x - self.rayon, centre_y - self.rayon,
                                centre_x + self.rayon, centre_y + self.rayon,
                                start=math.degrees(angle) - 60, extent=120,
                                fill=couleur, outline="")
    
    def dessiner_lignes_volley(self, canvas, angle_rotation):
        """Dessine les lignes caractéristiques du volley-ball"""
        # Ligne centrale horizontale
        decalage = math.sin(angle_rotation) * 5  # Légère rotation
        canvas.create_line(self.x - self.rayon * 0.8, self.y + decalage,
                          self.x + self.rayon * 0.8, self.y + decalage,
                          fill="#333333", width=2)
        
        # Lignes courbes verticales
        for i in range(3):
            angle_ligne = angle_rotation + i * math.pi * 2 / 3
            
            # Calculer les points de la ligne courbe
            x_offset = self.rayon * 0.3 * math.cos(angle_ligne)
            
            # Ligne courbe simulée avec plusieurs segments
            for j in range(3):
                y_start = self.y - self.rayon * 0.8 + j * self.rayon * 0.8
                y_end = y_start + self.rayon * 0.4
                x_start = self.x + x_offset + math.sin(j * 0.5) * 3
                x_end = self.x + x_offset + math.sin((j + 1) * 0.5) * 3
                
                if abs(x_start - self.x) < self.rayon and abs(x_end - self.x) < self.rayon:
                    canvas.create_line(x_start, y_start, x_end, y_end,
                                     fill="#333333", width=2)

class JeuPingPong:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🏓 Ping-Pong Avancé - Par Titouan")
        self.root.geometry(f"{LARGEUR}x{HAUTEUR}")
        self.root.resizable(False, False)
        self.root.configure(bg=NOIR)
        
        # Canvas principal
        self.canvas = tk.Canvas(self.root, width=LARGEUR, height=HAUTEUR, bg=NOIR, highlightthickness=0)
        self.canvas.pack()
        
        # Création des objets du jeu
        self.raquette_gauche = Raquette(50, HAUTEUR // 2 - 40, BLEU)
        self.raquette_droite = Raquette(LARGEUR - 65, HAUTEUR // 2 - 40, ROUGE)
        self.balles = [Balle()]  # Liste de balles pour le multi-balles
        
        # Système de bonus
        self.bonus_actifs = []
        self.temps_dernier_bonus = 0
        self.intervalle_bonus = 300  # 5 secondes entre les bonus
        
        # Effets temporaires
        self.vitesse_modifiee = False
        self.temps_vitesse = 0
        self.ralenti_actif = False
        self.temps_ralenti = 0
        
        # Message de bonus
        self.message_bonus = ""
        self.temps_message_bonus = 0
        
        # Effet d'explosion pour les points
        self.particules_explosion = []
        
        # Obstacles pour le mode labyrinthe
        self.obstacles = []
        self.nom_map_actuelle = ""
        
        # Scores et statistiques
        self.score_gauche = 0
        self.score_droite = 0
        self.score_max = 5
        self.gagnant = None
        
        # État du jeu et menu
        self.etat = MENU
        self.mode_jeu = MODE_2_JOUEURS
        self.option_menu = 0
        self.options_menu = [
            "🎮 2 Joueurs",
            "🤖 Contre IA (Facile)",
            "🤖 Contre IA (Moyen)", 
            "🤖 Contre IA (Difficile)",
            "🧩 Mode Labyrinthe",
            "❌ Quitter"
        ]
        
        # Paramètres IA
        self.vitesse_ia = 4
        
        # Variables de contrôle
        self.touches_pressees = set()
        
        # Bind des événements
        self.root.bind('<KeyPress>', self.key_press)
        self.root.bind('<KeyRelease>', self.key_release)
        self.root.focus_set()
        
        # Démarrer la boucle de jeu
        self.update_game()
    
    def key_press(self, event):
        self.touches_pressees.add(event.keysym.lower())
        
        if self.etat == MENU:
            self.gerer_evenements_menu(event)
        elif self.etat == JEU:
            self.gerer_evenements_jeu(event)
        elif self.etat == GAME_OVER:
            self.gerer_evenements_game_over(event)
    
    def key_release(self, event):
        self.touches_pressees.discard(event.keysym.lower())
    
    def gerer_evenements_menu(self, event):
        if event.keysym == 'Up':
            self.option_menu = (self.option_menu - 1) % len(self.options_menu)
        elif event.keysym == 'Down':
            self.option_menu = (self.option_menu + 1) % len(self.options_menu)
        elif event.keysym in ['Return', 'space']:
            self.selectionner_option_menu()
    
    def gerer_evenements_jeu(self, event):
        if event.keysym == 'space':
            self.etat = PAUSE if self.etat == JEU else JEU
        elif event.keysym == 'r':
            self.reinitialiser_jeu()
        elif event.keysym == 'Escape':
            self.etat = MENU
    
    def gerer_evenements_game_over(self, event):
        if event.keysym in ['space', 'Return']:
            self.reinitialiser_jeu()
            self.etat = JEU
        elif event.keysym == 'Escape':
            self.etat = MENU
    
    def selectionner_option_menu(self):
        if self.option_menu == 0:  # 2 Joueurs
            self.mode_jeu = MODE_2_JOUEURS
            self.etat = JEU
            self.reinitialiser_jeu()
        elif self.option_menu == 1:  # IA Facile
            self.mode_jeu = MODE_IA_FACILE
            self.vitesse_ia = 3
            self.etat = JEU
            self.reinitialiser_jeu()
        elif self.option_menu == 2:  # IA Moyen
            self.mode_jeu = MODE_IA_MOYEN
            self.vitesse_ia = 5
            self.etat = JEU
            self.reinitialiser_jeu()
        elif self.option_menu == 3:  # IA Difficile
            self.mode_jeu = MODE_IA_DIFFICILE
            self.vitesse_ia = 7
            self.etat = JEU
            self.reinitialiser_jeu()
        elif self.option_menu == 4:  # Mode Labyrinthe
            self.mode_jeu = MODE_LABYRINTHE
            self.etat = JEU
            self.reinitialiser_jeu()
            self.generer_labyrinthe()
            # Message d'annonce de la map
            self.message_bonus = f"🗺️ Nouvelle Map: {self.nom_map_actuelle}"
            self.temps_message_bonus = 180  # Affichage plus long pour la map
        elif self.option_menu == 5:  # Quitter
            self.root.quit()
    
    def gerer_controles(self):
        # Contrôles joueur gauche (flèches haut/bas)
        if 'up' in self.touches_pressees:
            self.raquette_gauche.monter()
        if 'down' in self.touches_pressees:
            self.raquette_gauche.descendre()
        
        # Contrôles joueur droite ou IA
        if self.mode_jeu == MODE_2_JOUEURS:
            # Mode 2 joueurs - contrôles W/S pour joueur droite
            if 'w' in self.touches_pressees:
                self.raquette_droite.monter()
            if 's' in self.touches_pressees:
                self.raquette_droite.descendre()
        else:
            # Mode IA (incluant le mode labyrinthe)
            self.gerer_ia()
    
    def gerer_ia(self):
        """Gère le comportement de l'IA selon la difficulté"""
        if not self.balles:  # Sécurité si pas de balle
            return
            
        # Choisir la balle la plus proche de la raquette droite
        balle_cible = min(self.balles, key=lambda b: abs(b.x - self.raquette_droite.x))
        centre_raquette = self.raquette_droite.y + self.raquette_droite.hauteur // 2
        
        # Mode labyrinthe : IA adaptée aux obstacles
        if self.mode_jeu == MODE_LABYRINTHE:
            self.gerer_ia_labyrinthe(balle_cible, centre_raquette)
        elif self.mode_jeu == MODE_IA_FACILE:
            # IA Facile: Suit la balle avec des erreurs
            if random.random() < 0.8:  # 80% de précision
                if centre_raquette < balle_cible.y - 20:
                    self.raquette_droite.y += self.vitesse_ia
                elif centre_raquette > balle_cible.y + 20:
                    self.raquette_droite.y -= self.vitesse_ia
        
        elif self.mode_jeu == MODE_IA_MOYEN:
            # IA Moyenne: Suit la balle avec moins d'erreurs et anticipe un peu
            prediction_y = balle_cible.y + balle_cible.vitesse_y * 10
            if random.random() < 0.9:  # 90% de précision
                if centre_raquette < prediction_y - 15:
                    self.raquette_droite.y += self.vitesse_ia
                elif centre_raquette > prediction_y + 15:
                    self.raquette_droite.y -= self.vitesse_ia
        
        elif self.mode_jeu == MODE_IA_DIFFICILE:
            # IA Difficile: Anticipe très bien la trajectoire
            if balle_cible.vitesse_x > 0:
                temps_collision = (LARGEUR - 65 - balle_cible.x) / abs(balle_cible.vitesse_x)
                prediction_y = balle_cible.y + balle_cible.vitesse_y * temps_collision
                
                # Gérer les rebonds sur les murs
                while prediction_y < 0 or prediction_y > HAUTEUR:
                    if prediction_y < 0:
                        prediction_y = -prediction_y
                    elif prediction_y > HAUTEUR:
                        prediction_y = 2 * HAUTEUR - prediction_y
                
                if random.random() < 0.95:  # 95% de précision
                    if centre_raquette < prediction_y - 10:
                        self.raquette_droite.y += self.vitesse_ia
                    elif centre_raquette > prediction_y + 10:
                        self.raquette_droite.y -= self.vitesse_ia
        
        # S'assurer que la raquette reste dans les limites
        if self.raquette_droite.y < 0:
            self.raquette_droite.y = 0
        elif self.raquette_droite.y > HAUTEUR - self.raquette_droite.hauteur:
            self.raquette_droite.y = HAUTEUR - self.raquette_droite.hauteur
    
    def gerer_ia_labyrinthe(self, balle_cible, centre_raquette):
        """IA spécialisée pour le mode labyrinthe"""
        # L'IA du labyrinthe est plus défensive et stratégique
        vitesse_ia_labyrinthe = 4
        
        # Si la balle se dirige vers l'IA
        if balle_cible.vitesse_x > 0:
            # Prédiction simple mais efficace pour le labyrinthe
            temps_arrivee = (LARGEUR - 100 - balle_cible.x) / balle_cible.vitesse_x
            prediction_y = balle_cible.y + balle_cible.vitesse_y * temps_arrivee
            
            # Gérer les rebonds simples
            while prediction_y < 0 or prediction_y > HAUTEUR:
                if prediction_y < 0:
                    prediction_y = -prediction_y
                elif prediction_y > HAUTEUR:
                    prediction_y = 2 * HAUTEUR - prediction_y
            
            # Mouvement avec précision réduite pour le défi
            if random.random() < 0.85:  # 85% de précision
                if centre_raquette < prediction_y - 25:
                    self.raquette_droite.y += vitesse_ia_labyrinthe
                elif centre_raquette > prediction_y + 25:
                    self.raquette_droite.y -= vitesse_ia_labyrinthe
        else:
            # Si la balle s'éloigne, se repositionner intelligemment
            # Chercher la meilleure position défensive
            positions_strategiques = [HAUTEUR * 0.3, HAUTEUR * 0.5, HAUTEUR * 0.7]
            meilleure_position = min(positions_strategiques, key=lambda pos: abs(pos - centre_raquette))
            
            if centre_raquette < meilleure_position - 15:
                self.raquette_droite.y += 2
            elif centre_raquette > meilleure_position + 15:
                self.raquette_droite.y -= 2
    
    def verifier_collisions(self):
        for balle in self.balles:
            # Collision avec raquette gauche
            if (balle.x - balle.rayon <= self.raquette_gauche.x + self.raquette_gauche.largeur and
                balle.x + balle.rayon >= self.raquette_gauche.x and
                balle.y >= self.raquette_gauche.y and
                balle.y <= self.raquette_gauche.y + self.raquette_gauche.hauteur and
                balle.vitesse_x < 0):
                
                balle.vitesse_x = -balle.vitesse_x
                # Ajouter de la variation selon où la balle touche la raquette
                diff = (balle.y - (self.raquette_gauche.y + self.raquette_gauche.hauteur/2))
                balle.vitesse_y += diff * 0.1
                # Marquer le joueur gauche comme dernier à avoir touché
                balle.dernier_joueur = "gauche"
                # Créer des particules bleues lors de la collision
                self.creer_particules_raquette_balle(BLEU, balle)
                # Accélération progressive
                self.accelerer_balle(balle)
            
            # Collision avec raquette droite
            if (balle.x + balle.rayon >= self.raquette_droite.x and
                balle.x - balle.rayon <= self.raquette_droite.x + self.raquette_droite.largeur and
                balle.y >= self.raquette_droite.y and
                balle.y <= self.raquette_droite.y + self.raquette_droite.hauteur and
                balle.vitesse_x > 0):
                
                balle.vitesse_x = -balle.vitesse_x
                # Ajouter de la variation selon où la balle touche la raquette
                diff = (balle.y - (self.raquette_droite.y + self.raquette_droite.hauteur/2))
                balle.vitesse_y += diff * 0.1
                # Marquer le joueur droite comme dernier à avoir touché
                balle.dernier_joueur = "droite"
                # Créer des particules rouges lors de la collision
                self.creer_particules_raquette_balle(ROUGE, balle)
                # Accélération progressive
                self.accelerer_balle(balle)
    
    def creer_particules_raquette_balle(self, couleur, balle):
        """Crée des particules colorées lors de collision avec raquette"""
        for _ in range(8):
            particule = {
                'x': balle.x + random.randint(-8, 8),
                'y': balle.y + random.randint(-8, 8),
                'vx': random.uniform(-4, 4),
                'vy': random.uniform(-4, 4),
                'vie': 25,
                'vie_max': 25,
                'couleur': couleur
            }
            balle.particules.append(particule)
    
    def accelerer_balle(self, balle):
        """Accélère légèrement la balle à chaque collision"""
        balle.nb_collisions += 1
        if balle.nb_collisions <= 10:  # Limite l'accélération
            facteur = 1.05  # Augmentation de 5%
            balle.vitesse_x *= facteur
            balle.vitesse_y *= facteur
    
    def verifier_score(self):
        balles_a_supprimer = []
        points_gauche = 0
        points_droite = 0
        
        for i, balle in enumerate(self.balles):
            # Balle sort à gauche
            if balle.x < 0:
                points_droite += 1
                balles_a_supprimer.append(i)
            
            # Balle sort à droite
            elif balle.x > LARGEUR:
                points_gauche += 1
                balles_a_supprimer.append(i)
        
        # Ajouter les points seulement si des balles sont sorties
        if balles_a_supprimer:
            # En mode multi-balles, on ne compte qu'un point maximum par "round"
            # sauf si les balles sortent de côtés différents
            if points_gauche > 0:
                self.score_gauche += 1  # Un seul point même si plusieurs balles sortent du même côté
                self.creer_explosion_point("gauche")  # Explosion pour le joueur gauche qui marque
            if points_droite > 0:
                self.score_droite += 1  # Un seul point même si plusieurs balles sortent du même côté
                self.creer_explosion_point("droite")  # Explosion pour le joueur droite qui marque
        
        # Supprimer les balles qui sont sorties
        for i in reversed(balles_a_supprimer):
            del self.balles[i]
        
        # Si toutes les balles sont sorties, remettre une balle
        if not self.balles:
            self.balles.append(Balle())
        
        # Vérifier la victoire seulement si des points ont été marqués
        if balles_a_supprimer:
            self.verifier_victoire()
    
    def verifier_victoire(self):
        """Vérifie si un joueur a gagné"""
        if self.score_gauche >= self.score_max:
            self.gagnant = "Joueur 1"
            self.etat = GAME_OVER
        elif self.score_droite >= self.score_max:
            if self.mode_jeu == MODE_2_JOUEURS:
                self.gagnant = "Joueur 2"
            elif self.mode_jeu == MODE_LABYRINTHE:
                self.gagnant = "IA Stratégique"
            else:
                self.gagnant = "IA"
            self.etat = GAME_OVER
    
    def generer_labyrinthe(self):
        """Génère une map aléatoire pour le mode labyrinthe"""
        self.obstacles.clear()
        
        # Choisir une map aléatoire
        maps_disponibles = [
            (self.generer_map_classique, "🏛️ Classique"),
            (self.generer_map_zigzag, "⚡ ZigZag"),
            (self.generer_map_tunnel, "🚇 Tunnel"),
            (self.generer_map_croix, "✝️ Croix"),
            (self.generer_map_spirale, "🌀 Spirale"),
            (self.generer_map_chaos, "💥 Chaos")
        ]
        
        map_choisie, nom_map = random.choice(maps_disponibles)
        self.nom_map_actuelle = nom_map
        map_choisie()
    
    def generer_map_classique(self):
        """Map classique - Passage central avec obstacles latéraux"""
        largeur_mur = 25
        hauteur_mur = 70
        centre_x = LARGEUR // 2
        centre_y = HAUTEUR // 2
        passage_hauteur = 120
        
        # Mur central avec passage
        self.obstacles.append(Obstacle(centre_x - largeur_mur//2, 80, largeur_mur, centre_y - passage_hauteur//2 - 80))
        self.obstacles.append(Obstacle(centre_x - largeur_mur//2, centre_y + passage_hauteur//2, largeur_mur, centre_y - passage_hauteur//2 - 80))
        
        # Murs latéraux symétriques
        self.obstacles.append(Obstacle(180, 80, largeur_mur, hauteur_mur))
        self.obstacles.append(Obstacle(180, HAUTEUR - 80 - hauteur_mur, largeur_mur, hauteur_mur))
        self.obstacles.append(Obstacle(LARGEUR - 205, 80, largeur_mur, hauteur_mur))
        self.obstacles.append(Obstacle(LARGEUR - 205, HAUTEUR - 80 - hauteur_mur, largeur_mur, hauteur_mur))
        
        # Obstacles horizontaux
        self.obstacles.append(Obstacle(100, centre_y - 80, 60, largeur_mur))
        self.obstacles.append(Obstacle(100, centre_y + 55, 60, largeur_mur))
        self.obstacles.append(Obstacle(LARGEUR - 160, centre_y - 80, 60, largeur_mur))
        self.obstacles.append(Obstacle(LARGEUR - 160, centre_y + 55, 60, largeur_mur))
    
    def generer_map_zigzag(self):
        """Map ZigZag - Obstacles en forme de Z"""
        largeur_mur = 20
        hauteur_mur = 60
        
        # Obstacles en zigzag côté gauche
        self.obstacles.append(Obstacle(150, 80, largeur_mur, hauteur_mur))
        self.obstacles.append(Obstacle(200, 180, hauteur_mur, largeur_mur))
        self.obstacles.append(Obstacle(250, 280, largeur_mur, hauteur_mur))
        
        # Obstacles en zigzag côté droit (symétrique)
        self.obstacles.append(Obstacle(LARGEUR - 170, 80, largeur_mur, hauteur_mur))
        self.obstacles.append(Obstacle(LARGEUR - 270, 180, hauteur_mur, largeur_mur))
        self.obstacles.append(Obstacle(LARGEUR - 270, 280, largeur_mur, hauteur_mur))
        
        # Obstacle central pour forcer le passage
        self.obstacles.append(Obstacle(LARGEUR//2 - 10, 140, largeur_mur, 40))
        self.obstacles.append(Obstacle(LARGEUR//2 - 10, 240, largeur_mur, 40))
    
    def generer_map_tunnel(self):
        """Map Tunnel - Couloirs étroits"""
        largeur_mur = 30
        centre_y = HAUTEUR // 2
        
        # Tunnels horizontaux
        # Tunnel haut
        self.obstacles.append(Obstacle(120, 60, 200, largeur_mur))
        self.obstacles.append(Obstacle(120, 120, 200, largeur_mur))
        
        # Tunnel bas
        self.obstacles.append(Obstacle(120, HAUTEUR - 150, 200, largeur_mur))
        self.obstacles.append(Obstacle(120, HAUTEUR - 90, 200, largeur_mur))
        
        # Tunnels verticaux côté droit
        self.obstacles.append(Obstacle(LARGEUR - 200, 60, largeur_mur, 200))
        self.obstacles.append(Obstacle(LARGEUR - 140, 60, largeur_mur, 200))
        
        # Obstacles centraux pour complexifier
        self.obstacles.append(Obstacle(LARGEUR//2 - 15, centre_y - 60, largeur_mur, 40))
        self.obstacles.append(Obstacle(LARGEUR//2 - 15, centre_y + 20, largeur_mur, 40))
    
    def generer_map_croix(self):
        """Map Croix - Obstacles formant une croix centrale"""
        largeur_mur = 25
        centre_x = LARGEUR // 2
        centre_y = HAUTEUR // 2
        
        # Barre verticale de la croix (avec passages)
        self.obstacles.append(Obstacle(centre_x - largeur_mur//2, 60, largeur_mur, 100))
        self.obstacles.append(Obstacle(centre_x - largeur_mur//2, HAUTEUR - 160, largeur_mur, 100))
        
        # Barre horizontale de la croix (avec passages)
        self.obstacles.append(Obstacle(120, centre_y - largeur_mur//2, 120, largeur_mur))
        self.obstacles.append(Obstacle(LARGEUR - 240, centre_y - largeur_mur//2, 120, largeur_mur))
        
        # Obstacles d'angle pour créer des chemins
        self.obstacles.append(Obstacle(160, 100, largeur_mur, 50))
        self.obstacles.append(Obstacle(160, HAUTEUR - 150, largeur_mur, 50))
        self.obstacles.append(Obstacle(LARGEUR - 185, 100, largeur_mur, 50))
        self.obstacles.append(Obstacle(LARGEUR - 185, HAUTEUR - 150, largeur_mur, 50))
    
    def generer_map_spirale(self):
        """Map Spirale - Obstacles en forme de spirale"""
        largeur_mur = 20
        
        # Spirale extérieure
        self.obstacles.append(Obstacle(100, 80, 150, largeur_mur))  # Haut
        self.obstacles.append(Obstacle(100, 80, largeur_mur, 120))  # Gauche
        self.obstacles.append(Obstacle(100, 200, 150, largeur_mur))  # Bas
        self.obstacles.append(Obstacle(230, 100, largeur_mur, 100))  # Droite
        
        # Spirale intérieure
        self.obstacles.append(Obstacle(140, 120, 70, largeur_mur))  # Haut interne
        self.obstacles.append(Obstacle(140, 120, largeur_mur, 60))  # Gauche interne
        self.obstacles.append(Obstacle(140, 160, 50, largeur_mur))  # Bas interne
        
        # Côté droit - spirale symétrique
        self.obstacles.append(Obstacle(LARGEUR - 250, 80, 150, largeur_mur))  # Haut
        self.obstacles.append(Obstacle(LARGEUR - 120, 80, largeur_mur, 120))  # Droite
        self.obstacles.append(Obstacle(LARGEUR - 250, 200, 150, largeur_mur))  # Bas
        self.obstacles.append(Obstacle(LARGEUR - 250, 100, largeur_mur, 100))  # Gauche
        
        # Spirale intérieure droite
        self.obstacles.append(Obstacle(LARGEUR - 210, 120, 70, largeur_mur))  # Haut interne
        self.obstacles.append(Obstacle(LARGEUR - 160, 120, largeur_mur, 60))  # Droite interne
        self.obstacles.append(Obstacle(LARGEUR - 190, 160, 50, largeur_mur))  # Bas interne
    
    def generer_map_chaos(self):
        """Map Chaos - Obstacles aléatoires et complexes"""
        largeur_mur = 15
        
        # Obstacles aléatoires mais équilibrés
        obstacles_gauche = [
            (120, 70, largeur_mur, 40),
            (160, 130, 35, largeur_mur),
            (140, 180, largeur_mur, 50),
            (180, 240, 40, largeur_mur),
            (200, 300, largeur_mur, 60),
            (90, 200, 50, largeur_mur),
            (110, 280, largeur_mur, 45)
        ]
        
        # Ajouter les obstacles gauche
        for x, y, w, h in obstacles_gauche:
            self.obstacles.append(Obstacle(x, y, w, h))
        
        # Obstacles droite (symétriques mais décalés)
        for x, y, w, h in obstacles_gauche:
            x_sym = LARGEUR - x - w
            self.obstacles.append(Obstacle(x_sym, y + 20, w, h))  # Légèrement décalé
        
        # Obstacles centraux chaotiques
        obstacles_centre = [
            (LARGEUR//2 - 10, 100, 20, 30),
            (LARGEUR//2 - 25, 160, 50, 15),
            (LARGEUR//2 - 15, 220, 30, 20),
            (LARGEUR//2 - 30, 280, 60, 15),
            (LARGEUR//2 - 5, 340, 10, 40)
        ]
        
        for x, y, w, h in obstacles_centre:
            self.obstacles.append(Obstacle(x, y, w, h))
    
    def verifier_collisions_obstacles(self):
        """Vérifie les collisions entre les balles et les obstacles"""
        for balle in self.balles[:]:  # Copie pour éviter les modifications pendant l'itération
            for obstacle in self.obstacles:
                if obstacle.collision_avec_balle(balle):
                    # Sauvegarder la position précédente pour éviter les collisions multiples
                    ancienne_x = balle.x - balle.vitesse_x
                    ancienne_y = balle.y - balle.vitesse_y
                    
                    # Déterminer le côté de collision plus précisément
                    centre_balle_x = balle.x
                    centre_balle_y = balle.y
                    centre_obstacle_x = obstacle.x + obstacle.largeur / 2
                    centre_obstacle_y = obstacle.y + obstacle.hauteur / 2
                    
                    # Calculer les chevauchements
                    overlap_x = (balle.rayon + obstacle.largeur/2) - abs(centre_balle_x - centre_obstacle_x)
                    overlap_y = (balle.rayon + obstacle.hauteur/2) - abs(centre_balle_y - centre_obstacle_y)
                    
                    # Créer des particules de collision
                    balle.creer_particules_collision()
                    
                    # Déterminer la direction de collision basée sur le plus petit chevauchement
                    if overlap_x < overlap_y:
                        # Collision horizontale (gauche/droite)
                        balle.vitesse_x = -balle.vitesse_x
                        if centre_balle_x < centre_obstacle_x:
                            balle.x = obstacle.x - balle.rayon - 2
                        else:
                            balle.x = obstacle.x + obstacle.largeur + balle.rayon + 2
                    else:
                        # Collision verticale (haut/bas)
                        balle.vitesse_y = -balle.vitesse_y
                        if centre_balle_y < centre_obstacle_y:
                            balle.y = obstacle.y - balle.rayon - 2
                        else:
                            balle.y = obstacle.y + obstacle.hauteur + balle.rayon + 2
                    
                    # Éviter les collisions en boucle - ne traiter qu'un obstacle par frame
                    break

    def reinitialiser_jeu(self):
        self.score_gauche = 0
        self.score_droite = 0
        self.gagnant = None
        
        # Remettre une seule balle
        self.balles = [Balle()]
        
        # Réinitialiser les raquettes
        self.raquette_gauche.y = HAUTEUR // 2 - 40
        self.raquette_droite.y = HAUTEUR // 2 - 40
        self.raquette_gauche.hauteur = self.raquette_gauche.hauteur_originale
        self.raquette_droite.hauteur = self.raquette_droite.hauteur_originale
        self.raquette_gauche.temps_bonus_grande = 0
        self.raquette_droite.temps_bonus_grande = 0
        
        # Réinitialiser les bonus
        self.bonus_actifs.clear()
        self.temps_dernier_bonus = 0
        self.vitesse_modifiee = False
        self.temps_vitesse = 0
        self.ralenti_actif = False
        self.temps_ralenti = 0
        self.message_bonus = ""
        self.temps_message_bonus = 0
        self.particules_explosion.clear()
        
        # Nettoyer les obstacles si on n'est pas en mode labyrinthe
        if self.mode_jeu != MODE_LABYRINTHE:
            self.obstacles.clear()
    
    def dessiner_fond_degrade(self):
        """Crée un fond dégradé spectaculaire violet-noir-rouge"""
        nb_bandes = 120  # Plus de bandes pour un dégradé plus fluide
        hauteur_bande = HAUTEUR / nb_bandes
        
        for i in range(nb_bandes):
            # Progression de 0 à 1 sur la hauteur
            progression = i / (nb_bandes - 1)
            
            # Position de la bande
            y_bande = i * hauteur_bande
            
            # Calculer la couleur du dégradé violet-noir-rouge
            couleur_degrade = self.calculer_couleur_fond(progression)
            
            # Dessiner la bande
            self.canvas.create_rectangle(0, y_bande, LARGEUR, y_bande + hauteur_bande + 1, 
                                       fill=couleur_degrade, outline="")
    
    def calculer_couleur_fond(self, progression):
        """Calcule la couleur pour le dégradé violet-noir-rouge spectaculaire"""
        if progression <= 0.4:
            # Première section : Violet intense vers Violet foncé
            local_prog = progression / 0.4
            
            # Violet intense de départ : RGB(200, 50, 200)
            # Violet foncé : RGB(100, 0, 100)
            r = int(200 - (100 * local_prog))
            g = int(50 - (50 * local_prog))
            b = int(200 - (100 * local_prog))
            
        elif progression <= 0.6:
            # Section centrale : Violet foncé vers Noir profond
            local_prog = (progression - 0.4) / 0.2
            
            # Violet foncé : RGB(100, 0, 100)
            # Noir profond : RGB(10, 5, 15)
            r = int(100 - (90 * local_prog))
            g = int(0 + (5 * local_prog))
            b = int(100 - (85 * local_prog))
            
        else:
            # Dernière section : Noir vers Rouge intense
            local_prog = (progression - 0.6) / 0.4
            
            # Noir profond : RGB(10, 5, 15)
            # Rouge intense : RGB(200, 20, 50)
            r = int(10 + (190 * local_prog))
            g = int(5 + (15 * local_prog))
            b = int(15 + (35 * local_prog))
        
        # S'assurer que les valeurs sont dans la plage [0, 255]
        r = max(0, min(255, r))
        g = max(0, min(255, g))
        b = max(0, min(255, b))
        
        return f"#{r:02x}{g:02x}{b:02x}"
    
    def dessiner_menu(self):
        """Dessine le menu principal"""
        self.canvas.delete("all")
        self.dessiner_fond_degrade()
        
        # Titre principal
        self.canvas.create_text(LARGEUR//2, 100, text="🏓 PING-PONG AVANCÉ 🏓", 
                               fill=BLANC, font=("Arial", 24, "bold"))
        
        # Sous-titre
        self.canvas.create_text(LARGEUR//2, 150, text="Par Titouan - Version Tkinter", 
                               fill=VERT, font=("Arial", 12))
        
        # Options du menu
        y_start = 220
        for i, option in enumerate(self.options_menu):
            couleur = JAUNE if i == self.option_menu else BLANC
            if i == self.option_menu:
                # Effet de surbrillance
                self.canvas.create_rectangle(LARGEUR//2 - 150, y_start + i * 50 - 15, 
                                           LARGEUR//2 + 150, y_start + i * 50 + 15, 
                                           fill="#323264", outline="")
            
            self.canvas.create_text(LARGEUR//2, y_start + i * 50, text=option, 
                                   fill=couleur, font=("Arial", 16))
        
        # Instructions
        self.canvas.create_text(LARGEUR//2, HAUTEUR - 60, 
                               text="↑/↓ : Naviguer    ENTRÉE/ESPACE : Sélectionner", 
                               fill=BLANC, font=("Arial", 10))
        self.canvas.create_text(LARGEUR//2, HAUTEUR - 35, 
                               text="Créé avec ❤️ en Python + Tkinter", 
                               fill=BLANC, font=("Arial", 10))
    
    def dessiner_jeu(self):
        """Dessine l'interface de jeu"""
        self.canvas.delete("all")
        self.dessiner_fond_degrade()
        
        # Ligne centrale
        for y in range(0, HAUTEUR, 20):
            self.canvas.create_rectangle(LARGEUR//2 - 2, y, LARGEUR//2 + 2, y + 10, 
                                       fill=BLANC, outline="")
        
        # Affichage des scores
        self.canvas.create_text(LARGEUR//4, 50, text=str(self.score_gauche), 
                               fill=BLEU, font=("Arial", 48, "bold"))
        self.canvas.create_text(3*LARGEUR//4, 50, text=str(self.score_droite), 
                               fill=ROUGE, font=("Arial", 48, "bold"))
        
        # Indicateur de mode de jeu
        mode_text = ""
        if self.mode_jeu == MODE_2_JOUEURS:
            mode_text = "Mode: 2 Joueurs"
        elif self.mode_jeu == MODE_IA_FACILE:
            mode_text = "Mode: IA Facile"
        elif self.mode_jeu == MODE_IA_MOYEN:
            mode_text = "Mode: IA Moyen"
        elif self.mode_jeu == MODE_IA_DIFFICILE:
            mode_text = "Mode: IA Difficile"
        elif self.mode_jeu == MODE_LABYRINTHE:
            mode_text = f"Mode: Labyrinthe 🧩 - Map: {self.nom_map_actuelle}"
        
        self.canvas.create_text(10, 10, text=mode_text, anchor="nw", 
                               fill=BLANC, font=("Arial", 10))
        
        # Score cible
        self.canvas.create_text(LARGEUR - 10, 10, text=f"Premier à {self.score_max} points", 
                               anchor="ne", fill=BLANC, font=("Arial", 10))
        
        # Affichage des bonus actifs
        y_bonus = 30
        if self.vitesse_modifiee:
            self.canvas.create_text(LARGEUR - 10, y_bonus, text="⚡ Vitesse+", 
                                   anchor="ne", fill=ROUGE, font=("Arial", 10))
            y_bonus += 20
        if self.ralenti_actif:
            self.canvas.create_text(LARGEUR - 10, y_bonus, text="⏱ Ralenti", 
                                   anchor="ne", fill=BLEU, font=("Arial", 10))
            y_bonus += 20

        if self.raquette_gauche.temps_bonus_grande > 0:
            self.canvas.create_text(10, 30, text="↕ Raquette+ (Bleu)", 
                                   anchor="nw", fill=VERT, font=("Arial", 10))
        if self.raquette_droite.temps_bonus_grande > 0:
            self.canvas.create_text(10, 50, text="↕ Raquette+ (Rouge)", 
                                   anchor="nw", fill=VERT, font=("Arial", 10))
        
        # Nombre de balles actives
        if len(self.balles) > 1:
            self.canvas.create_text(LARGEUR//2, 30, text=f"🏓 {len(self.balles)} balles", 
                                   fill=JAUNE, font=("Arial", 12, "bold"))
        
        # Message de bonus
        if self.temps_message_bonus > 0:
            alpha = min(255, self.temps_message_bonus * 2)  # Fade out
            y_message = 80 if len(self.balles) <= 1 else 100
            self.canvas.create_text(LARGEUR//2, y_message, text=self.message_bonus,
                                   fill=JAUNE, font=("Arial", 14, "bold"))
        
        # Contrôles
        if self.mode_jeu == MODE_2_JOUEURS:
            controles = "J1 (Bleu): ↑/↓    J2 (Rouge): W/S    ESPACE: Pause    R: Reset    ÉCHAP: Menu"
        elif self.mode_jeu == MODE_LABYRINTHE:
            controles = "🧩 Labyrinthe - Joueur (Bleu): ↑/↓    IA Stratégique (Rouge)    ESPACE: Pause    R: Reset    ÉCHAP: Menu"
        else:
            controles = "Joueur (Bleu): ↑/↓    ESPACE: Pause    R: Reset    ÉCHAP: Menu"
        
        self.canvas.create_text(LARGEUR//2, HAUTEUR - 15, text=controles, 
                               fill=BLANC, font=("Arial", 10))
    
    def dessiner_pause(self):
        """Dessine l'écran de pause"""
        self.dessiner_jeu()
        
        # Overlay semi-transparent (simulé avec un rectangle)
        self.canvas.create_rectangle(0, 0, LARGEUR, HAUTEUR, fill="#000000", stipple="gray50")
        
        # Texte de pause
        self.canvas.create_text(LARGEUR//2, HAUTEUR//2 - 50, text="⏸️ PAUSE", 
                               fill=JAUNE, font=("Arial", 32, "bold"))
        self.canvas.create_text(LARGEUR//2, HAUTEUR//2 + 20, 
                               text="Appuyez sur ESPACE pour continuer", 
                               fill=BLANC, font=("Arial", 16))
    
    def dessiner_game_over(self):
        """Dessine l'écran de fin de partie"""
        self.canvas.delete("all")
        self.dessiner_fond_degrade()
        
        # Titre de victoire
        self.canvas.create_text(LARGEUR//2, HAUTEUR//2 - 100, 
                               text=f"🏆 {self.gagnant} a gagné ! 🏆", 
                               fill=JAUNE, font=("Arial", 24, "bold"))
        
        # Score final
        self.canvas.create_text(LARGEUR//2, HAUTEUR//2 - 30, 
                               text=f"Score final: {self.score_gauche} - {self.score_droite}", 
                               fill=BLANC, font=("Arial", 16))
        
        # Instructions
        self.canvas.create_text(LARGEUR//2, HAUTEUR//2 + 40, 
                               text="ESPACE/ENTRÉE: Rejouer", 
                               fill=VERT, font=("Arial", 16))
        self.canvas.create_text(LARGEUR//2, HAUTEUR//2 + 80, 
                               text="ÉCHAP: Retour au menu", 
                               fill=VERT, font=("Arial", 16))
    
    def dessiner_interface(self):
        """Dessine l'interface selon l'état du jeu"""
        if self.etat == MENU:
            self.dessiner_menu()
        elif self.etat == JEU:
            self.dessiner_jeu()
        elif self.etat == PAUSE:
            self.dessiner_pause()
        elif self.etat == GAME_OVER:
            self.dessiner_game_over()
    
    def update_game(self):
        """Boucle principale du jeu"""
        # Logique de jeu seulement si on est en train de jouer
        if self.etat == JEU:
            self.gerer_controles()
            
            # Mettre à jour les raquettes
            self.raquette_gauche.update()
            self.raquette_droite.update()
            
            # Mettre à jour toutes les balles
            for balle in self.balles[:]:
                balle.bouger()
            
            self.verifier_collisions()
            
            # Vérifier les collisions avec les obstacles en mode labyrinthe
            if self.mode_jeu == MODE_LABYRINTHE:
                self.verifier_collisions_obstacles()
            
            self.verifier_score()
            
            # Système de bonus
            self.temps_dernier_bonus += 1
            if self.temps_dernier_bonus >= self.intervalle_bonus:
                self.generer_bonus()
                self.temps_dernier_bonus = 0
            
            # Mettre à jour les bonus
            for bonus in self.bonus_actifs[:]:
                bonus.update()
                if not bonus.actif:
                    self.bonus_actifs.remove(bonus)
            
            self.verifier_collisions_bonus()
            self.update_bonus_temporaires()
            
            # Mettre à jour le message de bonus
            if self.temps_message_bonus > 0:
                self.temps_message_bonus -= 1
            
            # Mettre à jour les particules d'explosion
            for particule in self.particules_explosion[:]:
                particule.update()
                if not particule.est_vivante():
                    self.particules_explosion.remove(particule)
        
        # Dessiner l'interface
        self.dessiner_interface()
        
        # Dessiner les objets de jeu seulement si on joue ou en pause
        if self.etat in [JEU, PAUSE]:
            # Dessiner les obstacles en mode labyrinthe
            if self.mode_jeu == MODE_LABYRINTHE:
                for obstacle in self.obstacles:
                    obstacle.dessiner(self.canvas)
            
            self.raquette_gauche.dessiner(self.canvas)
            self.raquette_droite.dessiner(self.canvas)
            
            # Dessiner toutes les balles
            for balle in self.balles:
                balle.dessiner(self.canvas)
            
            # Dessiner les bonus
            for bonus in self.bonus_actifs:
                bonus.dessiner(self.canvas)
            
            # Dessiner les particules d'explosion
            for particule in self.particules_explosion:
                particule.dessiner(self.canvas)
        
        # Programmer la prochaine mise à jour
        self.root.after(16, self.update_game)  # ~60 FPS
    
    def creer_explosion_point(self, cote_qui_marque):
        """Crée une explosion spectaculaire quand un point est marqué"""
        # Déterminer la couleur et la position de l'explosion
        if cote_qui_marque == "gauche":  # Joueur gauche marque
            couleur_explosion = BLEU
            x_explosion = LARGEUR // 4  # Côté gauche
        else:  # Joueur droite marque
            couleur_explosion = ROUGE
            x_explosion = 3 * LARGEUR // 4  # Côté droite
        
        y_explosion = HAUTEUR // 2
        
        # Créer une explosion massive avec beaucoup de particules
        for _ in range(30):  # 30 particules pour une grosse explosion
            particule = ParticulePoing(x_explosion, y_explosion, couleur_explosion)
            # Vitesses plus importantes pour l'explosion
            particule.vitesse_x = random.uniform(-12, 12)
            particule.vitesse_y = random.uniform(-12, -2)  # Vers le haut initialement
            self.particules_explosion.append(particule)
        
        # Ajouter quelques particules dorées pour l'effet "victoire"
        for _ in range(10):
            particule = ParticulePoing(x_explosion, y_explosion, JAUNE)
            particule.vitesse_x = random.uniform(-8, 8)
            particule.vitesse_y = random.uniform(-10, -3)
            particule.taille = random.randint(4, 10)  # Plus grosses
            self.particules_explosion.append(particule)
    
    def generer_bonus(self):
        """Génère un bonus aléatoire sur le terrain"""
        if len(self.bonus_actifs) < 2:  # Maximum 2 bonus simultanés
            # Essayer de trouver une position valide (pas dans un obstacle)
            tentatives = 0
            while tentatives < 20:  # Limite les tentatives
                x = random.randint(200, LARGEUR - 200)
                y = random.randint(100, HAUTEUR - 100)
                
                # Vérifier que le bonus n'apparaît pas dans un obstacle
                position_valide = True
                if self.mode_jeu == MODE_LABYRINTHE:
                    for obstacle in self.obstacles:
                        if (x >= obstacle.x - 30 and x <= obstacle.x + obstacle.largeur + 30 and
                            y >= obstacle.y - 30 and y <= obstacle.y + obstacle.hauteur + 30):
                            position_valide = False
                            break
                
                if position_valide:
                    break
                    
                tentatives += 1
            
            # Si on n'a pas trouvé de position valide, utiliser une position de secours
            if tentatives >= 20:
                x = LARGEUR // 2
                y = HAUTEUR // 2
            
            # Type de bonus aléatoire
            types_bonus = [BONUS_MULTI_BALLES, BONUS_VITESSE, BONUS_RAQUETTE_GRANDE, 
                          BONUS_RALENTI, BONUS_DOUBLE_BALLES]
            type_bonus = random.choice(types_bonus)
            
            bonus = Bonus(x, y, type_bonus)
            self.bonus_actifs.append(bonus)
    
    def verifier_collisions_bonus(self):
        """Vérifie les collisions entre les balles et les bonus"""
        for bonus in self.bonus_actifs[:]:
            for balle in self.balles:
                if bonus.collision_avec_balle(balle):
                    # Donner le bonus au joueur qui a touché la balle en dernier
                    self.activer_bonus(bonus.type, balle.dernier_joueur)
                    self.bonus_actifs.remove(bonus)
                    # Créer des particules d'activation
                    self.creer_particules_bonus(bonus)
                    break
    
    def creer_particules_bonus(self, bonus):
        """Crée des particules lors de l'activation d'un bonus"""
        for balle in self.balles:
            for _ in range(12):
                particule = {
                    'x': bonus.x + random.randint(-10, 10),
                    'y': bonus.y + random.randint(-10, 10),
                    'vx': random.uniform(-5, 5),
                    'vy': random.uniform(-5, 5),
                    'vie': 30,
                    'vie_max': 30,
                    'couleur': bonus.couleur
                }
                balle.particules.append(particule)
    
    def activer_bonus(self, type_bonus, dernier_joueur=None):
        """Active l'effet d'un bonus pour le joueur spécifié"""
        # Déterminer le nom du joueur pour l'affichage
        nom_joueur = ""
        if dernier_joueur == "gauche":
            nom_joueur = "Joueur Bleu"
        elif dernier_joueur == "droite":
            nom_joueur = "Joueur Rouge" if self.mode_jeu == MODE_2_JOUEURS else "IA"
        
        # Activer le bonus selon le type
        if type_bonus == BONUS_MULTI_BALLES:
            self.activer_multi_balles()
            bonus_nom = "Multi-Balles ×3"
        elif type_bonus == BONUS_VITESSE:
            self.activer_vitesse()
            bonus_nom = "Vitesse+"
        elif type_bonus == BONUS_RAQUETTE_GRANDE:
            self.activer_raquette_grande(dernier_joueur)
            bonus_nom = "Raquette Grande"
        elif type_bonus == BONUS_RALENTI:
            self.activer_ralenti()
            bonus_nom = "Ralenti"
        elif type_bonus == BONUS_DOUBLE_BALLES:
            self.activer_double_balles()
            bonus_nom = "Double Balles ×2"
        
        # Afficher le message de bonus
        if nom_joueur:
            self.message_bonus = f"{nom_joueur} a pris {bonus_nom} !"
        else:
            self.message_bonus = f"Bonus {bonus_nom} activé !"
        self.temps_message_bonus = 180  # 3 secondes d'affichage
    
    def activer_multi_balles(self):
        """Active le multiplicateur de balles"""
        if len(self.balles) == 1:  # Seulement si une seule balle
            # Créer 2 balles supplémentaires
            for i in range(2):
                nouvelle_balle = Balle()
                nouvelle_balle.x = self.balles[0].x
                nouvelle_balle.y = self.balles[0].y
                # Angles différents
                angle = random.uniform(-math.pi/4, math.pi/4)
                vitesse = math.sqrt(self.balles[0].vitesse_x**2 + self.balles[0].vitesse_y**2)
                nouvelle_balle.vitesse_x = vitesse * math.cos(angle) * random.choice([-1, 1])
                nouvelle_balle.vitesse_y = vitesse * math.sin(angle)
                self.balles.append(nouvelle_balle)
    
    def activer_vitesse(self):
        """Active l'augmentation de vitesse"""
        self.vitesse_modifiee = True
        self.temps_vitesse = 600  # 10 secondes
        for balle in self.balles:
            balle.vitesse_x *= 1.5
            balle.vitesse_y *= 1.5
    
    def activer_raquette_grande(self, dernier_joueur=None):
        """Active l'agrandissement de raquette pour le joueur qui a touché la balle"""
        if dernier_joueur == "gauche":
            self.raquette_gauche.activer_bonus_grande()
        elif dernier_joueur == "droite":
            self.raquette_droite.activer_bonus_grande()
        else:
            # Fallback: si pas d'info, donner selon la position de la balle
            if self.balles and self.balles[0].x < LARGEUR // 2:
                self.raquette_gauche.activer_bonus_grande()
            else:
                self.raquette_droite.activer_bonus_grande()
    
    def activer_ralenti(self):
        """Active le ralentissement général"""
        self.ralenti_actif = True
        self.temps_ralenti = 600  # 10 secondes
        for balle in self.balles:
            balle.vitesse_x *= 0.5
            balle.vitesse_y *= 0.5
    
    def activer_double_balles(self):
        """Double le nombre de balles actuelles"""
        balles_actuelles = len(self.balles)
        if balles_actuelles <= 2:  # Éviter d'avoir trop de balles
            # Dupliquer chaque balle existante
            nouvelles_balles = []
            for balle_originale in self.balles:
                nouvelle_balle = Balle()
                nouvelle_balle.x = balle_originale.x + random.randint(-20, 20)
                nouvelle_balle.y = balle_originale.y + random.randint(-20, 20)
                
                # Angles légèrement différents
                angle_variation = random.uniform(-math.pi/6, math.pi/6)  # ±30 degrés
                vitesse = math.sqrt(balle_originale.vitesse_x**2 + balle_originale.vitesse_y**2)
                
                # Calculer le nouvel angle
                angle_original = math.atan2(balle_originale.vitesse_y, balle_originale.vitesse_x)
                nouvel_angle = angle_original + angle_variation
                
                nouvelle_balle.vitesse_x = vitesse * math.cos(nouvel_angle)
                nouvelle_balle.vitesse_y = vitesse * math.sin(nouvel_angle)
                
                nouvelles_balles.append(nouvelle_balle)
            
            # Ajouter les nouvelles balles
            self.balles.extend(nouvelles_balles)
    
    def update_bonus_temporaires(self):
        """Met à jour les effets temporaires"""
        # Vitesse
        if self.vitesse_modifiee:
            self.temps_vitesse -= 1
            if self.temps_vitesse <= 0:
                self.vitesse_modifiee = False
                for balle in self.balles:
                    balle.vitesse_x /= 1.5
                    balle.vitesse_y /= 1.5
        
        # Ralenti
        if self.ralenti_actif:
            self.temps_ralenti -= 1
            if self.temps_ralenti <= 0:
                self.ralenti_actif = False
                for balle in self.balles:
                    balle.vitesse_x *= 2
                    balle.vitesse_y *= 2
        

    
    def jouer(self):
        """Lance le jeu"""
        self.root.mainloop()

# Lancement du jeu
if __name__ == "__main__":
    print("🏓 Démarrage du Ping-Pong Avancé (Version Tkinter)...")
    print("✨ Fonctionnalités:")
    print("  🎮 Menu interactif avec plusieurs modes")
    print("  🤖 IA avec 3 niveaux de difficulté")
    print("  ✨ Effets visuels (traînée de balle)")
    print("  🏆 Système de victoire")
    print("\n🎯 Navigation:")
    print("  Menu: ↑/↓ pour naviguer, ENTRÉE pour sélectionner")
    print("  Jeu: W/S (J1), ↑/↓ (J2), ESPACE (pause), ÉCHAP (menu)")
    print("\nAmusez-vous bien ! 🎮")
    
    try:
        jeu = JeuPingPong()
        jeu.jouer()
    except Exception as e:
        print(f"❌ Erreur lors du lancement: {e}")
        print("Cette version utilise Tkinter (inclus avec Python)")
