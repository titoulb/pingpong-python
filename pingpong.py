import pygame
import sys
import random
import math

# Initialisation de Pygame
pygame.init()
pygame.mixer.init()

# Constantes du jeu
LARGEUR = 800
HAUTEUR = 600
BLANC = (255, 255, 255)
NOIR = (0, 0, 0)
BLEU = (0, 100, 255)
ROUGE = (255, 100, 100)
VERT = (100, 255, 100)
JAUNE = (255, 255, 100)
VIOLET = (200, 100, 255)
ORANGE = (255, 165, 0)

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

class SonManager:
    def __init__(self):
        self.sons_actifs = True
        self.creer_sons()
    
    def creer_sons(self):
        """Crée des sons synthétiques simples"""
        try:
            # Son de collision avec raquette (fréquence haute)
            self.son_raquette = self.creer_son_synthetique(800, 0.1)
            # Son de collision avec mur (fréquence moyenne)
            self.son_mur = self.creer_son_synthetique(400, 0.1)
            # Son de score (fréquence montante)
            self.son_score = self.creer_son_synthetique(600, 0.3)
        except:
            self.sons_actifs = False
    
    def creer_son_synthetique(self, frequence, duree):
        """Crée un son synthétique avec la fréquence donnée"""
        sample_rate = 22050
        frames = int(duree * sample_rate)
        arr = []
        for i in range(frames):
            time = float(i) / sample_rate
            wave = 4096 * math.sin(frequence * 2 * math.pi * time)
            # Fade out pour éviter les clics
            fade = 1.0 - (i / frames)
            wave *= fade
            arr.append([int(wave), int(wave)])
        
        sound = pygame.sndarray.make_sound(pygame.array.array('i', arr))
        return sound
    
    def jouer_son_raquette(self):
        if self.sons_actifs:
            try:
                self.son_raquette.play()
            except:
                pass
    
    def jouer_son_mur(self):
        if self.sons_actifs:
            try:
                self.son_mur.play()
            except:
                pass
    
    def jouer_son_score(self):
        if self.sons_actifs:
            try:
                self.son_score.play()
            except:
                pass

class Particule:
    def __init__(self, x, y, couleur=BLANC):
        self.x = x
        self.y = y
        self.vitesse_x = random.uniform(-3, 3)
        self.vitesse_y = random.uniform(-3, 3)
        self.couleur = couleur
        self.vie = 30  # Durée de vie en frames
        self.vie_max = 30
        self.taille = random.randint(2, 4)
    
    def update(self):
        self.x += self.vitesse_x
        self.y += self.vitesse_y
        self.vie -= 1
        # Ralentir les particules
        self.vitesse_x *= 0.98
        self.vitesse_y *= 0.98
    
    def dessiner(self, ecran):
        if self.vie > 0:
            alpha = int(255 * (self.vie / self.vie_max))
            couleur_avec_alpha = (*self.couleur[:3], alpha)
            pygame.draw.circle(ecran, self.couleur, (int(self.x), int(self.y)), 
                             max(1, int(self.taille * (self.vie / self.vie_max))))
    
    def est_vivante(self):
        return self.vie > 0

class Raquette:
    def __init__(self, x, y, couleur=BLANC):
        self.x = x
        self.y = y
        self.largeur = 15
        self.hauteur = 80
        self.vitesse = VITESSE_RAQUETTE
        self.couleur = couleur
        self.rect = pygame.Rect(x, y, self.largeur, self.hauteur)
    
    def monter(self):
        if self.y > 0:
            self.y -= self.vitesse
            self.rect.y = self.y
    
    def descendre(self):
        if self.y < HAUTEUR - self.hauteur:
            self.y += self.vitesse
            self.rect.y = self.y
    
    def dessiner(self, ecran):
        pygame.draw.rect(ecran, self.couleur, self.rect)
        # Effet de brillance
        pygame.draw.rect(ecran, BLANC, (self.rect.x + 2, self.rect.y + 2, self.largeur - 4, 20), 0)

