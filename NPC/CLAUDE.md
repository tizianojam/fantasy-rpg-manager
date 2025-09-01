# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

NPC is an RPG Character Manager with AI chat integration using Ollama. It allows creating, managing, and conversing with Non-Player Characters (NPCs) for role-playing games. The system uses a sophisticated 4-level system prompt architecture where numeric stats (1-20 for main stats, 1-10 for personality) are converted to contextual text descriptions.

## Architecture

### Backend (Python/FastAPI)
- **`backend/main.py`** - FastAPI server entry point with auto-reload for development
- **`backend/config.py`** - Configuration including Ollama settings and stat level mappings
- **`backend/models/database.py`** - SQLAlchemy models (NPCModel, PromptTemplateModel, ChatHistoryModel)
- **`backend/models/npc.py`** - Core NPC business logic class with system prompt generation
- **`backend/api/`** - REST API endpoints:
  - `npcs.py` - NPC CRUD operations
  - `chat.py` - AI chat functionality with Ollama integration
  - `health.py` - System health checks
- **`backend/utils/`**:
  - `ollama_client.py` - Ollama API client (adapted from NEWS.py integration)
  - `chat_handler.py` - Chat business logic coordinator

### Frontend (HTML/CSS/JavaScript)
- **`frontend/index.html`** - Single-page application with tab-based interface
- **`frontend/static/css/main.css`** - RPG-themed dark styling
- **`frontend/static/js/main.js`** - Frontend JavaScript for API interaction

### Database
- **SQLite database** at `database/npcs.db` (v2 for current schema)
- **`database/init_db.py`** - Database initialization with prompt templates
- **`database/sample_data.py`** - Sample NPC data generation

## Development Commands

### Running the Application
```bash
# Method 1: Use the launcher (recommended for development)
python launcher.py

# Method 2: Use the Windows batch file (handles dependencies)
START.bat

# Method 3: Run backend directly
cd backend
python main.py
```

### Database Operations
```bash
# Initialize/reset database with sample data
python setup_database.py

# Database is automatically created on first run if missing
```

### Dependencies
```bash
# Install required packages
pip install -r requirements.txt
```

## Key Components

### System Prompt Architecture
The system uses a 4-level architecture where numeric stats are mapped to text descriptions:

- **Main Stats (1-20)**: `forza`, `intelligenza`, `agilita`, `carisma`
  - Level mapping: 1-5 → Level 1, 6-10 → Level 2, 11-15 → Level 3, 16-20 → Level 4
- **Personality Stats (1-10)**: `aggressivita`, `onesta`, `curiosita`, `coraggio`
  - Level mapping: 1-2 → Level 1, 3-4 → Level 2, 5-7 → Level 3, 8-10 → Level 4

Text templates are stored in `prompt_templates` table and assembled by `NPC.generate_system_prompt()`.

### Ollama Integration
- **Default model**: `gemma2:9b-instruct-q4_K_M` (configured in `backend/config.py`)
- **Server URL**: `http://localhost:11434`
- **Client**: `OllamaClient` class handles API communication with timeout and error handling
- **Chat method**: `chat_with_npc()` optimized for roleplay (max_tokens=300, temperature=0.8)

### NPC Management
NPCs are managed through the `NPC` business logic class:
- **Creation**: `NPC.create_new()` with stat validation
- **Loading**: `NPC.load_by_id()` and `NPC.load_by_name()`
- **Persistence**: `save()` method auto-generates system prompts
- **Serialization**: `to_dict()` for API responses

## API Endpoints

### Core NPC Operations
- `GET /api/npcs` - List all NPCs with search/pagination
- `POST /api/npcs` - Create new NPC (validates all stat ranges)
- `GET /api/npcs/{id}` - Get specific NPC details
- `PUT /api/npcs/{id}` - Update NPC (regenerates system prompt)
- `DELETE /api/npcs/{id}` - Delete NPC

