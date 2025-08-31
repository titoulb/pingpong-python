# 🏓 Script de lancement du Ping-Pong Avancé
Write-Host "🏓 Ping-Pong Avancé - Script de lancement" -ForegroundColor Cyan
Write-Host "=" * 50 -ForegroundColor Cyan
Write-Host ""

# Vérification de Python
Write-Host "📥 Vérification de Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Python trouvé: $pythonVersion" -ForegroundColor Green
    } else {
        throw "Python non trouvé"
    }
} catch {
    Write-Host "❌ Python n'est pas installé ou pas dans le PATH" -ForegroundColor Red
    Write-Host ""
    Write-Host "📋 Instructions d'installation:" -ForegroundColor Yellow
    Write-Host "1. Allez sur https://www.python.org/downloads/" -ForegroundColor White
    Write-Host "2. Téléchargez Python 3.8 ou plus récent" -ForegroundColor White
    Write-Host "3. Lors de l'installation, cochez 'Add Python to PATH'" -ForegroundColor White
    Write-Host "4. Redémarrez PowerShell et relancez ce script" -ForegroundColor White
    Write-Host ""
    Read-Host "Appuyez sur Entrée pour continuer"
    exit 1
}

Write-Host ""

# Installation de Pygame
Write-Host "📦 Installation de Pygame..." -ForegroundColor Yellow
try {
    pip install pygame==2.5.2
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Pygame installé avec succès!" -ForegroundColor Green
    } else {
        throw "Erreur d'installation"
    }
} catch {
    Write-Host "❌ Erreur lors de l'installation de Pygame" -ForegroundColor Red
    Write-Host "Essayez manuellement: pip install pygame" -ForegroundColor Yellow
    Read-Host "Appuyez sur Entrée pour continuer"
    exit 1
}

Write-Host ""
Write-Host "🚀 Lancement du jeu..." -ForegroundColor Green
Write-Host ""

# Lancement du jeu
try {
    python pingpong.py
} catch {
    Write-Host "❌ Erreur lors du lancement du jeu" -ForegroundColor Red
    Write-Host "Vérifiez que tous les fichiers sont présents" -ForegroundColor Yellow
}

Write-Host ""
Read-Host "Appuyez sur Entrée pour fermer"