class Balle:
    def __init__(self, son_manager):
        self.x = LARGEUR // 2
        self.y = HAUTEUR // 2
        self.rayon = 10
        self.vitesse_x = VITESSE_BALLE_X * random.choice([-1, 1])
        self.vitesse_y = VITESSE_BALLE_Y * random.choice([-1, 1])
        self.couleur = BLANC
        self.rect = pygame.Rect(self.x - self.rayon, self.y - self.rayon, 
                               self.rayon * 2, self.rayon * 2)
        self.son_manager = son_manager
        self.particules = []
        self.trail = []  # Traînée de la balle
    
    def bouger(self):
        # Ajouter position actuelle à la traînée
        self.trail.append((self.x, self.y))
        if len(self.trail) > 10:
            self.trail.pop(0)
        
        self.x += self.vitesse_x
        self.y += self.vitesse_y
        self.rect.center = (self.x, self.y)
        
        # Collision avec les bords haut et bas
        if self.y <= self.rayon or self.y >= HAUTEUR - self.rayon:
            self.vitesse_y = -self.vitesse_y
            self.son_manager.jouer_son_mur()
            # Créer des particules lors de la collision
            self.creer_particules_collision(JAUNE)
        
        # Mettre à jour les particules
        self.mettre_a_jour_particules()
    
    def creer_particules_collision(self, couleur):
        """Crée des particules lors d'une collision"""
        for _ in range(5):
            self.particules.append(Particule(self.x, self.y, couleur))
    
    def mettre_a_jour_particules(self):
        """Met à jour et nettoie les particules"""
        for particule in self.particules[:]:
            particule.update()
            if not particule.est_vivante():
                self.particules.remove(particule)
    
    def reinitialiser(self):
        self.x = LARGEUR // 2
        self.y = HAUTEUR // 2
        self.vitesse_x = VITESSE_BALLE_X * random.choice([-1, 1])
        self.vitesse_y = VITESSE_BALLE_Y * random.choice([-1, 1])
        self.rect.center = (self.x, self.y)
        self.trail.clear()
        self.particules.clear()
    
    def dessiner(self, ecran):
        # Dessiner la traînée
        for i, (x, y) in enumerate(self.trail):
            alpha = int(255 * (i / len(self.trail)) * 0.3)
            if alpha > 0:
                taille = int(self.rayon * (i / len(self.trail)) * 0.5)
                if taille > 0:
                    pygame.draw.circle(ecran, (255, 255, 255, alpha), 
                                     (int(x), int(y)), taille)
        
        # Dessiner les particules
        for particule in self.particules:
            particule.dessiner(ecran)
        
        # Dessiner la balle principale
        pygame.draw.circle(ecran, self.couleur, (int(self.x), int(self.y)), self.rayon)
        # Effet de brillance sur la balle
        pygame.draw.circle(ecran, BLANC, (int(self.x - 3), int(self.y - 3)), 3)
        
        # Effet de pulsation
        pulse = abs(math.sin(pygame.time.get_ticks() * 0.01)) * 2
        pygame.draw.circle(ecran, (255, 255, 255, 100), 
                          (int(self.x), int(self.y)), int(self.rayon + pulse), 1)

