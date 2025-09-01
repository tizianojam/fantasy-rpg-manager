"""
Configuration settings for NPC RPG Manager
STEP 1: Basic configuration - Will be expanded in future steps
"""

import os
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
DATABASE_DIR = PROJECT_ROOT / "database"
FRONTEND_DIR = PROJECT_ROOT / "frontend"
STATIC_DIR = FRONTEND_DIR / "static"

# Database configuration
DATABASE_URL = f"sqlite:///{DATABASE_DIR}/npcs_v2.db"

# Ensure database directory exists
DATABASE_DIR.mkdir(exist_ok=True)

# Ollama configuration (from NEWS.py analysis)
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_GENERATE_ENDPOINT = f"{OLLAMA_BASE_URL}/api/generate"
OLLAMA_DEFAULT_MODEL = "gemma2:9b-instruct-q4_K_M"  # Updated to match available model

# NPC Stats configuration - 4 Level System
STATS_CONFIG = {
    # Main stats (1-20) - 4 levels
    "main_stats": {
        "forza": {"min": 1, "max": 20, "levels": [5, 10, 15, 20]},
        "intelligenza": {"min": 1, "max": 20, "levels": [5, 10, 15, 20]},  
        "agilita": {"min": 1, "max": 20, "levels": [5, 10, 15, 20]},
        "carisma": {"min": 1, "max": 20, "levels": [5, 10, 15, 20]}
    },
    # Personality stats (1-10) - 4 levels
    "personality_stats": {
        "aggressivita": {"min": 1, "max": 10, "levels": [2, 5, 7, 10]},
        "onesta": {"min": 1, "max": 10, "levels": [2, 5, 7, 10]},
        "curiosita": {"min": 1, "max": 10, "levels": [2, 5, 7, 10]},
        "coraggio": {"min": 1, "max": 10, "levels": [2, 5, 7, 10]}
    }
}

# Predefined job classes for NPCs
NPC_CLASSES = [
    "Guerriero", "Mago", "Ladro", "Chierico", "Ranger", "Bardo",
    "Mercante", "Artigiano", "Nobile", "Contadino", "Soldato", 
    "Assassino", "Paladino", "Druido", "Monaco", "Stregone"
]

# System prompt configuration
PROMPT_CONFIG = {
    "base_template": "Sei {nome}, un {mestiere} di livello {livello}.",
    "ending_template": "IMPORTANTE: Rispondi SEMPRE in prima persona parlando direttamente all'interlocutore. NON descrivere le tue azioni o pensieri, ma PARLA come se fossi realmente il personaggio. Usa le tue caratteristiche per determinare il tono e il modo di esprimerti. Esempi: invece di 'Thor si arrabbia e alza la voce' scrivi 'Maledizione! Come osi sfidare la mia autorità!'.",
    "background_template": "La tua storia: {background}"
}

# Server configuration
SERVER_HOST = "localhost" 
SERVER_PORT = 8000
DEBUG_MODE = True

def get_stat_level(stat_name, stat_value):
    """
    Convert numeric stat value to level (1-4) based on configuration
    
    Args:
        stat_name: Name of the stat (e.g. 'forza', 'aggressivita')
        stat_value: Numeric value of the stat
        
    Returns:
        Level (1, 2, 3, or 4) corresponding to the stat value
    """
    # Check if it's a main stat (1-20)
    if stat_name in STATS_CONFIG["main_stats"]:
        levels = STATS_CONFIG["main_stats"][stat_name]["levels"]
    # Check if it's a personality stat (1-10)  
    elif stat_name in STATS_CONFIG["personality_stats"]:
        levels = STATS_CONFIG["personality_stats"][stat_name]["levels"]
    else:
        return 1  # Default level
    
    # Determine level based on thresholds (4 levels)
    if stat_value <= levels[0]:
        return 1
    elif stat_value <= levels[1]: 
        return 2
    elif stat_value <= levels[2]:
        return 3
    else:
        return 4

# STEP 1 NOTES FOR DEVELOPER:
# - Configuration ready for 3-level system prompt architecture
# - Ollama endpoint configuration extracted from NEWS.py
# - Stat level calculation function implemented
# - Predefined NPC classes for dropdown selection
# - Paths configured for cross-platform compatibility
#
# NEXT STEP 2 REQUIREMENTS:
# - Database models will use STATS_CONFIG for validation
# - get_stat_level() will be used in system prompt generation
# - NPC_CLASSES will populate frontend dropdown
# - PROMPT_CONFIG templates will be used in prompt assembly