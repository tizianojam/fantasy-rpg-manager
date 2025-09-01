# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This repository contains two main components:

1. **Fantasy World Map** - Interactive HTML-based RPG world maps with medieval theme
   - Multiple versions: basic, dynamic, and textured
   - Canvas-based procedural map generation
   - Responsive design with zoom and navigation controls

2. **NPC Manager** - A comprehensive RPG Character Manager system with AI chat integration
   - FastAPI backend with SQLite database
   - Web frontend with Italian localization
   - Ollama integration for AI-powered NPC conversations
   - 4-level stat system with text descriptions

## Repository Structure

```
Fantasy/
├── fantasy_world_map.html          # Basic interactive RPG world map
├── fantasy_world_map_dynamic.html  # Dynamic version with enhanced features
├── fantasy_world_map_textured.html # Textured version with terrain patterns
├── Texture/                        # Texture assets for maps
├── NPC/                           # NPC Manager application
│   ├── backend/                   # Python FastAPI backend
│   │   ├── api/                  # REST API endpoints
│   │   ├── models/               # Database and business logic
│   │   └── utils/                # Utility functions
│   ├── frontend/                 # Web frontend
│   ├── database/                 # SQLite database
│   └── docs/                     # Documentation
├── START.bat                      # Main application launcher
├── RESTART.bat                    # Server restart script
├── STOP.bat                       # Server stop script
└── OPEN_MAP.bat                   # Quick map access

## Quick Start Commands

### Running the Full Application

```bash
# Main launcher (installs dependencies, starts server, opens browser)
START.bat

# Quick map access (opens map in browser, starts server if needed)
OPEN_MAP.bat

# Restart server
RESTART.bat

# Stop server
STOP.bat
```

### NPC Manager Specific

```bash
# Option 1: Use kill_and_start script (recommended for Windows)
cd NPC
kill_and_start.bat

# Option 2: Use Python launcher
cd NPC
python launcher.py

# Option 3: Direct backend start (without auto-reload to avoid Windows errors)
cd NPC/backend
python main.py
```

### Development Commands

```bash
# Install dependencies
cd NPC
pip install -r requirements.txt

# Initialize/reset database with sample data
cd NPC
python setup_database.py

# Test endpoints
curl -X POST "http://localhost:8000/api/chat/17/message" -H "Content-Type: application/json" -d "{\"message\":\"ciao pietro\"}"
curl -X POST "http://localhost:8000/api/chat/warmup" -H "Content-Type: application/json"
curl http://localhost:8000/api/health
```

### Architecture Notes

**Backend (FastAPI)**
- Entry point: `NPC/backend/main.py`
- Configuration: `NPC/backend/config.py` 
- Database models: `NPC/backend/models/database.py`
- Business logic: `NPC/backend/models/npc.py`
- API routes in `NPC/backend/api/`
- Ollama integration: `NPC/backend/utils/ollama_client.py`

**Frontend**
- Single-page application: `NPC/frontend/index.html`
- Served at http://localhost:8000
- API documentation: http://localhost:8000/api/docs

**Database**
- SQLite database at `NPC/database/npcs_v2.db`
- Contains NPCs, prompt templates, and chat history

### Important Configuration

- **Server Port**: 8000
- **Ollama URL**: http://localhost:11434
- **Default Model**: gemma2:9b-instruct-q4_K_M
- **Auto-reload**: DISABLED in production (causes [Errno 22] on Windows)
- **Access URLs**:
  - Fantasy Map: http://localhost:8000/map
  - NPC Manager: http://localhost:8000
  - API Docs: http://localhost:8000/api/docs

### Development Notes

#### NPC Manager
- The system uses a 4-level stat mapping system where numeric values (1-20 for main stats, 1-10 for personality) are converted to text descriptions
- All user-facing text is in Italian
- Windows-specific: Auto-reload must be disabled to avoid Ollama connection errors ([Errno 22])
- Chat warmup endpoint (`/api/chat/warmup`) pre-loads Ollama model for faster first responses
- For detailed NPC Manager documentation, see `NPC/CLAUDE.md`

#### Fantasy Maps
- Three versions available with increasing complexity
- Canvas-based rendering with procedural generation
- Responsive design with zoom controls (1x-4x)
- Texture system in textured version uses pattern overlays

## Fantasy World Maps

### Available Versions

1. **fantasy_world_map.html** - Basic interactive map
   - Medieval/fantasy themed styling
   - Pixelated terrain rendering
   - Interactive legend and compass
   - Canvas-based map generation

2. **fantasy_world_map_dynamic.html** - Enhanced dynamic features
   - Advanced terrain generation
   - Improved interactivity
   - Dynamic elements

3. **fantasy_world_map_textured.html** - Textured terrain
   - Pattern-based terrain textures
   - Enhanced visual depth
   - Texture assets in `Texture/` directory

### Map Features
- No build process required - standalone HTML files
- Responsive design with zoom (1x-4x) and pan controls
- Procedural map generation using canvas
- Click-to-navigate with boundary detection
- Building and location placement system

## Key Dependencies

- **Python**: 3.9+ required
- **Ollama**: Must be running on localhost:11434 for NPC chat
- **SQLite**: Built into Python
- **Main Python packages**:
  - fastapi==0.104.1
  - uvicorn==0.24.0
  - sqlalchemy==2.0.23
  - requests==2.31.0
  - pydantic==2.5.0

## Testing Scripts

Multiple PowerShell test scripts available for map functionality:
- `test_location_navigation.ps1` - Test location navigation
- `test_responsive_map.ps1` - Test responsive design
- `test_texture_system.ps1` - Test texture rendering
- `test_zoom_navigation.ps1` - Test zoom controls