class JeuPingPong:
    def __init__(self):
        self.ecran = pygame.display.set_mode((LARGEUR, HAUTEUR))
        pygame.display.set_caption("🏓 Ping-Pong Avancé - Par Titouan")
        self.horloge = pygame.time.Clock()
        
        # Gestionnaire de sons
        self.son_manager = SonManager()
        
        # Création des objets du jeu
        self.raquette_gauche = Raquette(50, HAUTEUR // 2 - 40, BLEU)
        self.raquette_droite = Raquette(LARGEUR - 65, HAUTEUR // 2 - 40, ROUGE)
        self.balle = Balle(self.son_manager)
        
        # Scores et statistiques
        self.score_gauche = 0
        self.score_droite = 0
        self.score_max = 5  # Premier à 5 points gagne
        self.gagnant = None
        
        # Police pour le texte
        self.police_score = pygame.font.Font(None, 74)
        self.police_titre = pygame.font.Font(None, 36)
        self.police_menu = pygame.font.Font(None, 48)
        self.police_petit = pygame.font.Font(None, 24)
        
        # État du jeu et menu
        self.etat = MENU
        self.mode_jeu = MODE_2_JOUEURS
        self.option_menu = 0
        self.options_menu = [
            "🎮 2 Joueurs",
            "🤖 Contre IA (Facile)",
            "🤖 Contre IA (Moyen)", 
            "🤖 Contre IA (Difficile)",
            "🔊 Sons: ON",
            "❌ Quitter"
        ]
        
        # Paramètres IA
        self.vitesse_ia = 4  # Sera ajustée selon la difficulté
        
    def gerer_evenements(self):
        for evenement in pygame.event.get():
            if evenement.type == pygame.QUIT:
                return False
            elif evenement.type == pygame.KEYDOWN:
                if self.etat == MENU:
                    return self.gerer_evenements_menu(evenement)
                elif self.etat == JEU:
                    return self.gerer_evenements_jeu(evenement)
                elif self.etat == GAME_OVER:
                    return self.gerer_evenements_game_over(evenement)
        
        return True
    
    def gerer_evenements_menu(self, evenement):
        if evenement.key == pygame.K_UP:
            self.option_menu = (self.option_menu - 1) % len(self.options_menu)
        elif evenement.key == pygame.K_DOWN:
            self.option_menu = (self.option_menu + 1) % len(self.options_menu)
        elif evenement.key == pygame.K_RETURN or evenement.key == pygame.K_SPACE:
            return self.selectionner_option_menu()
        return True
    
    def gerer_evenements_jeu(self, evenement):
        if evenement.key == pygame.K_SPACE:
            self.etat = PAUSE if self.etat == JEU else JEU
        elif evenement.key == pygame.K_r:
            self.reinitialiser_jeu()
        elif evenement.key == pygame.K_ESCAPE:
            self.etat = MENU
        return True
    
    def gerer_evenements_game_over(self, evenement):
        if evenement.key == pygame.K_SPACE or evenement.key == pygame.K_RETURN:
            self.reinitialiser_jeu()
            self.etat = JEU
        elif evenement.key == pygame.K_ESCAPE:
            self.etat = MENU
        return True
    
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
        elif self.option_menu == 4:  # Toggle Sons
            self.son_manager.sons_actifs = not self.son_manager.sons_actifs
            self.options_menu[4] = f"🔊 Sons: {'ON' if self.son_manager.sons_actifs else 'OFF'}"
        elif self.option_menu == 5:  # Quitter
            return False
        return True
    
    def gerer_controles(self):
        touches = pygame.key.get_pressed()
        
        # Contrôles joueur gauche (W/S)
        if touches[pygame.K_w]:
            self.raquette_gauche.monter()
        if touches[pygame.K_s]:
            self.raquette_gauche.descendre()
        
        # Contrôles joueur droite ou IA
        if self.mode_jeu == MODE_2_JOUEURS:
            # Mode 2 joueurs - contrôles flèches
            if touches[pygame.K_UP]:
                self.raquette_droite.monter()
            if touches[pygame.K_DOWN]:
                self.raquette_droite.descendre()
        else:
            # Mode IA
            self.gerer_ia()
    
    def gerer_ia(self):
        """Gère le comportement de l'IA selon la difficulté"""
        centre_raquette = self.raquette_droite.y + self.raquette_droite.hauteur // 2
        
        if self.mode_jeu == MODE_IA_FACILE:
            # IA Facile: Suit la balle avec des erreurs
            if random.random() < 0.8:  # 80% de précision
                if centre_raquette < self.balle.y - 20:
                    self.raquette_droite.y += self.vitesse_ia
                elif centre_raquette > self.balle.y + 20:
                    self.raquette_droite.y -= self.vitesse_ia
        
        elif self.mode_jeu == MODE_IA_MOYEN:
            # IA Moyenne: Suit la balle avec moins d'erreurs et anticipe un peu
            prediction_y = self.balle.y + self.balle.vitesse_y * 10
            if random.random() < 0.9:  # 90% de précision
                if centre_raquette < prediction_y - 15:
                    self.raquette_droite.y += self.vitesse_ia
                elif centre_raquette > prediction_y + 15:
                    self.raquette_droite.y -= self.vitesse_ia
        
        elif self.mode_jeu == MODE_IA_DIFFICILE:
            # IA Difficile: Anticipe très bien la trajectoire
            # Calcul de prédiction plus avancé
            temps_collision = (LARGEUR - 65 - self.balle.x) / abs(self.balle.vitesse_x) if self.balle.vitesse_x > 0 else 0
            prediction_y = self.balle.y + self.balle.vitesse_y * temps_collision
            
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
        
        self.raquette_droite.rect.y = self.raquette_droite.y
    
    def verifier_collisions(self):
        # Collision avec raquette gauche
        if (self.balle.rect.colliderect(self.raquette_gauche.rect) and 
            self.balle.vitesse_x < 0):
            self.balle.vitesse_x = -self.balle.vitesse_x
            # Ajouter de la variation selon où la balle touche la raquette
            diff = (self.balle.y - (self.raquette_gauche.y + self.raquette_gauche.hauteur/2))
            self.balle.vitesse_y += diff * 0.1
            # Effets sonores et visuels
            self.son_manager.jouer_son_raquette()
            self.balle.creer_particules_collision(BLEU)
        
        # Collision avec raquette droite
        if (self.balle.rect.colliderect(self.raquette_droite.rect) and 
            self.balle.vitesse_x > 0):
            self.balle.vitesse_x = -self.balle.vitesse_x
            # Ajouter de la variation selon où la balle touche la raquette
            diff = (self.balle.y - (self.raquette_droite.y + self.raquette_droite.hauteur/2))
            self.balle.vitesse_y += diff * 0.1
            # Effets sonores et visuels
            self.son_manager.jouer_son_raquette()
            self.balle.creer_particules_collision(ROUGE)
    
    def verifier_score(self):
        # Balle sort à gauche
        if self.balle.x < 0:
            self.score_droite += 1
            self.son_manager.jouer_son_score()
            self.balle.reinitialiser()
            self.verifier_victoire()
        
        # Balle sort à droite
        elif self.balle.x > LARGEUR:
            self.score_gauche += 1
            self.son_manager.jouer_son_score()
            self.balle.reinitialiser()
            self.verifier_victoire()
    
    def verifier_victoire(self):
        """Vérifie si un joueur a gagné"""
        if self.score_gauche >= self.score_max:
            self.gagnant = "Joueur 1"
            self.etat = GAME_OVER
        elif self.score_droite >= self.score_max:
            if self.mode_jeu == MODE_2_JOUEURS:
                self.gagnant = "Joueur 2"
            else:
                self.gagnant = "IA"
            self.etat = GAME_OVER
    
    def reinitialiser_jeu(self):
        self.score_gauche = 0
        self.score_droite = 0
        self.gagnant = None
        self.balle.reinitialiser()
        self.raquette_gauche.y = HAUTEUR // 2 - 40
        self.raquette_droite.y = HAUTEUR // 2 - 40
        self.raquette_gauche.rect.y = self.raquette_gauche.y
        self.raquette_droite.rect.y = self.raquette_droite.y
    
    def dessiner_fond_degrade(self):
        """Dessine le fond dégradé"""
        for y in range(HAUTEUR):
            couleur = (0, int(20 + y * 0.05), int(40 + y * 0.1))
            pygame.draw.line(self.ecran, couleur, (0, y), (LARGEUR, y))
    
    def dessiner_menu(self):
        """Dessine le menu principal"""
        self.dessiner_fond_degrade()
        
        # Titre principal avec effet
        titre = self.police_menu.render("🏓 PING-PONG AVANCÉ 🏓", True, BLANC)
        # Ombre du titre
        ombre_titre = self.police_menu.render("🏓 PING-PONG AVANCÉ 🏓", True, NOIR)
        self.ecran.blit(ombre_titre, (LARGEUR//2 - titre.get_width()//2 + 2, 102))
        self.ecran.blit(titre, (LARGEUR//2 - titre.get_width()//2, 100))
        
        # Sous-titre
        sous_titre = self.police_petit.render("Par Titouan - Version Améliorée", True, VERT)
        self.ecran.blit(sous_titre, (LARGEUR//2 - sous_titre.get_width()//2, 150))
        
        # Options du menu
        y_start = 220
        for i, option in enumerate(self.options_menu):
            couleur = JAUNE if i == self.option_menu else BLANC
            if i == self.option_menu:
                # Effet de surbrillance
                pygame.draw.rect(self.ecran, (50, 50, 100), 
                               (LARGEUR//2 - 200, y_start + i * 50 - 5, 400, 40))
            
            surface = self.police_titre.render(option, True, couleur)
            self.ecran.blit(surface, (LARGEUR//2 - surface.get_width()//2, y_start + i * 50))
        
        # Instructions
        instructions = [
            "↑/↓ : Naviguer    ENTRÉE/ESPACE : Sélectionner",
            "Créé avec ❤️ en Python + Pygame"
        ]
        
        for i, instruction in enumerate(instructions):
            surface = self.police_petit.render(instruction, True, BLANC)
            self.ecran.blit(surface, (LARGEUR//2 - surface.get_width()//2, HAUTEUR - 60 + i * 25))
    
    def dessiner_jeu(self):
        """Dessine l'interface de jeu"""
        self.dessiner_fond_degrade()
        
        # Ligne centrale
        for y in range(0, HAUTEUR, 20):
            pygame.draw.rect(self.ecran, BLANC, (LARGEUR//2 - 2, y, 4, 10))
        
        # Affichage des scores avec style
        score_gauche_surface = self.police_score.render(str(self.score_gauche), True, BLEU)
        score_droite_surface = self.police_score.render(str(self.score_droite), True, ROUGE)
        
        # Ombres des scores
        ombre_gauche = self.police_score.render(str(self.score_gauche), True, NOIR)
        ombre_droite = self.police_score.render(str(self.score_droite), True, NOIR)
        
        self.ecran.blit(ombre_gauche, (LARGEUR//4 - score_gauche_surface.get_width()//2 + 2, 52))
        self.ecran.blit(ombre_droite, (3*LARGEUR//4 - score_droite_surface.get_width()//2 + 2, 52))
        self.ecran.blit(score_gauche_surface, (LARGEUR//4 - score_gauche_surface.get_width()//2, 50))
        self.ecran.blit(score_droite_surface, (3*LARGEUR//4 - score_droite_surface.get_width()//2, 50))
        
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
        
        mode_surface = self.police_petit.render(mode_text, True, BLANC)
        self.ecran.blit(mode_surface, (10, 10))
        
        # Score cible
        cible_text = f"Premier à {self.score_max} points"
        cible_surface = self.police_petit.render(cible_text, True, BLANC)
        self.ecran.blit(cible_surface, (LARGEUR - cible_surface.get_width() - 10, 10))
        
        # Contrôles
        if self.mode_jeu == MODE_2_JOUEURS:
            controles = "J1: W/S    J2: ↑/↓    ESPACE: Pause    R: Reset    ÉCHAP: Menu"
        else:
            controles = "Joueur: W/S    ESPACE: Pause    R: Reset    ÉCHAP: Menu"
        
        controle_surface = self.police_petit.render(controles, True, BLANC)
        self.ecran.blit(controle_surface, (LARGEUR//2 - controle_surface.get_width()//2, HAUTEUR - 25))
    
    def dessiner_pause(self):
        """Dessine l'écran de pause"""
        self.dessiner_jeu()
        
        # Overlay semi-transparent
        overlay = pygame.Surface((LARGEUR, HAUTEUR))
        overlay.set_alpha(128)
        overlay.fill(NOIR)
        self.ecran.blit(overlay, (0, 0))
        
        # Texte de pause
        pause_text = self.police_menu.render("⏸️ PAUSE", True, JAUNE)
        self.ecran.blit(pause_text, (LARGEUR//2 - pause_text.get_width()//2, HAUTEUR//2 - 50))
        
        instruction = self.police_titre.render("Appuyez sur ESPACE pour continuer", True, BLANC)
        self.ecran.blit(instruction, (LARGEUR//2 - instruction.get_width()//2, HAUTEUR//2 + 20))
    
    def dessiner_game_over(self):
        """Dessine l'écran de fin de partie"""
        self.dessiner_fond_degrade()
        
        # Titre de victoire
        titre = self.police_menu.render(f"🏆 {self.gagnant} a gagné ! 🏆", True, JAUNE)
        ombre_titre = self.police_menu.render(f"🏆 {self.gagnant} a gagné ! 🏆", True, NOIR)
        self.ecran.blit(ombre_titre, (LARGEUR//2 - titre.get_width()//2 + 2, HAUTEUR//2 - 102))
        self.ecran.blit(titre, (LARGEUR//2 - titre.get_width()//2, HAUTEUR//2 - 100))
        
        # Score final
        score_final = f"Score final: {self.score_gauche} - {self.score_droite}"
        score_surface = self.police_titre.render(score_final, True, BLANC)
        self.ecran.blit(score_surface, (LARGEUR//2 - score_surface.get_width()//2, HAUTEUR//2 - 30))
        
        # Instructions
        instructions = [
            "ESPACE/ENTRÉE: Rejouer",
            "ÉCHAP: Retour au menu"
        ]
        
        for i, instruction in enumerate(instructions):
            surface = self.police_titre.render(instruction, True, VERT)
            self.ecran.blit(surface, (LARGEUR//2 - surface.get_width()//2, HAUTEUR//2 + 40 + i * 40))
    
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
    
    def jouer(self):
        en_marche = True
        
        while en_marche:
            en_marche = self.gerer_evenements()
            
            # Logique de jeu seulement si on est en train de jouer
            if self.etat == JEU:
                self.gerer_controles()
                self.balle.bouger()
                self.verifier_collisions()
                self.verifier_score()
            
            # Dessiner l'interface
            self.dessiner_interface()
            
            # Dessiner les objets de jeu seulement si on joue ou en pause
            if self.etat in [JEU, PAUSE]:
                self.raquette_gauche.dessiner(self.ecran)
                self.raquette_droite.dessiner(self.ecran)
                self.balle.dessiner(self.ecran)
            
            pygame.display.flip()
            self.horloge.tick(60)  # 60 FPS
        
        pygame.quit()
        sys.exit()

# Lancement du jeu
if __name__ == "__main__":
    print("🏓 Démarrage du Ping-Pong Avancé...")
    print("✨ Nouvelles fonctionnalités:")
    print("  🎮 Menu interactif avec plusieurs modes")
    print("  🤖 IA avec 3 niveaux de difficulté")
    print("  🔊 Effets sonores synthétiques")
    print("  ✨ Particules et effets visuels")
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
        print("Assurez-vous que Pygame est installé: pip install pygame")