### Chat System
- `POST /api/chat/start` - Initialize conversation with NPC
- `POST /api/chat/warmup` - **NEW**: Warmup Ollama model for faster first response
- `POST /api/chat/{npc_id}/message` - Send message and get AI response
- `GET /api/chat/{npc_id}/history` - Retrieve conversation history
- `DELETE /api/chat/{npc_id}/history` - Clear chat history
- `POST /api/chat/batch-message` - Send same message to multiple NPCs (max 10)
- `POST /api/chat/{npc_id}/quick-test` - Test NPC without saving history

### System Status
- `GET /api/health` - Overall system health including Ollama connectivity
- `GET /api/chat/status` - Chat system status
- `GET /api/chat/models` - Available Ollama models

## Configuration

### Important Settings (`backend/config.py`)
- `OLLAMA_DEFAULT_MODEL` - Default AI model for chat
- `STATS_CONFIG` - Stat ranges and level mappings
- `NPC_CLASSES` - Predefined character classes
- `PROMPT_CONFIG` - System prompt templates

### File Paths
- Database: `database/npcs_v2.db`
- Frontend: `frontend/` directory served at `/` 
- Static files: `frontend/static/` served at `/static`
- API documentation: Available at `/api/docs` (Swagger UI)

## Development Notes

### Code Organization
- Follow existing patterns: business logic in models, API endpoints in separate routers
- Database operations use SQLAlchemy ORM with proper session management
- Error handling uses structured responses with appropriate HTTP codes
- All text is in Italian as per project requirements

### Adding New Stats
1. Update `STATS_CONFIG` in `backend/config.py`
2. Add column to `NPCModel` in `database.py` with check constraints  
3. Create prompt templates in `database/init_db.py`
4. Update validation in `NPC.validate_stat()` method

### Performance Optimization: Warmup Endpoint
The new `/api/chat/warmup` endpoint pre-loads the Ollama model to reduce first response latency:

**Usage Pattern:**
1. User clicks "Avvia Chat" button
2. Frontend calls `POST /api/chat/warmup` (async, non-blocking)
3. Backend sends minimal prompt to Ollama to load model into memory
4. Frontend proceeds with `POST /api/chat/start` as normal
5. First user message gets much faster response (model already loaded)

**Implementation Details:**
- Warmup uses simple prompt: "Dimmi solo 'Pronto' in una parola."
- Maximum 5 tokens generated for speed
- Low temperature (0.1) for consistency
- Failures are logged but don't block chat initialization
- Typical warmup time: 2-4 seconds
- Typical first response improvement: 50-80% faster

**Response Format:**
```json
{
  "success": true,
  "warmup_completed": true,
  "message": "Modello pronto"
}
```

### Testing
- Use `/api/chat/{npc_id}/quick-test` for quick NPC response testing
- Batch testing available via `/api/chat/batch-message`
- Health checks at `/api/health` verify Ollama connectivity
- Test warmup with `POST /api/chat/warmup` before starting conversations

## Dependencies

Key Python packages:
- `fastapi` - Web framework
- `sqlalchemy` - Database ORM  
- `requests` - HTTP client for Ollama
- `pydantic` - Data validation
- `uvicorn` - ASGI server

External dependencies:
- **Ollama server** running on localhost:11434 with a compatible model
- **SQLite** (bundled with Python)

## File Structure Reference
```
NPC/
├── backend/           # Python FastAPI backend
│   ├── api/          # REST API endpoints  
│   ├── models/       # Database models and business logic
│   ├── utils/        # Utility classes (Ollama client, etc.)
│   ├── main.py       # FastAPI app entry point
│   └── config.py     # Configuration settings
├── frontend/         # Web frontend
│   ├── static/       # CSS, JS, assets
│   └── index.html    # Single-page application
├── database/         # SQLite database and initialization
├── docs/            # Development documentation  
├── launcher.py      # Python application launcher
├── START.bat        # Windows batch launcher
└── requirements.txt # Python dependencies
```