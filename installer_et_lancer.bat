@echo off
echo 🏓 Ping-Pong Avancé - Lanceur Automatique
echo ==========================================
echo.

echo 📥 Vérification de Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python n'est pas installé sur ce système.
    echo.
    echo 📋 Instructions d'installation:
    echo 1. Allez sur https://www.python.org/downloads/
    echo 2. Téléchargez Python 3.8 ou plus récent
    echo 3. Lors de l'installation, cochez "Add Python to PATH"
    echo 4. Redémarrez ce fichier après installation
    echo.
    pause
    exit /b 1
)

echo ✅ Python trouvé !
echo.

echo 🚀 Lancement du jeu avec détection automatique...
echo.
python lancer_pingpong.py

pause

